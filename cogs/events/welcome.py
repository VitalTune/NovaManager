import discord
from discord.ext import commands
import sqlite3
from pathlib import Path

from utils import ui

DB = Path("Data") / "config.db"
DB.parent.mkdir(exist_ok=True)


class SetWelcomeCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        with sqlite3.connect(DB) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS welcome (guild_id INTEGER PRIMARY KEY, channel_id INTEGER, message TEXT)")
            self.config = {row[0]: (row[1], row[2]) for row in conn.execute("SELECT guild_id, channel_id, message FROM welcome")}

    @commands.slash_command(name="set_welcome", description="Configure le message de bienvenue.")
    @commands.has_permissions(manage_guild=True)
    async def set_welcome(self, ctx: discord.ApplicationContext, channel: discord.TextChannel, message: str):
        self.config[ctx.guild.id] = (channel.id, message)
        with sqlite3.connect(DB) as conn:
            conn.execute("REPLACE INTO welcome VALUES (?, ?, ?)", (ctx.guild.id, channel.id, message))
        await ui.respond(ctx, ui.success("Bienvenue configurÃ©e", f"Les nouveaux membres seront accueillis dans {channel.mention}."))


class WelcomeCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        config_cog = self.bot.get_cog("SetWelcomeCog")
        if not config_cog or member.guild.id not in config_cog.config:
            return
        channel_id, message = config_cog.config[member.guild.id]
        channel = member.guild.get_channel(channel_id)
        if not channel:
            return
        text = message.replace("{user}", member.mention).replace("{server}", member.guild.name).replace("{count}", str(member.guild.member_count))
        embed = ui.success(f"Bienvenue {member.display_name}", text)
        embed.set_thumbnail(url=ui.avatar_url(member))
        await channel.send(member.mention, embed=embed)

