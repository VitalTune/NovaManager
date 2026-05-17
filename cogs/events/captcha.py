import random
import sqlite3
import string
from pathlib import Path

import discord
from discord.ext import commands

from utils import ui

DB = Path("Data") / "config.db"
DB.parent.mkdir(exist_ok=True)


class SetCaptchaCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        with sqlite3.connect(DB) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS captcha (guild_id INTEGER PRIMARY KEY, channel_id INTEGER, difficulty INTEGER)")
            self.config = {row[0]: (row[1], row[2]) for row in conn.execute("SELECT guild_id, channel_id, difficulty FROM captcha")}

    @commands.slash_command(name="set_captcha", description="Configure un captcha texte rapide.")
    @commands.has_permissions(manage_guild=True)
    async def set_captcha(self, ctx: discord.ApplicationContext, channel: discord.TextChannel, difficulty: int = 4):
        if difficulty < 3 or difficulty > 10:
            return await ui.respond(ctx, ui.warning("DifficultÃ© invalide", "Choisis entre 3 et 10 caractÃ¨res."), ephemeral=True)
        self.config[ctx.guild.id] = (channel.id, difficulty)
        with sqlite3.connect(DB) as conn:
            conn.execute("REPLACE INTO captcha VALUES (?, ?, ?)", (ctx.guild.id, channel.id, difficulty))
        await ui.respond(ctx, ui.success("Captcha configurÃ©", f"Challenge dans {channel.mention} avec `{difficulty}` caractÃ¨res."))


class CaptchaCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.pending: dict[int, str] = {}

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        config_cog = self.bot.get_cog("SetCaptchaCog")
        if not config_cog or member.guild.id not in config_cog.config:
            return
        channel_id, difficulty = config_cog.config[member.guild.id]
        channel = member.guild.get_channel(channel_id)
        if not channel:
            return
        code = "".join(random.choices(string.ascii_uppercase + string.digits, k=difficulty))
        self.pending[member.id] = code
        embed = ui.info("VÃ©rification Nova", f"{member.mention}, recopie ce code pour dÃ©bloquer ton arrivÃ©e:\n`{code}`")
        await channel.send(member.mention, embed=embed, delete_after=120)

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or not message.guild:
            return
        config_cog = self.bot.get_cog("SetCaptchaCog")
        if not config_cog or message.guild.id not in config_cog.config:
            return
        channel_id, _ = config_cog.config[message.guild.id]
        if message.channel.id != channel_id or message.author.id not in self.pending:
            return
        if message.content.strip().upper() == self.pending[message.author.id]:
            self.pending.pop(message.author.id, None)
            await message.reply(embed=ui.success("Captcha validÃ©", "Bienvenue, accÃ¨s confirmÃ©."), delete_after=10)
        else:
            await message.reply(embed=ui.warning("Code incorrect", "RÃ©essaie doucement, tu y es presque."), delete_after=8)

