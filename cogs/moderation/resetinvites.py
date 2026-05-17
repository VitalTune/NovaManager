import discord
from discord.ext import commands

from utils import ui


class ResetInvitesCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="resetinvites", description="Supprime tous les liens d'invitation du serveur.")
    @commands.has_permissions(manage_guild=True)
    @commands.bot_has_permissions(manage_guild=True)
    async def resetinvites(self, ctx: discord.ApplicationContext):
        invites = await ctx.guild.invites()
        count = 0
        for invite in invites:
            await invite.delete(reason=f"Reset invites par {ctx.author}")
            count += 1
        await ui.respond(ctx, ui.success("Invitations rÃ©initialisÃ©es", f"`{count}` lien(s) supprimÃ©(s)."))

