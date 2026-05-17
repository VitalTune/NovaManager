import discord
from discord.ext import commands

from utils import ui


class UnbanCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="unban", description="DÃ©bannit un utilisateur par ID.")
    @commands.has_permissions(ban_members=True)
    @commands.bot_has_permissions(ban_members=True)
    async def unban(self, ctx: discord.ApplicationContext, user_id: str, reason: str = "Aucune raison fournie"):
        try:
            user = await self.bot.fetch_user(int(user_id))
        except ValueError:
            return await ui.respond(ctx, ui.error("ID invalide", "Donne l'identifiant numÃ©rique de l'utilisateur."), ephemeral=True)
        await ctx.guild.unban(user, reason=f"{reason} â€¢ par {ctx.author}")
        await ui.respond(ctx, ui.success("Utilisateur dÃ©banni", f"`{user}` peut revenir.\nRaison: {reason}"))

