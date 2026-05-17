import discord
from discord.ext import commands

from utils import ui


COLOR_MAP = {
    "violet": ui.PRIMARY,
    "bleu": ui.INFO,
    "vert": ui.SUCCESS,
    "jaune": ui.WARNING,
    "rouge": ui.DANGER,
}


class EmbedCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="embed", description="CrÃ©e un embed moderne en une commande.")
    @commands.has_permissions(manage_messages=True)
    async def embed(
        self,
        ctx: discord.ApplicationContext,
        title: str,
        description: str,
        color: discord.Option(str, choices=list(COLOR_MAP.keys())) = "violet",
        image_url: str | None = None,
        channel: discord.TextChannel | None = None,
    ):
        embed = ui.make_embed(title, description, color=COLOR_MAP[color], author=ctx.author)
        if image_url:
            embed.set_image(url=image_url)
        target = channel or ctx.channel
        await target.send(embed=embed)
        await ui.respond(ctx, ui.success("Embed envoyÃ©", f"PubliÃ© dans {target.mention}."), ephemeral=True)

