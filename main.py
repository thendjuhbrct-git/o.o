import argparse
import logging
import os
from pathlib import Path

import aiosqlite
import discord
from discord.ext import commands
from dotenv import load_dotenv

import common

parser = argparse.ArgumentParser()
parser.add_argument('--dev', action='store_true', help='Developer mode')
parser.add_argument('--drop-columns', action='store_true', help='Delete database columns that are no longer in schema.sql')
args = parser.parse_args()

logging.basicConfig(
    level=logging.DEBUG if args.dev else logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s : %(message)s',
    datefmt='%H:%M:%S',
)
logging.getLogger('discord').setLevel(logging.WARNING)
logging.getLogger('aiosqlite').setLevel(logging.WARNING)
logging.getLogger('asyncio').setLevel(logging.WARNING)
log = logging.getLogger(__name__)

load_dotenv()

TOKEN = os.getenv('DISCORD_BOT_TOKEN')
DEV_GUILD_ID = os.getenv('DEV_GUILD_ID')
DATABASE_PATH = 'data/data.db'
SCHEMA_PATH = 'data/schema.sql'

if TOKEN is None:
    log.critical('No token found in the .env file')
    raise SystemExit(1)

dev_guild: discord.Object | None = None
if args.dev:
    if DEV_GUILD_ID is None:
        log.critical('The --dev mode requires the DEV_GUILD_ID variable in the .env file')
        raise SystemExit(1)
    dev_guild = discord.Object(id=int(DEV_GUILD_ID))

intents = discord.Intents.default()

class Bot(commands.Bot):
    async def setup_hook(self) -> None:
        Path(DATABASE_PATH).parent.mkdir(exist_ok=True)
        common.db = await aiosqlite.connect(DATABASE_PATH)
        common.db.row_factory = aiosqlite.Row
        await common.migrate(Path(SCHEMA_PATH).read_text(encoding='utf-8'), drop_columns=args.drop_columns)
        log.info('Database ready (%s)', DATABASE_PATH)

        for file in Path('cogs').glob('*.py'):
            name = file.stem
            if name.startswith('_') and not (args.dev and name == '_debug'):
                continue
            await self.load_extension(f'cogs.{name}')
            log.info('Loaded cog %s', name)

        if dev_guild is not None:
            self.tree.copy_global_to(guild=dev_guild)
            await self.tree.sync(guild=dev_guild)
        else:
            await self.tree.sync()

    async def close(self) -> None:
        if common.db is not None:
            await common.db.close()
            log.info('Database closed')
        await super().close()

bot = Bot(command_prefix=commands.when_mentioned, intents=intents)

@bot.event
async def on_ready():
    log.info('Connected as %s', bot.user)

@bot.event
async def on_interaction(interaction: discord.Interaction):
    log.debug(
        'Interaction received : user=%r, guild=%r, channel=%r, language=%s, data=%s',
        interaction.user,
        interaction.guild,
        interaction.channel,
        interaction.locale.value,
        interaction.data
    )

bot.run(TOKEN, log_handler=None)
