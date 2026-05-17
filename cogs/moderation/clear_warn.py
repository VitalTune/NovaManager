import sqlite3
from pathlib import Path

import discord
from discord.ext import commands

from utils import ui


DB = Path("Data") / "moderation.db"


class ClearWarnCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="clear_warn", description="Supprime les avertissements d'un membre.")
    @commands.has_permissions(manage_messages=True)
    async def clear_warn(self, ctx: discord.ApplicationContext, member: discord.Member, warn_id: int | None = None):
        with sqlite3.connect(DB) as conn:
            if warn_id:
                deleted = conn.execute(
                    "DELETE FROM warns WHERE guild_id = ? AND user_id = ? AND id = ?",
                    (ctx.guild.id, member.id, warn_id),
                ).rowcount
            else:
                deleted = conn.execute(
                    "DELETE FROM warns WHERE guild_id = ? AND user_id = ?",
                    (ctx.guild.id, member.id),
                ).rowcount
        await ui.respond(ctx, ui.success("Avertissements nettoyÃ©s", f"`{deleted}` entrÃ©e(s) supprimÃ©e(s) pour {member.mention}."))

