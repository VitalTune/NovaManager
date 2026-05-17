import datetime as dt

import discord
from discord.ext import commands

from utils import ui


class MuteCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="mute", description="Met un membre en timeout Discord.")
    @commands.has_permissions(moderate_members=True)
    @commands.bot_has_permissions(moderate_members=True)
    async def mute(self, ctx: discord.ApplicationContext, member: discord.Member, minutes: int = 10, reason: str = "Aucune raison fournie"):
        if minutes < 1 or minutes > 40320:
            return await ui.respond(ctx, ui.warning("DurÃ©e invalide", "Choisis entre 1 minute et 28 jours."), ephemeral=True)
        if member.top_role >= ctx.author.top_role and ctx.author.id != ctx.guild.owner_id:
            return await ui.respond(ctx, ui.error("HiÃ©rarchie protÃ©gÃ©e", "Tu ne peux pas timeout ce membre."), ephemeral=True)

        await member.timeout_for(dt.timedelta(minutes=minutes), reason=f"{reason} â€¢ par {ctx.author}")
        await ui.respond(ctx, ui.success("Membre mis en silence", f"{member.mention} est timeout pendant `{minutes} min`.\nRaison: {reason}"))

