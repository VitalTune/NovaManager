import discord
from discord.ext import commands

from utils import ui


class ClearCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="clear", description="Supprime rapidement des messages dans le salon.")
    @commands.has_permissions(manage_messages=True)
    @commands.bot_has_permissions(manage_messages=True)
    async def clear(self, ctx: discord.ApplicationContext, amount: int, member: discord.Member | None = None):
        if amount < 1 or amount > 500:
            return await ui.respond(ctx, ui.warning("Volume invalide", "Choisis un nombre entre 1 et 500."), ephemeral=True)

        await ctx.defer(ephemeral=True)

        def check(message: discord.Message) -> bool:
            return member is None or message.author.id == member.id

        deleted = await ctx.channel.purge(limit=amount, check=check, reason=f"Clear par {ctx.author}")
        target = f" de {member.mention}" if member else ""
        await ctx.followup.send(embed=ui.success("Salon nettoyÃ©", f"{len(deleted)} message(s){target} supprimÃ©(s)."), ephemeral=True)

