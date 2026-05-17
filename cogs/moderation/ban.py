import discord
from discord.ext import commands

from utils import ui


class BanCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="ban", description="Bannit un membre avec une raison proprement enregistrÃ©e.")
    @commands.has_permissions(ban_members=True)
    @commands.bot_has_permissions(ban_members=True)
    async def ban(self, ctx: discord.ApplicationContext, member: discord.Member, reason: str = "Aucune raison fournie"):
        if member.id == ctx.author.id:
            return await ui.respond(ctx, ui.error("Action impossible", "Tu ne peux pas te bannir toi-mÃªme."), ephemeral=True)
        if member.top_role >= ctx.author.top_role and ctx.author.id != ctx.guild.owner_id:
            return await ui.respond(ctx, ui.error("HiÃ©rarchie protÃ©gÃ©e", "Ce membre est au-dessus ou au mÃªme niveau que toi."), ephemeral=True)

        await member.ban(reason=f"{reason} â€¢ par {ctx.author}")
        embed = ui.success("Membre banni", f"{member.mention} a Ã©tÃ© retirÃ© du serveur.")
        ui.add_fields(embed, [
            ("ModÃ©rateur", ctx.author.mention, True),
            ("Raison", reason, False),
        ])
        embed.set_thumbnail(url=ui.avatar_url(member))
        await ui.respond(ctx, embed)

