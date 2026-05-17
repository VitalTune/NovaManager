import discord
from discord.ext import commands

from utils import ui


class UserInfoCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="userinfo", description="Carte d'identitÃ© complÃ¨te d'un membre.")
    async def userinfo(self, ctx: discord.ApplicationContext, member: discord.Member | None = None):
        member = member or ctx.author
        roles = [role.mention for role in member.roles if role != ctx.guild.default_role]
        embed = ui.info(f"Profil â€¢ {member.display_name}", author=member)
        embed.set_thumbnail(url=ui.avatar_url(member))
        ui.add_fields(embed, [
            ("ID", str(member.id), True),
            ("Bot", "Oui" if member.bot else "Non", True),
            ("Statut", str(member.status).title(), True),
            ("CrÃ©ation", discord.utils.format_dt(member.created_at, "R"), True),
            ("ArrivÃ©e", discord.utils.format_dt(member.joined_at, "R") if member.joined_at else "Inconnue", True),
            ("RÃ´les", ", ".join(roles[-15:]) if roles else "Aucun rÃ´le", False),
        ])
        await ui.respond(ctx, embed)

