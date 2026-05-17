import discord
from discord.ext import commands

from utils import ui


class MemberCountCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="member_count", description="Affiche les statistiques membres.")
    async def member_count(self, ctx: discord.ApplicationContext):
        humans = len([m for m in ctx.guild.members if not m.bot])
        bots = len([m for m in ctx.guild.members if m.bot])
        embed = ui.info("Population serveur")
        ui.add_fields(embed, [
            ("Total", str(ctx.guild.member_count), True),
            ("Humains", str(humans), True),
            ("Bots", str(bots), True),
        ])
        await ui.respond(ctx, embed)

