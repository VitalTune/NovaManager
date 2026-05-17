import discord
from discord.ext import commands

from utils import ui


class DeafenCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="deafen", description="Rend un membre sourd en vocal.")
    @commands.has_permissions(deafen_members=True)
    @commands.bot_has_permissions(deafen_members=True)
    async def deafen(self, ctx: discord.ApplicationContext, member: discord.Member, enabled: bool = True, reason: str = "Aucune raison fournie"):
        if not member.voice:
            return await ui.respond(ctx, ui.warning("Pas en vocal", "Ce membre n'est connectÃ© Ã  aucun salon vocal."), ephemeral=True)
        await member.edit(deafen=enabled, reason=f"{reason} â€¢ par {ctx.author}")
        state = "rendu sourd" if enabled else "rÃ©activÃ©"
        await ui.respond(ctx, ui.success("Vocal mis Ã  jour", f"{member.mention} a Ã©tÃ© {state}."))

