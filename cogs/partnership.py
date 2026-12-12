import discord
from discord import app_commands
from discord.ext import commands

from common import get_row, i18n

class PartnershipView:
    EMBED_COLOR = discord.Color(0x393a41)

    def __init__(self, lng: str, text: str, role: discord.Role | None,
                 representative: discord.abc.User, manager: discord.abc.User):
        self.role = role

        self.content = text
        if role is not None:
            self.content += f'\n\n> {role.mention}'

        self.embed = discord.Embed(color=self.EMBED_COLOR)
        self.embed.add_field(
            name=i18n(lng, 'partnership.view.representative'),
            value=representative.mention, inline=False)
        self.embed.add_field(
            name=i18n(lng, 'partnership.view.responsible'),
            value=manager.mention, inline=False)

    async def send(self, channel: discord.TextChannel) -> discord.Message:
        roles = [self.role] if self.role is not None else []
        return await channel.send(
            content=self.content,
            embed=self.embed,
            allowed_mentions=discord.AllowedMentions(everyone=False, roles=roles, users=False),
        )


class PartnershipModal(discord.ui.Modal):
    def __init__(self, lng: str):
        super().__init__(title=i18n(lng, 'partnership.modal_title'))

        self.text_input = discord.ui.TextInput(style=discord.TextStyle.paragraph, max_length=1500)
        self.channel_select = discord.ui.ChannelSelect(channel_types=[discord.ChannelType.text], required=True)
        self.role_select = discord.ui.RoleSelect(required=False, min_values=0, max_values=1)
        self.member_select = discord.ui.UserSelect(required=False, min_values=0, max_values=1)
        self.id_input = discord.ui.TextInput(required=False, max_length=20)

        self.add_item(discord.ui.Label(
            text=i18n(lng, 'partnership.modal_ad'), component=self.text_input
        ))
        self.add_item(discord.ui.Label(
            text=i18n(lng, 'partnership.channel'), component=self.channel_select
        ))
        self.add_item(discord.ui.Label(
            text=i18n(lng, 'partnership.role'), component=self.role_select
        ))
        self.add_item(discord.ui.Label(
            text=i18n(lng, 'partnership.member'), component=self.member_select
        ))
        self.add_item(discord.ui.Label(
            text=i18n(lng, 'partnership.ID'), description=i18n(lng, 'partnership.ID.desc'), component=self.id_input
        ))

    async def on_submit(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None or not isinstance(interaction.user, discord.Member):
            await interaction.response.send_message(i18n(interaction.locale.value, 'partnership.noguild'), ephemeral=True)
            return
        
        selected = self.member_select.values
        raw = self.id_input.value.strip()

        row = await get_row(interaction.guild.id, 'general')
        lng = row['language'] if row is not None else 'en'

        if selected and raw:
            await interaction.response.send_message(i18n(interaction.locale.value, 'partnership.error.both'), ephemeral=True)
            return
        if not selected and not raw:
            await interaction.response.send_message(i18n(interaction.locale.value, 'partnership.error.none'), ephemeral=True)
            return

        if selected:
            representative = selected[0]
        else:
            if not raw.isdigit():
                await interaction.response.send_message(i18n(interaction.locale.value, 'partnership.error.notdigit'), ephemeral=True)
                return
            try:
                representative = await interaction.client.fetch_user(int(raw))
            except discord.NotFound:
                await interaction.response.send_message(i18n(interaction.locale.value, 'partnership.error.usernotfound'), ephemeral=True)
                return

        channel = interaction.guild.get_channel(self.channel_select.values[0].id)
        if not isinstance(channel, discord.TextChannel):
            await interaction.response.send_message(i18n(interaction.locale.value, 'partnership.error.channelnotfound'), ephemeral=True)
            return
        if not channel.permissions_for(interaction.user).send_messages:
            await interaction.response.send_message(i18n(interaction.locale.value, 'partnership.error.nopermissions'), ephemeral=True)
            return
        perms = channel.permissions_for(interaction.guild.me)
        if not (perms.send_messages and perms.embed_links):
            await interaction.response.send_message(i18n(interaction.locale.value, 'partnership.error.inopermissions'), ephemeral=True)
            return

        roles = self.role_select.values
        view = PartnershipView(
            lng,
            self.text_input.value,
            roles[0] if roles else None,
            representative,
            interaction.user
        )
        message = await view.send(channel)
        await interaction.response.send_message(i18n(interaction.locale.value, 'partnership.sent', url=message.jump_url), ephemeral=True)


class Partnership(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name='partnership', description='Send a partnership advertisement with a representative, a manager, and a mention')
    @app_commands.guild_only()
    async def partnership(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_modal(PartnershipModal(lng=interaction.locale.value))

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Partnership(bot))
