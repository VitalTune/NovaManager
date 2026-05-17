import discord
from discord.ext import commands, pages

from utils import ui


class BannedMembersCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="banned_members", description="Liste les membres bannis.")
    @commands.has_permissions(ban_members=True)
    async def banned_members(self, ctx: discord.ApplicationContext):
        bans = [entry async for entry in ctx.guild.bans()]
        if not bans:
            return await ui.respond(ctx, ui.info("Aucun ban", "La liste des bannis est vide."))
        embeds = []
        for chunk_index in range(0, len(bans), 10):
            embed = ui.info("Membres bannis", f"Page {chunk_index // 10 + 1}")
            for entry in bans[chunk_index:chunk_index + 10]:
                embed.add_field(name=str(entry.user), value=f"Raison: {entry.reason or 'Aucune'}", inline=False)
            embeds.append(embed)
        paginator = pages.Paginator(pages=embeds)
        await paginator.respond(ctx.interaction, ephemeral=True)

