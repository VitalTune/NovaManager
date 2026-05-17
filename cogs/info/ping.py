import discord
from discord.ext import commands

from utils import ui


class PingCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="ping", description="Mesure la latence de NovaManager.")
    async def ping(self, ctx: discord.ApplicationContext):
        await ui.respond(ctx, ui.success("Pong", f"Latence websocket: `{self.bot.latency * 1000:.0f} ms`."))

