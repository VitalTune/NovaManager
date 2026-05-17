import discord
from discord.ext import commands

from utils import ui


class CreateChannelCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="create_channel", description="CrÃ©e un salon texte, vocal, annonce ou forum.")
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def create_channel(
        self,
        ctx: discord.ApplicationContext,
        name: str,
        kind: discord.Option(str, choices=["texte", "vocal", "annonce", "forum"]) = "texte",
        category: discord.CategoryChannel | None = None,
    ):
        if kind == "vocal":
            channel = await ctx.guild.create_voice_channel(name=name, category=category, reason=f"CrÃ©Ã© par {ctx.author}")
        elif kind == "annonce":
            channel = await ctx.guild.create_text_channel(name=name, category=category, topic="Salon d'annonces NovaManager", reason=f"CrÃ©Ã© par {ctx.author}")
        elif kind == "forum":
            channel = await ctx.guild.create_forum_channel(name=name, category=category, reason=f"CrÃ©Ã© par {ctx.author}")
        else:
            channel = await ctx.guild.create_text_channel(name=name, category=category, reason=f"CrÃ©Ã© par {ctx.author}")
        await ui.respond(ctx, ui.success("Salon crÃ©Ã©", f"{channel.mention} est prÃªt."))

