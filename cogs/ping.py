import discord
from discord import app_commands
from discord.ext import commands

from common import i18n

class Ping(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name='ping', description="Returns the bot's latency in ms.")
    async def ping(self, interaction: discord.Interaction) -> None:
        latency = round(self.bot.latency * 1000)
        await interaction.response.send_message(i18n(interaction.locale.value, 'ping.response', latency=latency), ephemeral=True)

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Ping(bot))
