# Contributing to o.o

Thanks for your interest in Miou! This guide explains how to set up the project and how to propose changes.
 
> [!NOTE]
> This repository is not meant to let people run their own copy of the bot. Running it locally is only for development and testing.
 
## Ways to contribute
 
- Report a bug or suggest a feature by opening an issue
- Fix a bug or implement a feature with a pull request
- Improve the documentation
- Add or correct a translation
 
> [!IMPORTANT]
> If you found a security vulnerability, do **not** open a public issue. See [SECURITY.md](SECURITY.md).
 
## Development setup
 
You need your own **test bot** and a **test server**: running the code locally means connecting your own bot to your own server, never to the real one.
 
1. Create an application and a bot on the [Discord Developer Portal](https://discord.com/developers/applications), and invite it to a test server you own.
2. Fork the repository, then clone your fork.
3. Create a virtual environment and install the dependencies:
 
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install discord.py python-dotenv aiosqlite
   ```
 
   Python 3.10 or newer is required.
 
4. Create a `.env` file at the root of the project:
 
   ```env
   DISCORD_BOT_TOKEN=your_test_bot_token
   DEV_GUILD_ID=your_test_server_id
   ```
 
   > [!WARNING]
   > Never commit your `.env` file or share your token.
 
5. Start the bot in developer mode:
 
   ```bash
   python main.py --dev
   ```
 
| Option | Effect |
|---|---|
| `--dev` | Syncs the commands to `DEV_GUILD_ID` only (instant) and loads `cogs/_debug.py`. Also enables debug logs. |
| `--drop-columns` | Also deletes database columns that are no longer in `data/schema.sql`. Without it, they are only reported in the logs. |
 
## Project structure
 
```
.
├── main.py          # Entry point: bot setup, database, cog loading, command sync
├── common.py        # Shared helpers: database access and translations
├── cogs/            # One file per group of commands or events
│   └── _debug.py    # Only loaded with --dev (files starting with "_" are skipped otherwise)
├── locales/         # Translation files (en.json, fr.json...)
└── data/
    └── schema.sql   # Database schema (the database file itself is not versioned)
```
 
## Adding a cog
 
Create a file in `cogs/` with a class and a `setup` function. It is loaded automatically at the next start.
 
```python
from discord import app_commands
from discord.ext import commands
 
 
class Example(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
 
    @app_commands.command(name='hello', description='Say hello')
    async def hello(self, interaction):
        await interaction.response.send_message('Hello!')
 
 
async def setup(bot: commands.Bot):
    await bot.add_cog(Example(bot))
```
 
## Texts and languages
 
- All text shown to users goes through `common.i18n(language, key, **variables)`, never written directly in the code.
- To add a language, copy `locales/en.json` to `locales/<code>.json` and translate the values. Keep the keys and the `{variables}` unchanged.
 
## Database
 
- Read a server's row with `common.get_row(guild_id, table)` and write a value with `common.set_value(guild_id, table, column, value)`.
- To change the structure, edit `data/schema.sql`: tables and columns are migrated automatically at startup. A new `NOT NULL` column needs a `DEFAULT` value.
 
## Code conventions
 
- Code, comments, log messages and commit messages are written in English.
- Strings use single quotes.
- Logs go through the `logging` module (never `print`), with lazy formatting: `log.info('Loaded cog %s', name)`.
- Anything that waits (database, network, Discord API) is `async`. Slow synchronous work (image processing, for example) must run with `asyncio.to_thread` so it does not block the bot.
- Never write a token, an ID or any secret in the code.
 
## Workflow
 
1. Create a branch from `main`.
2. Make your changes and test them with `python main.py --dev` on your test server (there is no automated test suite yet).
3. Commit using [Conventional Commits](https://www.conventionalcommits.org/):
 
   | Type | Use |
   |---|---|
   | `feat` | a new feature |
   | `fix` | a bug fix |
   | `docs` | documentation only |
   | `refactor` | code change that neither adds a feature nor fixes a bug |
   | `chore` | maintenance (license, `.gitignore`...) |
 
   Example: `feat(db): add SQLite storage with automatic schema migration`
 
4. Open a pull request describing what you changed and why.
 
## Versioning
 
Versions follow `YEAR.VERSION.SUBVERSION` (for example `2026.1.0`). Test versions are suffixed with `-beta.N` (for example `2026.1.0-beta.1`) and published as pre-releases on GitHub.
 
## License
 
By contributing, you agree that your contributions will be licensed under the project's [MIT License](LICENSE).
