import asyncio

import discord
from discord.ext import commands

from utils import ui


class TimerCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="timer", description="Lance un timer simple et propre.")
    async def timer(self, ctx: discord.ApplicationContext, minutes: int = 1, message: str = "Timer terminÃ©"):
        if minutes < 1 or minutes > 1440:
            return await ui.respond(ctx, ui.warning("DurÃ©e invalide", "Choisis entre 1 minute et 24h."), ephemeral=True)
        await ui.respond(ctx, ui.success("Timer lancÃ©", f"Je te prÃ©viens dans `{minutes} min`."))

        async def finish():
            await asyncio.sleep(minutes * 60)
            await ctx.channel.send(ctx.author.mention, embed=ui.info("Timer terminÃ©", message))

        self.bot.loop.create_task(finish())

