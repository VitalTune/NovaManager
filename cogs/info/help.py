import discord
from discord.ext import commands, pages

from utils import ui


class HelpCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="help", description="Centre de commandes NovaManager.")
    async def help(self, ctx: discord.ApplicationContext):
        sections = {
            "ModÃ©ration": "`/ban` `/kick` `/mute` `/unmute` `/warn` `/warnings` `/clear_warn` `/remove_warn` `/clear`",
            "Serveur": "`/lock` `/unlock` `/slowmode` `/renew` `/create_channel` `/delete_channel` `/create_category` `/delete_category`",
            "RÃ´les & membres": "`/rank` `/derank` `/roleinfo` `/userinfo` `/member_list` `/member_count`",
            "Vocal": "`/voice_mute` `/voice_unmute` `/deafen` `/voice_kick`",
            "Invitations": "`/invites` `/invited` `/leaderboard_invite` `/resetinvites`",
            "Outils": "`/dashboard` `/poll` `/giveaway` `/remindme` `/say` `/dm` `/servericon` `/avatar` `/banner` `/embed`",
            "CommunautÃ©": "`/level` `/levels_top` `/rep_give` `/rep_top` `/suggest` `/faq` `/afk` `/starboard_setup`",
            "Automation": "`/autoresponder_add` `/sticky_set` `/ticket_panel` `/role_panel` `/announce` `/server_backup`",
            "Staff avancÃ©": "`/note_add` `/note_list` `/massrole_add` `/lockdown` `/unlockdown` `/clean_user` `/security_scan`",
            "Bot": "`/ping` `/botinfo` `/serverinfo` `/leaderboard_message`",
        }
        embeds = []
        for title, command_list in sections.items():
            embed = ui.make_embed(f"Nova Help â€¢ {title}", command_list)
            embed.add_field(name="Style", value="Slash commands, embeds propres, permissions et rÃ©ponses fluides.", inline=False)
            embeds.append(embed)
        await pages.Paginator(pages=embeds).respond(ctx.interaction, ephemeral=True)

