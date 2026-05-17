import sqlite3
from pathlib import Path

import discord
from discord.ext import commands

from utils import ui


DB = Path("Data") / "moderation.db"
DB.parent.mkdir(exist_ok=True)


def init_db():
    with sqlite3.connect(DB) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS warns (id INTEGER PRIMARY KEY AUTOINCREMENT, guild_id INTEGER, user_id INTEGER, user_name TEXT, moderator_id INTEGER, reason TEXT, created_at TEXT)"
        )


class WarnCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        init_db()

    @commands.slash_command(name="warn", description="Ajoute un avertissement Ã  un membre.")
    @commands.has_permissions(manage_messages=True)
    async def warn(self, ctx: discord.ApplicationContext, member: discord.Member, reason: str = "Aucune raison fournie"):
        with sqlite3.connect(DB) as conn:
            conn.execute(
                "INSERT INTO warns (guild_id, user_id, user_name, moderator_id, reason, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (ctx.guild.id, member.id, str(member), ctx.author.id, reason, ui.now().isoformat()),
            )
            count = conn.execute("SELECT COUNT(*) FROM warns WHERE guild_id = ? AND user_id = ?", (ctx.guild.id, member.id)).fetchone()[0]
        embed = ui.warning("Avertissement ajoutÃ©", f"{member.mention} totalise maintenant `{count}` avertissement(s).")
        ui.add_fields(embed, [("ModÃ©rateur", ctx.author.mention, True), ("Raison", reason, False)])
        await ui.respond(ctx, embed)


class WarningsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        init_db()

    @commands.slash_command(name="warnings", description="Affiche les avertissements d'un membre.")
    @commands.has_permissions(manage_messages=True)
    async def warnings(self, ctx: discord.ApplicationContext, member: discord.Member):
        with sqlite3.connect(DB) as conn:
            rows = conn.execute(
                "SELECT id, moderator_id, reason, created_at FROM warns WHERE guild_id = ? AND user_id = ? ORDER BY id DESC LIMIT 10",
                (ctx.guild.id, member.id),
            ).fetchall()
        embed = ui.info(f"Avertissements â€¢ {member.display_name}", f"Total affichÃ©: `{len(rows)}`")
        embed.set_thumbnail(url=ui.avatar_url(member))
        if rows:
            for warn_id, moderator_id, reason, created_at in rows:
                embed.add_field(name=f"#{warn_id}", value=f"Par <@{moderator_id}> â€¢ {reason}\n`{created_at[:19]}`", inline=False)
        else:
            embed.description = "Aucun avertissement. Dossier propre."
        await ui.respond(ctx, embed)

