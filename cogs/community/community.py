import asyncio
import sqlite3
from pathlib import Path

import discord
from discord.ext import commands

from utils import ui


DB = Path("Data") / "community.db"
DB.parent.mkdir(exist_ok=True)


def init_db():
    with sqlite3.connect(DB) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS levels (guild_id INTEGER, user_id INTEGER, xp INTEGER DEFAULT 0, messages INTEGER DEFAULT 0, UNIQUE(guild_id, user_id))")
        conn.execute("CREATE TABLE IF NOT EXISTS reputation (guild_id INTEGER, giver_id INTEGER, target_id INTEGER, reason TEXT, created_at TEXT)")
        conn.execute("CREATE TABLE IF NOT EXISTS staff_notes (id INTEGER PRIMARY KEY AUTOINCREMENT, guild_id INTEGER, user_id INTEGER, author_id INTEGER, note TEXT, created_at TEXT)")
        conn.execute("CREATE TABLE IF NOT EXISTS autoresponses (guild_id INTEGER, trigger TEXT, response TEXT, UNIQUE(guild_id, trigger))")
        conn.execute("CREATE TABLE IF NOT EXISTS sticky (guild_id INTEGER, channel_id INTEGER PRIMARY KEY, message TEXT, last_message_id INTEGER)")
        conn.execute("CREATE TABLE IF NOT EXISTS starboard (guild_id INTEGER PRIMARY KEY, channel_id INTEGER, threshold INTEGER)")


def level_from_xp(xp: int) -> int:
    return int((xp / 100) ** 0.5)


class CommunityCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.xp_cooldown: set[tuple[int, int]] = set()
        init_db()

    @commands.slash_command(name="level", description="Affiche le niveau d'un membre.")
    async def level(self, ctx: discord.ApplicationContext, member: discord.Member | None = None):
        member = member or ctx.author
        with sqlite3.connect(DB) as conn:
            row = conn.execute("SELECT xp, messages FROM levels WHERE guild_id = ? AND user_id = ?", (ctx.guild.id, member.id)).fetchone()
        xp, messages = row if row else (0, 0)
        lvl = level_from_xp(xp)
        next_xp = (lvl + 1) ** 2 * 100
        embed = ui.info(f"Niveau â€¢ {member.display_name}", f"Niveau `{lvl}` â€¢ `{xp}/{next_xp}` XP")
        embed.set_thumbnail(url=ui.avatar_url(member))
        ui.add_fields(embed, [("Messages", str(messages), True), ("Progression", f"{max(0, next_xp - xp)} XP avant le prochain niveau", True)])
        await ui.respond(ctx, embed)

    @commands.slash_command(name="levels_top", description="Classement XP du serveur.")
    async def levels_top(self, ctx: discord.ApplicationContext):
        with sqlite3.connect(DB) as conn:
            rows = conn.execute("SELECT user_id, xp, messages FROM levels WHERE guild_id = ? ORDER BY xp DESC LIMIT 10", (ctx.guild.id,)).fetchall()
        embed = ui.info("Classement niveaux")
        if not rows:
            embed.description = "Aucun XP enregistrÃ© pour l'instant."
        for index, (user_id, xp, messages) in enumerate(rows, start=1):
            embed.add_field(name=f"#{index}", value=f"<@{user_id}> â€¢ Niveau `{level_from_xp(xp)}` â€¢ `{xp}` XP â€¢ `{messages}` messages", inline=False)
        await ui.respond(ctx, embed)

    @commands.slash_command(name="rep_give", description="Donne un point de rÃ©putation.")
    async def rep_give(self, ctx: discord.ApplicationContext, member: discord.Member, reason: str = "Belle contribution"):
        if member.bot or member.id == ctx.author.id:
            return await ui.respond(ctx, ui.warning("RÃ©putation impossible", "Choisis un autre membre humain."), ephemeral=True)
        with sqlite3.connect(DB) as conn:
            recent = conn.execute(
                "SELECT created_at FROM reputation WHERE guild_id = ? AND giver_id = ? AND target_id = ? ORDER BY created_at DESC LIMIT 1",
                (ctx.guild.id, ctx.author.id, member.id),
            ).fetchone()
            if recent:
                return await ui.respond(ctx, ui.warning("DÃ©jÃ  donnÃ©", "Tu as dÃ©jÃ  donnÃ© de la rÃ©putation Ã  ce membre. Garde Ã§a rare et utile."), ephemeral=True)
            conn.execute("INSERT INTO reputation VALUES (?, ?, ?, ?, ?)", (ctx.guild.id, ctx.author.id, member.id, reason, ui.now().isoformat()))
        await ui.respond(ctx, ui.success("RÃ©putation donnÃ©e", f"{member.mention} gagne un point.\nRaison: {reason}"))

    @commands.slash_command(name="rep_top", description="Classement rÃ©putation.")
    async def rep_top(self, ctx: discord.ApplicationContext):
        with sqlite3.connect(DB) as conn:
            rows = conn.execute("SELECT target_id, COUNT(*) FROM reputation WHERE guild_id = ? GROUP BY target_id ORDER BY COUNT(*) DESC LIMIT 10", (ctx.guild.id,)).fetchall()
        embed = ui.info("Classement rÃ©putation")
        if not rows:
            embed.description = "Aucune rÃ©putation distribuÃ©e."
        for index, (user_id, count) in enumerate(rows, start=1):
            embed.add_field(name=f"#{index}", value=f"<@{user_id}> â€¢ `{count}` point(s)", inline=False)
        await ui.respond(ctx, embed)

    @commands.slash_command(name="note_add", description="Ajoute une note staff privÃ©e sur un membre.")
    @commands.has_permissions(manage_messages=True)
    async def note_add(self, ctx: discord.ApplicationContext, member: discord.Member, note: str):
        with sqlite3.connect(DB) as conn:
            conn.execute("INSERT INTO staff_notes (guild_id, user_id, author_id, note, created_at) VALUES (?, ?, ?, ?, ?)", (ctx.guild.id, member.id, ctx.author.id, note, ui.now().isoformat()))
        await ui.respond(ctx, ui.success("Note ajoutÃ©e", f"Note staff ajoutÃ©e Ã  {member.mention}."), ephemeral=True)

    @commands.slash_command(name="note_list", description="Liste les notes staff d'un membre.")
    @commands.has_permissions(manage_messages=True)
    async def note_list(self, ctx: discord.ApplicationContext, member: discord.Member):
        with sqlite3.connect(DB) as conn:
            rows = conn.execute("SELECT id, author_id, note, created_at FROM staff_notes WHERE guild_id = ? AND user_id = ? ORDER BY id DESC LIMIT 10", (ctx.guild.id, member.id)).fetchall()
        embed = ui.info(f"Notes staff â€¢ {member.display_name}")
        if not rows:
            embed.description = "Aucune note."
        for note_id, author_id, note, created_at in rows:
            embed.add_field(name=f"#{note_id}", value=f"Par <@{author_id}> â€¢ `{created_at[:19]}`\n{note}", inline=False)
        await ui.respond(ctx, embed, ephemeral=True)

    @commands.slash_command(name="note_remove", description="Supprime une note staff par ID.")
    @commands.has_permissions(manage_messages=True)
    async def note_remove(self, ctx: discord.ApplicationContext, note_id: int):
        with sqlite3.connect(DB) as conn:
            deleted = conn.execute("DELETE FROM staff_notes WHERE guild_id = ? AND id = ?", (ctx.guild.id, note_id)).rowcount
        await ui.respond(ctx, ui.success("Notes mises Ã  jour", f"`{deleted}` note supprimÃ©e."), ephemeral=True)

    @commands.slash_command(name="autoresponder_add", description="Ajoute une rÃ©ponse automatique.")
    @commands.has_permissions(manage_guild=True)
    async def autoresponder_add(self, ctx: discord.ApplicationContext, trigger: str, response: str):
        with sqlite3.connect(DB) as conn:
            conn.execute("REPLACE INTO autoresponses VALUES (?, ?, ?)", (ctx.guild.id, trigger.lower(), response))
        await ui.respond(ctx, ui.success("Auto-rÃ©ponse crÃ©Ã©e", f"DÃ©clencheur: `{trigger.lower()}`."))

    @commands.slash_command(name="autoresponder_remove", description="Supprime une rÃ©ponse automatique.")
    @commands.has_permissions(manage_guild=True)
    async def autoresponder_remove(self, ctx: discord.ApplicationContext, trigger: str):
        with sqlite3.connect(DB) as conn:
            deleted = conn.execute("DELETE FROM autoresponses WHERE guild_id = ? AND trigger = ?", (ctx.guild.id, trigger.lower())).rowcount
        await ui.respond(ctx, ui.success("Auto-rÃ©ponses mises Ã  jour", f"`{deleted}` entrÃ©e supprimÃ©e."))

    @commands.slash_command(name="autoresponder_list", description="Liste les rÃ©ponses automatiques.")
    @commands.has_permissions(manage_guild=True)
    async def autoresponder_list(self, ctx: discord.ApplicationContext):
        with sqlite3.connect(DB) as conn:
            rows = conn.execute("SELECT trigger, response FROM autoresponses WHERE guild_id = ? ORDER BY trigger LIMIT 20", (ctx.guild.id,)).fetchall()
        embed = ui.info("Auto-rÃ©ponses")
        if not rows:
            embed.description = "Aucune auto-rÃ©ponse."
        for trigger, response in rows:
            embed.add_field(name=trigger, value=response[:900], inline=False)
        await ui.respond(ctx, embed, ephemeral=True)

    @commands.slash_command(name="sticky_set", description="CrÃ©e un message sticky dans un salon.")
    @commands.has_permissions(manage_messages=True)
    async def sticky_set(self, ctx: discord.ApplicationContext, message: str, channel: discord.TextChannel | None = None):
        channel = channel or ctx.channel
        with sqlite3.connect(DB) as conn:
            conn.execute("REPLACE INTO sticky VALUES (?, ?, ?, ?)", (ctx.guild.id, channel.id, message, None))
        await ui.respond(ctx, ui.success("Sticky activÃ©", f"Message sticky actif dans {channel.mention}."))

    @commands.slash_command(name="sticky_clear", description="Supprime le sticky d'un salon.")
    @commands.has_permissions(manage_messages=True)
    async def sticky_clear(self, ctx: discord.ApplicationContext, channel: discord.TextChannel | None = None):
        channel = channel or ctx.channel
        with sqlite3.connect(DB) as conn:
            deleted = conn.execute("DELETE FROM sticky WHERE guild_id = ? AND channel_id = ?", (ctx.guild.id, channel.id)).rowcount
        await ui.respond(ctx, ui.success("Sticky mis Ã  jour", f"`{deleted}` sticky retirÃ©."))

    @commands.slash_command(name="starboard_setup", description="Configure le starboard.")
    @commands.has_permissions(manage_guild=True)
    async def starboard_setup(self, ctx: discord.ApplicationContext, channel: discord.TextChannel, threshold: int = 3):
        if threshold < 1 or threshold > 25:
            return await ui.respond(ctx, ui.warning("Seuil invalide", "Choisis entre 1 et 25 rÃ©actions."), ephemeral=True)
        with sqlite3.connect(DB) as conn:
            conn.execute("REPLACE INTO starboard VALUES (?, ?, ?)", (ctx.guild.id, channel.id, threshold))
        await ui.respond(ctx, ui.success("Starboard configurÃ©", f"{channel.mention} â€¢ seuil `{threshold}`."))

    @commands.slash_command(name="massrole_add", description="Ajoute un rÃ´le Ã  plusieurs membres.")
    @commands.has_permissions(manage_roles=True)
    @commands.bot_has_permissions(manage_roles=True)
    async def massrole_add(self, ctx: discord.ApplicationContext, role: discord.Role, only_humans: bool = True):
        if role >= ctx.guild.me.top_role:
            return await ui.respond(ctx, ui.error("RÃ´le trop haut", "Place mon rÃ´le au-dessus de celui-ci."), ephemeral=True)
        await ctx.defer(ephemeral=True)
        count = 0
        for member in ctx.guild.members:
            if only_humans and member.bot:
                continue
            if role not in member.roles:
                await member.add_roles(role, reason=f"Massrole par {ctx.author}")
                count += 1
                await asyncio.sleep(0.2)
        await ctx.followup.send(embed=ui.success("Massrole terminÃ©", f"{role.mention} ajoutÃ© Ã  `{count}` membre(s)."), ephemeral=True)

    @commands.slash_command(name="massrole_remove", description="Retire un rÃ´le Ã  plusieurs membres.")
    @commands.has_permissions(manage_roles=True)
    @commands.bot_has_permissions(manage_roles=True)
    async def massrole_remove(self, ctx: discord.ApplicationContext, role: discord.Role, only_humans: bool = True):
        if role >= ctx.guild.me.top_role:
            return await ui.respond(ctx, ui.error("RÃ´le trop haut", "Je ne peux pas gÃ©rer ce rÃ´le."), ephemeral=True)
        await ctx.defer(ephemeral=True)
        count = 0
        for member in ctx.guild.members:
            if only_humans and member.bot:
                continue
            if role in member.roles:
                await member.remove_roles(role, reason=f"Massrole par {ctx.author}")
                count += 1
                await asyncio.sleep(0.2)
        await ctx.followup.send(embed=ui.success("Massrole terminÃ©", f"{role.mention} retirÃ© Ã  `{count}` membre(s)."), ephemeral=True)

    @commands.slash_command(name="lockdown", description="Verrouille tous les salons texte visibles.")
    @commands.has_permissions(administrator=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def lockdown(self, ctx: discord.ApplicationContext, reason: str = "Lockdown NovaManager"):
        await ctx.defer(ephemeral=True)
        count = 0
        for channel in ctx.guild.text_channels:
            overwrite = channel.overwrites_for(ctx.guild.default_role)
            overwrite.send_messages = False
            await channel.set_permissions(ctx.guild.default_role, overwrite=overwrite, reason=f"{reason} â€¢ par {ctx.author}")
            count += 1
        await ctx.followup.send(embed=ui.warning("Lockdown activÃ©", f"`{count}` salon(s) verrouillÃ©(s)."), ephemeral=True)

    @commands.slash_command(name="unlockdown", description="DÃ©verrouille tous les salons texte.")
    @commands.has_permissions(administrator=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def unlockdown(self, ctx: discord.ApplicationContext, reason: str = "Fin lockdown NovaManager"):
        await ctx.defer(ephemeral=True)
        count = 0
        for channel in ctx.guild.text_channels:
            overwrite = channel.overwrites_for(ctx.guild.default_role)
            overwrite.send_messages = None
            await channel.set_permissions(ctx.guild.default_role, overwrite=overwrite, reason=f"{reason} â€¢ par {ctx.author}")
            count += 1
        await ctx.followup.send(embed=ui.success("Lockdown levÃ©", f"`{count}` salon(s) dÃ©verrouillÃ©(s)."), ephemeral=True)

    @commands.slash_command(name="clean_user", description="Supprime les derniers messages d'un membre dans ce salon.")
    @commands.has_permissions(manage_messages=True)
    @commands.bot_has_permissions(manage_messages=True)
    async def clean_user(self, ctx: discord.ApplicationContext, member: discord.Member, amount: int = 100):
        await ctx.defer(ephemeral=True)
        deleted = await ctx.channel.purge(limit=max(1, min(amount, 500)), check=lambda message: message.author.id == member.id)
        await ctx.followup.send(embed=ui.success("Messages supprimÃ©s", f"`{len(deleted)}` message(s) de {member.mention} supprimÃ©(s)."), ephemeral=True)

    @commands.slash_command(name="role_members", description="Liste les membres d'un rÃ´le.")
    async def role_members(self, ctx: discord.ApplicationContext, role: discord.Role):
        members = sorted(role.members, key=lambda member: member.display_name.lower())
        preview = "\n".join(member.mention for member in members[:30])
        embed = ui.info(f"Membres â€¢ {role.name}", preview or "Aucun membre.")
        embed.add_field(name="Total", value=str(len(members)), inline=True)
        await ui.respond(ctx, embed, ephemeral=True)

    @commands.slash_command(name="roles_overview", description="Vue rapide des rÃ´les du serveur.")
    async def roles_overview(self, ctx: discord.ApplicationContext):
        roles = [role for role in ctx.guild.roles if role != ctx.guild.default_role]
        roles.sort(key=lambda role: len(role.members), reverse=True)
        embed = ui.info("Vue rÃ´les", f"{len(roles)} rÃ´le(s) hors everyone.")
        for role in roles[:15]:
            embed.add_field(name=role.name, value=f"`{len(role.members)}` membre(s) â€¢ position `{role.position}`", inline=True)
        await ui.respond(ctx, embed, ephemeral=True)

    @commands.slash_command(name="emoji_info", description="Affiche les informations d'un emoji custom.")
    async def emoji_info(self, ctx: discord.ApplicationContext, emoji: discord.Emoji):
        embed = ui.info(f"Emoji â€¢ {emoji.name}")
        embed.set_thumbnail(url=emoji.url)
        ui.add_fields(embed, [
            ("ID", str(emoji.id), True),
            ("AnimÃ©", "Oui" if emoji.animated else "Non", True),
            ("CrÃ©Ã©", discord.utils.format_dt(emoji.created_at, "F"), False),
        ])
        await ui.respond(ctx, embed)

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or not message.guild:
            return
        key = (message.guild.id, message.author.id)
        add_xp = key not in self.xp_cooldown
        with sqlite3.connect(DB) as conn:
            if add_xp:
                conn.execute(
                    "INSERT INTO levels (guild_id, user_id, xp, messages) VALUES (?, ?, ?, ?) ON CONFLICT(guild_id, user_id) DO UPDATE SET xp = xp + 15, messages = messages + 1",
                    (message.guild.id, message.author.id, 15, 1),
                )
            else:
                conn.execute(
                    "INSERT INTO levels (guild_id, user_id, xp, messages) VALUES (?, ?, ?, ?) ON CONFLICT(guild_id, user_id) DO UPDATE SET messages = messages + 1",
                    (message.guild.id, message.author.id, 0, 1),
                )
            auto = conn.execute("SELECT response FROM autoresponses WHERE guild_id = ? AND trigger = ?", (message.guild.id, message.content.lower())).fetchone()
            sticky = conn.execute("SELECT message, last_message_id FROM sticky WHERE guild_id = ? AND channel_id = ?", (message.guild.id, message.channel.id)).fetchone()
        if add_xp:
            self.xp_cooldown.add(key)
            self.bot.loop.call_later(60, self.xp_cooldown.discard, key)
        if auto:
            await message.channel.send(embed=ui.info("RÃ©ponse automatique", auto[0]))
        if sticky:
            sticky_text, last_message_id = sticky
            if last_message_id:
                try:
                    old = await message.channel.fetch_message(last_message_id)
                    await old.delete()
                except discord.HTTPException:
                    pass
            sent = await message.channel.send(embed=ui.info("Information", sticky_text))
            with sqlite3.connect(DB) as conn:
                conn.execute("UPDATE sticky SET last_message_id = ? WHERE channel_id = ?", (sent.id, message.channel.id))

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload: discord.RawReactionActionEvent):
        if payload.member and payload.member.bot:
            return
        if str(payload.emoji) != "â­" or not payload.guild_id:
            return
        with sqlite3.connect(DB) as conn:
            row = conn.execute("SELECT channel_id, threshold FROM starboard WHERE guild_id = ?", (payload.guild_id,)).fetchone()
        if not row:
            return
        guild = self.bot.get_guild(payload.guild_id)
        source_channel = guild.get_channel(payload.channel_id) if guild else None
        target_channel = guild.get_channel(row[0]) if guild else None
        if not source_channel or not target_channel or source_channel.id == target_channel.id:
            return
        try:
            message = await source_channel.fetch_message(payload.message_id)
        except discord.HTTPException:
            return
        reaction = discord.utils.get(message.reactions, emoji="â­")
        if not reaction or reaction.count < row[1]:
            return
        embed = ui.info("Starboard", message.content or "Message sans texte")
        embed.add_field(name="Auteur", value=message.author.mention, inline=True)
        embed.add_field(name="Source", value=f"[Aller au message]({message.jump_url})", inline=True)
        if message.attachments:
            embed.set_image(url=message.attachments[0].url)
        await target_channel.send(embed=embed)

