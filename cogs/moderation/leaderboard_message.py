import discord
from discord.ext import commands

from utils import ui


class MessageLeaderboardCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.counts: dict[int, dict[int, int]] = {}

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or not message.guild:
            return
        guild_counts = self.counts.setdefault(message.guild.id, {})
        guild_counts[message.author.id] = guild_counts.get(message.author.id, 0) + 1

    @commands.slash_command(name="leaderboard_message", description="Classement messages depuis le dernier dÃ©marrage.")
    async def leaderboard_message(self, ctx: discord.ApplicationContext):
        guild_counts = self.counts.get(ctx.guild.id, {})
        embed = ui.info("Top messages live", "Classement depuis le dernier dÃ©marrage du bot.")
        if guild_counts:
            for index, (user_id, count) in enumerate(sorted(guild_counts.items(), key=lambda item: item[1], reverse=True)[:10], start=1):
                embed.add_field(name=f"#{index}", value=f"<@{user_id}> â€¢ `{count}` message(s)", inline=False)
        else:
            embed.description = "Pas encore assez d'activitÃ© depuis le dÃ©marrage."
        await ui.respond(ctx, embed)

