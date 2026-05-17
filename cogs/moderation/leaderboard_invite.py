import discord
from discord.ext import commands

from utils import ui


class InviteLeaderboardCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="leaderboard_invite", description="Classement des invitations actives.")
    @commands.has_permissions(manage_guild=True)
    async def leaderboard_invite(self, ctx: discord.ApplicationContext):
        totals: dict[int, int] = {}
        for invite in await ctx.guild.invites():
            if invite.inviter:
                totals[invite.inviter.id] = totals.get(invite.inviter.id, 0) + (invite.uses or 0)
        embed = ui.info("Top invitations")
        if totals:
            for index, (user_id, uses) in enumerate(sorted(totals.items(), key=lambda item: item[1], reverse=True)[:10], start=1):
                embed.add_field(name=f"#{index}", value=f"<@{user_id}> â€¢ `{uses}` invitation(s)", inline=False)
        else:
            embed.description = "Aucune invitation active Ã  analyser."
        await ui.respond(ctx, embed)

