import discord
from discord.ext import commands

from utils import ui


class RoleInfoCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="roleinfo", description="Affiche les informations d'un rÃ´le.")
    async def roleinfo(self, ctx: discord.ApplicationContext, role: discord.Role):
        embed = ui.info(f"RÃ´le â€¢ {role.name}")
        embed.color = role.color if role.color.value else discord.Color(ui.INFO)
        ui.add_fields(embed, [
            ("Mention", role.mention, True),
            ("ID", str(role.id), True),
            ("Membres", str(len(role.members)), True),
            ("Position", str(role.position), True),
            ("Couleur", str(role.color), True),
            ("CrÃ©Ã© le", discord.utils.format_dt(role.created_at, "F"), False),
        ])
        await ui.respond(ctx, embed)

