import discord
from discord.ext import commands

from utils import ui


class CreateCategoryCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="create_category", description="CrÃ©e une catÃ©gorie.")
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def create_category(self, ctx: discord.ApplicationContext, name: str):
        category = await ctx.guild.create_category(name=name, reason=f"CrÃ©Ã©e par {ctx.author}")
        await ui.respond(ctx, ui.success("CatÃ©gorie crÃ©Ã©e", f"`{category.name}` est prÃªte."))

