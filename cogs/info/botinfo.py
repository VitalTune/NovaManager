import platform

import discord
from discord.ext import commands

from utils import ui


class BotInfoCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="botinfo", description="Affiche les informations de NovaManager.")
    async def botinfo(self, ctx: discord.ApplicationContext):
        embed = ui.info("NovaManager", "Bot Discord modulaire, sobre et construit avec Pycord.")
        embed.set_thumbnail(url=ui.avatar_url(self.bot.user))
        ui.add_fields(embed, [
            ("Serveurs", str(len(self.bot.guilds)), True),
            ("Utilisateurs visibles", str(len(self.bot.users)), True),
            ("Latence", f"{self.bot.latency * 1000:.0f} ms", True),
            ("Python", platform.python_version(), True),
            ("Pycord", discord.__version__, True),
            ("Commandes", str(len(self.bot.application_commands)), True),
        ])
        await ui.respond(ctx, embed)

