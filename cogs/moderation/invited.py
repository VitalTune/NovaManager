import discord
from discord.ext import commands

from utils import ui


class InvitedCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="invited", description="Estime qui a invitÃ© un membre via les liens actuels.")
    @commands.has_permissions(manage_guild=True)
    async def invited(self, ctx: discord.ApplicationContext, member: discord.Member):
        embed = ui.info("Historique d'invitation", f"Discord ne donne pas l'inviteur exact rÃ©troactivement sans tracker actif.")
        ui.add_fields(embed, [
            ("Membre", member.mention, True),
            ("ArrivÃ©", discord.utils.format_dt(member.joined_at, "R") if member.joined_at else "Inconnu", True),
            ("Conseil", "Utilise `/leaderboard_invite` et `/invites` pour suivre les liens actifs.", False),
        ])
        await ui.respond(ctx, embed, ephemeral=True)

