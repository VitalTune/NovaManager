import sqlite3
from pathlib import Path

import discord
from discord.ext import commands

from utils import ui


DB = Path("Data") / "moderation.db"


class RemoveWarnCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="remove_warn", description="Supprime un avertissement prÃ©cis par ID.")
    @commands.has_permissions(manage_messages=True)
    async def remove_warn(self, ctx: discord.ApplicationContext, warn_id: int):
        with sqlite3.connect(DB) as conn:
            deleted = conn.execute("DELETE FROM warns WHERE guild_id = ? AND id = ?", (ctx.guild.id, warn_id)).rowcount
        if deleted:
            await ui.respond(ctx, ui.success("Avertissement retirÃ©", f"L'avertissement `#{warn_id}` a Ã©tÃ© supprimÃ©."))
        else:
            await ui.respond(ctx, ui.warning("Introuvable", f"Aucun avertissement `#{warn_id}` sur ce serveur."), ephemeral=True)

