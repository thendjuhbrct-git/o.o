import json
import logging
from pathlib import Path

import aiosqlite

log = logging.getLogger(__name__)
db: aiosqlite.Connection | None = None

def _connection() -> aiosqlite.Connection:
    if db is None:
        raise RuntimeError('Database is not connected')
    return db

def _check_name(name: str) -> None:
    if not name.isidentifier():
        raise ValueError(f'Invalid SQL name : {name!r}')

async def _table_columns(connection: aiosqlite.Connection, table: str) -> dict[str, tuple]:
    async with connection.execute(f'PRAGMA table_info("{table}")') as c:
        return {row[1]: tuple(row) for row in await c.fetchall()}

async def migrate(schema: str, drop_columns: bool = False) -> None:
    connection = _connection()

    await connection.executescript(schema)

    async with aiosqlite.connect(':memory:') as ref:
        await ref.executescript(schema)
        async with ref.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'") as c:
            tables = [row[0] for row in await c.fetchall()]
        expected = {table: await _table_columns(ref, table) for table in tables}

    for table, wanted in expected.items():
        actual = await _table_columns(connection, table)

        for name, (_, _, col_type, not_null, default, _pk) in wanted.items():
            if name in actual:
                continue
            definition = f'"{name}" {col_type}'
            if not_null:
                definition += ' NOT NULL'
            if default is not None:
                definition += f' DEFAULT {default}'
            try:
                await connection.execute(f'ALTER TABLE "{table}" ADD COLUMN {definition}')
            except aiosqlite.OperationalError as e:
                raise RuntimeError(
                    f'Cannot add column {table}.{name} ({e})'
                    ' A NOT NULL column needs a DEFAULT value in schema.sql'
                ) from e
            log.info('Migration : added column %s.%s', table, name)

        for name in actual:
            if name in wanted:
                continue
            if drop_columns:
                await connection.execute(f'ALTER TABLE "{table}" DROP COLUMN "{name}"')
                log.warning('Migration : dropped column %s.%s', table, name)
            else:
                log.warning('Column %s.%s is no longer in schema.sql (start with --drop-columns to delete it)',  table, name)

    await connection.commit()

async def set_value(guild_id: int, table: str, column: str, value) -> None:
    _check_name(table)
    _check_name(column)
    log.debug('set_value() called with guild_id=%r, table=%r, column=%r, value=%r', guild_id, table, column, value)

    connection = _connection()
    try:
        await connection.execute(
            f'INSERT INTO "{table}" (guild_id, "{column}") VALUES (?, ?) '
            f'ON CONFLICT(guild_id) DO UPDATE SET "{column}" = excluded."{column}"',
            (guild_id, value),
        )
    except aiosqlite.OperationalError as e:
        raise ValueError(f'Cannot write to {table}.{column} : {e}') from e
    await connection.commit()

async def get_row(guild_id: int, table: str) -> aiosqlite.Row | None:
    _check_name(table)
    log.debug('get_row() called with guild_id=%r, table=%r', guild_id, table)

    try:
        async with _connection().execute(
            f'SELECT * FROM "{table}" WHERE guild_id = ?', (guild_id,)
        ) as c:
            return await c.fetchone()
    except aiosqlite.OperationalError as e:
        raise ValueError(f'Cannot read from {table} : {e}')

DEFAULT_LANGUAGE = 'en'

_txts = {}

for file in Path('locales').glob('*.json'):
    _txts[file.stem] = json.loads(file.read_text(encoding='utf-8'))

def i18n(lng: str, key: str, **var) -> str:
    log.debug('i18n() called with lng=%r, key=%r, **var=%r', lng, key, var)
    lng = lng.split('-')[0]
    dflt = _txts[DEFAULT_LANGUAGE]
    txt = _txts.get(lng, dflt).get(key) or dflt.get(key, key)
    return txt.format(**var)