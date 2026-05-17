import discord
from discord.ext import commands

from utils import ui


class DeleteCategoryCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="delete_category", description="Supprime une catÃ©gorie.")
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def delete_category(self, ctx: discord.ApplicationContext, category: discord.CategoryChannel, reason: str = "Aucune raison fournie"):
        if category.channels:
            return await ui.respond(ctx, ui.warning("CatÃ©gorie non vide", "DÃ©place ou supprime ses salons avant."), ephemeral=True)
        await category.delete(reason=f"{reason} â€¢ par {ctx.author}")
        await ui.respond(ctx, ui.success("CatÃ©gorie supprimÃ©e", f"`{category.name}` a disparu proprement."))

