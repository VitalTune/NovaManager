import discord
from discord.ext import commands

from utils import ui


class RenewCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="renew", description="RecrÃ©e un salon Ã  l'identique pour repartir propre.")
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def renew(self, ctx: discord.ApplicationContext, channel: discord.TextChannel | None = None, reason: str = "Salon renouvelÃ©"):
        channel = channel or ctx.channel
        position = channel.position
        new_channel = await channel.clone(reason=f"{reason} â€¢ par {ctx.author}")
        await new_channel.edit(position=position)
        await channel.delete(reason=f"{reason} â€¢ par {ctx.author}")
        await new_channel.send(embed=ui.success("Salon renouvelÃ©", f"Nouvelle instance crÃ©Ã©e par {ctx.author.mention}."))

