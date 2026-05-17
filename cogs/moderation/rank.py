import discord
from discord.ext import commands

from utils import ui


class RankCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="rank", description="Ajoute un rÃ´le Ã  un membre.")
    @commands.has_permissions(manage_roles=True)
    @commands.bot_has_permissions(manage_roles=True)
    async def rank(self, ctx: discord.ApplicationContext, member: discord.Member, role: discord.Role, reason: str = "Aucune raison fournie"):
        if role >= ctx.guild.me.top_role:
            return await ui.respond(ctx, ui.error("RÃ´le trop haut", "Place mon rÃ´le au-dessus de celui-ci."), ephemeral=True)
        if role >= ctx.author.top_role and ctx.author.id != ctx.guild.owner_id:
            return await ui.respond(ctx, ui.error("HiÃ©rarchie protÃ©gÃ©e", "Tu ne peux pas attribuer ce rÃ´le."), ephemeral=True)
        if role in member.roles:
            return await ui.respond(ctx, ui.info("DÃ©jÃ  attribuÃ©", f"{member.mention} possÃ¨de dÃ©jÃ  {role.mention}."), ephemeral=True)
        await member.add_roles(role, reason=f"{reason} â€¢ par {ctx.author}")
        await ui.respond(ctx, ui.success("RÃ´le ajoutÃ©", f"{member.mention} reÃ§oit {role.mention}.\nRaison: {reason}"))

