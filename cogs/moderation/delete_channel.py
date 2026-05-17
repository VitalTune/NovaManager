import discord
from discord.ext import commands

from utils import ui


class DeleteChannelCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="delete_channel", description="Supprime un salon avec confirmation.")
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def delete_channel(self, ctx: discord.ApplicationContext, channel: discord.abc.GuildChannel | None = None, reason: str = "Aucune raison fournie"):
        channel = channel or ctx.channel
        view = ui.ConfirmView(ctx.author)
        await ctx.respond(embed=ui.warning("Confirmation requise", f"Supprimer `{channel.name}` ?"), view=view, ephemeral=True)
        await view.wait()
        if not view.value:
            return await ctx.followup.send(embed=ui.info("AnnulÃ©", "Aucun salon supprimÃ©."), ephemeral=True)
        await channel.delete(reason=f"{reason} â€¢ par {ctx.author}")
        await ctx.followup.send(embed=ui.success("Salon supprimÃ©", f"`{channel.name}` a Ã©tÃ© supprimÃ©."), ephemeral=True)

