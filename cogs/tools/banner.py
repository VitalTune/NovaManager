import discord
from discord.ext import commands

from utils import ui


class BannerCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="banner", description="Affiche la banniÃ¨re d'un utilisateur.")
    async def banner(self, ctx: discord.ApplicationContext, user: discord.User | None = None):
        user = user or ctx.author
        fetched = await self.bot.fetch_user(user.id)
        if not fetched.banner:
            return await ui.respond(ctx, ui.info("Aucune banniÃ¨re", f"{user.mention} n'a pas de banniÃ¨re publique."), ephemeral=True)
        embed = ui.info(f"BanniÃ¨re â€¢ {user}")
        embed.set_image(url=fetched.banner.url)
        await ui.respond(ctx, embed)

