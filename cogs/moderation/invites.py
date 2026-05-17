import discord
from discord.ext import commands

from utils import ui


class InvitesCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="invites", description="Affiche les invitations crÃ©Ã©es par un membre.")
    @commands.has_permissions(manage_guild=True)
    async def invites(self, ctx: discord.ApplicationContext, member: discord.Member | None = None):
        member = member or ctx.author
        invites = [invite for invite in await ctx.guild.invites() if invite.inviter and invite.inviter.id == member.id]
        uses = sum(invite.uses or 0 for invite in invites)
        embed = ui.info(f"Invitations â€¢ {member.display_name}", f"`{uses}` utilisation(s) sur `{len(invites)}` lien(s).")
        for invite in invites[:10]:
            embed.add_field(name=f"/{invite.code}", value=f"Utilisations: `{invite.uses or 0}` â€¢ Salon: {invite.channel.mention}", inline=False)
        await ui.respond(ctx, embed)

