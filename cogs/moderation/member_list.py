import discord
from discord.ext import commands, pages

from utils import ui


class MemberListCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="member_list", description="Liste les membres du serveur par pages.")
    async def member_list(self, ctx: discord.ApplicationContext, include_bots: bool = True):
        members = [m for m in ctx.guild.members if include_bots or not m.bot]
        members.sort(key=lambda member: member.display_name.lower())
        embeds = []
        for index in range(0, len(members), 20):
            embed = ui.info("Liste des membres", f"{len(members)} membre(s) â€¢ Page {index // 20 + 1}")
            embed.description = "\n".join(f"`{m.id}` â€¢ {m.mention}" for m in members[index:index + 20])
            embeds.append(embed)
        paginator = pages.Paginator(pages=embeds or [ui.info("Liste vide")])
        await paginator.respond(ctx.interaction, ephemeral=True)

