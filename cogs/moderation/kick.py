import sqlite3
from pathlib import Path

import discord
from discord.ext import commands

from utils import ui


DB = Path("Data") / "moderation.db"
DB.parent.mkdir(exist_ok=True)


def record_kick(guild_id: int, user_id: int, user_name: str, moderator_id: int, reason: str):
    with sqlite3.connect(DB) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS kicks (guild_id INTEGER, user_id INTEGER, user_name TEXT, moderator_id INTEGER, reason TEXT, created_at TEXT)"
        )
        conn.execute(
            "INSERT INTO kicks VALUES (?, ?, ?, ?, ?, ?)",
            (guild_id, user_id, user_name, moderator_id, reason, ui.now().isoformat()),
        )


class KickCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="kick", description="Expulse un membre du serveur.")
    @commands.has_permissions(kick_members=True)
    @commands.bot_has_permissions(kick_members=True)
    async def kick(self, ctx: discord.ApplicationContext, member: discord.Member, reason: str = "Aucune raison fournie"):
        if member.id == ctx.author.id:
            return await ui.respond(ctx, ui.error("Action impossible", "Tu ne peux pas t'expulser toi-mÃªme."), ephemeral=True)
        if member.top_role >= ctx.author.top_role and ctx.author.id != ctx.guild.owner_id:
            return await ui.respond(ctx, ui.error("HiÃ©rarchie protÃ©gÃ©e", "Ce membre est au-dessus ou au mÃªme niveau que toi."), ephemeral=True)

        record_kick(ctx.guild.id, member.id, str(member), ctx.author.id, reason)
        await member.kick(reason=f"{reason} â€¢ par {ctx.author}")
        embed = ui.success("Membre expulsÃ©", f"{member.mention} a Ã©tÃ© expulsÃ© avec un dossier propre.")
        ui.add_fields(embed, [("ModÃ©rateur", ctx.author.mention, True), ("Raison", reason, False)])
        embed.set_thumbnail(url=ui.avatar_url(member))
        await ui.respond(ctx, embed)


class KickedCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="kicked", description="Affiche les derniÃ¨res expulsions du serveur.")
    @commands.has_permissions(kick_members=True)
    async def kicked(self, ctx: discord.ApplicationContext):
        with sqlite3.connect(DB) as conn:
            rows = conn.execute(
                "SELECT user_name, moderator_id, reason, created_at FROM kicks WHERE guild_id = ? ORDER BY created_at DESC LIMIT 10",
                (ctx.guild.id,),
            ).fetchall()

        if not rows:
            return await ui.respond(ctx, ui.info("Aucune expulsion", "Le registre est propre pour ce serveur."))

        embed = ui.info("DerniÃ¨res expulsions", "Les 10 actions les plus rÃ©centes.")
        for user_name, moderator_id, reason, created_at in rows:
            embed.add_field(name=user_name, value=f"Par <@{moderator_id}> â€¢ {reason}\n`{created_at[:19]}`", inline=False)
        await ui.respond(ctx, embed)

