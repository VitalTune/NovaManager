import json
import sqlite3
from pathlib import Path

import discord
from discord.ext import commands

from utils import ui


DB = Path("Data") / "automation.db"
BACKUPS = Path("Data") / "backups"
DB.parent.mkdir(exist_ok=True)
BACKUPS.mkdir(exist_ok=True)


def init_db():
    with sqlite3.connect(DB) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS guild_config (guild_id INTEGER PRIMARY KEY, log_channel_id INTEGER, suggestion_channel_id INTEGER, report_channel_id INTEGER)")
        conn.execute("CREATE TABLE IF NOT EXISTS automod_words (guild_id INTEGER, word TEXT, UNIQUE(guild_id, word))")
        conn.execute("CREATE TABLE IF NOT EXISTS faqs (guild_id INTEGER, key TEXT, answer TEXT, UNIQUE(guild_id, key))")
        conn.execute("CREATE TABLE IF NOT EXISTS afk (guild_id INTEGER, user_id INTEGER, reason TEXT, since TEXT, UNIQUE(guild_id, user_id))")


def get_config(guild_id: int):
    with sqlite3.connect(DB) as conn:
        row = conn.execute("SELECT log_channel_id, suggestion_channel_id, report_channel_id FROM guild_config WHERE guild_id = ?", (guild_id,)).fetchone()
    return row or (None, None, None)


def upsert_config(guild_id: int, *, log=None, suggestion=None, report=None):
    current = get_config(guild_id)
    values = (
        log if log is not None else current[0],
        suggestion if suggestion is not None else current[1],
        report if report is not None else current[2],
    )
    with sqlite3.connect(DB) as conn:
        conn.execute("REPLACE INTO guild_config VALUES (?, ?, ?, ?)", (guild_id, *values))


async def send_log(guild: discord.Guild, title: str, description: str, *, color: int = ui.INFO):
    log_channel_id, _, _ = get_config(guild.id)
    channel = guild.get_channel(log_channel_id) if log_channel_id else None
    if channel:
        await channel.send(embed=ui.make_embed(title, description, color=color))


class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Ouvrir un ticket", style=discord.ButtonStyle.secondary, custom_id="nova:ticket_open")
    async def open_ticket(self, button: discord.ui.Button, interaction: discord.Interaction):
        guild = interaction.guild
        existing = discord.utils.get(guild.text_channels, name=f"ticket-{interaction.user.name}".lower().replace(" ", "-"))
        if existing:
            return await interaction.response.send_message(embed=ui.info("Ticket dÃ©jÃ  ouvert", existing.mention), ephemeral=True)

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
            guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True),
        }
        channel = await guild.create_text_channel(f"ticket-{interaction.user.name}", overwrites=overwrites, reason="Ticket NovaManager")
        await channel.send(interaction.user.mention, embed=ui.info("Ticket ouvert", "Explique ton besoin clairement. Le staff arrive dÃ¨s que possible."), view=CloseTicketView())
        await interaction.response.send_message(embed=ui.success("Ticket crÃ©Ã©", channel.mention), ephemeral=True)


class CloseTicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Fermer", style=discord.ButtonStyle.danger, custom_id="nova:ticket_close")
    async def close_ticket(self, button: discord.ui.Button, interaction: discord.Interaction):
        await interaction.response.send_message(embed=ui.warning("Fermeture", "Le ticket sera supprimÃ© dans quelques secondes."), ephemeral=True)
        await interaction.channel.delete(reason=f"Ticket fermÃ© par {interaction.user}")


class RolePanelView(discord.ui.View):
    def __init__(self, role_id: int, label: str):
        super().__init__(timeout=None)
        self.role_id = role_id
        self.add_item(RolePanelButton(role_id, label))


class RolePanelButton(discord.ui.Button):
    def __init__(self, role_id: int, label: str):
        super().__init__(label=label, style=discord.ButtonStyle.secondary, custom_id=f"nova:role:{role_id}")
        self.role_id = role_id

    async def callback(self, interaction: discord.Interaction):
        role = interaction.guild.get_role(self.role_id)
        if not role:
            return await interaction.response.send_message(embed=ui.error("RÃ´le introuvable", "Le rÃ´le liÃ© Ã  ce panel n'existe plus."), ephemeral=True)
        if role in interaction.user.roles:
            await interaction.user.remove_roles(role, reason="Role panel NovaManager")
            return await interaction.response.send_message(embed=ui.info("RÃ´le retirÃ©", role.mention), ephemeral=True)
        await interaction.user.add_roles(role, reason="Role panel NovaManager")
        await interaction.response.send_message(embed=ui.success("RÃ´le ajoutÃ©", role.mention), ephemeral=True)


class AutomationCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        init_db()

    @commands.slash_command(name="setup_logs", description="DÃ©finit le salon de logs ui.")
    @commands.has_permissions(manage_guild=True)
    async def setup_logs(self, ctx: discord.ApplicationContext, channel: discord.TextChannel):
        upsert_config(ctx.guild.id, log=channel.id)
        await ui.respond(ctx, ui.success("Logs configurÃ©s", f"Les Ã©vÃ©nements staff iront dans {channel.mention}."))

    @commands.slash_command(name="setup_suggestions", description="DÃ©finit le salon des suggestions.")
    @commands.has_permissions(manage_guild=True)
    async def setup_suggestions(self, ctx: discord.ApplicationContext, channel: discord.TextChannel):
        upsert_config(ctx.guild.id, suggestion=channel.id)
        await ui.respond(ctx, ui.success("Suggestions configurÃ©es", f"Les idÃ©es iront dans {channel.mention}."))

    @commands.slash_command(name="setup_reports", description="DÃ©finit le salon des signalements.")
    @commands.has_permissions(manage_guild=True)
    async def setup_reports(self, ctx: discord.ApplicationContext, channel: discord.TextChannel):
        upsert_config(ctx.guild.id, report=channel.id)
        await ui.respond(ctx, ui.success("Reports configurÃ©s", f"Les signalements iront dans {channel.mention}."))

    @commands.slash_command(name="ticket_panel", description="Publie un panel de tickets moderne.")
    @commands.has_permissions(manage_channels=True)
    async def ticket_panel(self, ctx: discord.ApplicationContext, channel: discord.TextChannel | None = None):
        target = channel or ctx.channel
        embed = ui.make_embed("Support", "Besoin d'aide ? Ouvre un ticket, on garde Ã§a propre et organisÃ©.")
        await target.send(embed=embed, view=TicketView())
        await ui.respond(ctx, ui.success("Panel publiÃ©", f"Panel ticket dans {target.mention}."), ephemeral=True)

    @commands.slash_command(name="role_panel", description="Publie un bouton qui donne ou retire un rÃ´le.")
    @commands.has_permissions(manage_roles=True)
    async def role_panel(self, ctx: discord.ApplicationContext, role: discord.Role, label: str = "Recevoir le rÃ´le", channel: discord.TextChannel | None = None):
        if role >= ctx.guild.me.top_role:
            return await ui.respond(ctx, ui.error("RÃ´le trop haut", "Place mon rÃ´le au-dessus de celui-ci."), ephemeral=True)
        target = channel or ctx.channel
        embed = ui.make_embed("RÃ´le en libre-service", f"Utilise le bouton pour obtenir ou retirer {role.mention}.")
        await target.send(embed=embed, view=RolePanelView(role.id, label))
        await ui.respond(ctx, ui.success("Panel rÃ´le publiÃ©", target.mention), ephemeral=True)

    @commands.slash_command(name="suggest", description="Envoie une suggestion avec vote.")
    async def suggest(self, ctx: discord.ApplicationContext, idea: str):
        _, channel_id, _ = get_config(ctx.guild.id)
        channel = ctx.guild.get_channel(channel_id) if channel_id else ctx.channel
        embed = ui.info("Suggestion", idea, author=ctx.author)
        message = await channel.send(embed=embed)
        await message.add_reaction("ðŸ‘")
        await message.add_reaction("ðŸ‘Ž")
        await ui.respond(ctx, ui.success("Suggestion envoyÃ©e", f"PubliÃ©e dans {channel.mention}."), ephemeral=True)

    @commands.slash_command(name="report", description="Signale un membre au staff.")
    async def report(self, ctx: discord.ApplicationContext, member: discord.Member, reason: str):
        _, _, channel_id = get_config(ctx.guild.id)
        channel = ctx.guild.get_channel(channel_id) if channel_id else None
        if not channel:
            return await ui.respond(ctx, ui.warning("Reports non configurÃ©s", "Demande au staff d'utiliser `/setup_reports`."), ephemeral=True)
        embed = ui.warning("Signalement", reason, author=ctx.author)
        ui.add_fields(embed, [("Membre signalÃ©", member.mention, True), ("Auteur", ctx.author.mention, True)])
        await channel.send(embed=embed)
        await ui.respond(ctx, ui.success("Signalement envoyÃ©", "Le staff a reÃ§u ton report."), ephemeral=True)

    @commands.slash_command(name="announce", description="Publie une annonce soft UI.")
    @commands.has_permissions(manage_messages=True)
    async def announce(self, ctx: discord.ApplicationContext, title: str, message: str, channel: discord.TextChannel | None = None):
        target = channel or ctx.channel
        await target.send(embed=ui.make_embed(title, message, author=ctx.author))
        await ui.respond(ctx, ui.success("Annonce publiÃ©e", target.mention), ephemeral=True)

    @commands.slash_command(name="automod_addword", description="Ajoute un mot interdit Ã  l'automod.")
    @commands.has_permissions(manage_guild=True)
    async def automod_addword(self, ctx: discord.ApplicationContext, word: str):
        with sqlite3.connect(DB) as conn:
            conn.execute("INSERT OR IGNORE INTO automod_words VALUES (?, ?)", (ctx.guild.id, word.lower()))
        await ui.respond(ctx, ui.success("Mot ajoutÃ©", f"`{word.lower()}` est surveillÃ©."))

    @commands.slash_command(name="automod_removeword", description="Retire un mot interdit.")
    @commands.has_permissions(manage_guild=True)
    async def automod_removeword(self, ctx: discord.ApplicationContext, word: str):
        with sqlite3.connect(DB) as conn:
            deleted = conn.execute("DELETE FROM automod_words WHERE guild_id = ? AND word = ?", (ctx.guild.id, word.lower())).rowcount
        await ui.respond(ctx, ui.success("Automod mis Ã  jour", f"`{deleted}` entrÃ©e supprimÃ©e."))

    @commands.slash_command(name="automod_words", description="Liste les mots surveillÃ©s.")
    @commands.has_permissions(manage_guild=True)
    async def automod_words(self, ctx: discord.ApplicationContext):
        with sqlite3.connect(DB) as conn:
            words = [row[0] for row in conn.execute("SELECT word FROM automod_words WHERE guild_id = ? ORDER BY word", (ctx.guild.id,))]
        await ui.respond(ctx, ui.info("Mots surveillÃ©s", ", ".join(f"`{w}`" for w in words) or "Aucun mot configurÃ©."), ephemeral=True)

    @commands.slash_command(name="faq_set", description="Ajoute une rÃ©ponse FAQ.")
    @commands.has_permissions(manage_guild=True)
    async def faq_set(self, ctx: discord.ApplicationContext, key: str, answer: str):
        with sqlite3.connect(DB) as conn:
            conn.execute("REPLACE INTO faqs VALUES (?, ?, ?)", (ctx.guild.id, key.lower(), answer))
        await ui.respond(ctx, ui.success("FAQ enregistrÃ©e", f"EntrÃ©e `{key.lower()}` prÃªte."))

    @commands.slash_command(name="faq", description="Affiche une rÃ©ponse FAQ.")
    async def faq(self, ctx: discord.ApplicationContext, key: str):
        with sqlite3.connect(DB) as conn:
            row = conn.execute("SELECT answer FROM faqs WHERE guild_id = ? AND key = ?", (ctx.guild.id, key.lower())).fetchone()
        if not row:
            return await ui.respond(ctx, ui.warning("FAQ introuvable", f"Aucune entrÃ©e `{key.lower()}`."), ephemeral=True)
        await ui.respond(ctx, ui.info(f"FAQ â€¢ {key.lower()}", row[0]))

    @commands.slash_command(name="faq_list", description="Liste les entrÃ©es FAQ.")
    async def faq_list(self, ctx: discord.ApplicationContext):
        with sqlite3.connect(DB) as conn:
            keys = [row[0] for row in conn.execute("SELECT key FROM faqs WHERE guild_id = ? ORDER BY key", (ctx.guild.id,))]
        await ui.respond(ctx, ui.info("FAQ disponibles", ", ".join(f"`{key}`" for key in keys) or "Aucune FAQ."))

    @commands.slash_command(name="afk", description="Active ton statut AFK.")
    async def afk(self, ctx: discord.ApplicationContext, reason: str = "AFK"):
        with sqlite3.connect(DB) as conn:
            conn.execute("REPLACE INTO afk VALUES (?, ?, ?, ?)", (ctx.guild.id, ctx.author.id, reason, ui.now().isoformat()))
        await ui.respond(ctx, ui.info("AFK activÃ©", f"Raison: {reason}"), ephemeral=True)

    @commands.slash_command(name="security_scan", description="Analyse rapide des risques serveur.")
    @commands.has_permissions(manage_guild=True)
    async def security_scan(self, ctx: discord.ApplicationContext):
        admin_roles = [role for role in ctx.guild.roles if role.permissions.administrator and not role.managed]
        public_mentions = ctx.guild.default_role.permissions.mention_everyone
        embed = ui.info("Security scan", "Lecture rapide des surfaces sensibles.")
        ui.add_fields(embed, [
            ("RÃ´les admin", str(len(admin_roles)), True),
            ("Everyone peut mentionner everyone", "Oui" if public_mentions else "Non", True),
            ("Niveau vÃ©rification", str(ctx.guild.verification_level), True),
            ("Conseil", "RÃ©duis les rÃ´les admin, active la vÃ©rification adaptÃ©e, garde les logs configurÃ©s.", False),
        ])
        await ui.respond(ctx, embed, ephemeral=True)

    @commands.slash_command(name="server_backup", description="Sauvegarde la structure du serveur en JSON.")
    @commands.has_permissions(administrator=True)
    async def server_backup(self, ctx: discord.ApplicationContext):
        data = {
            "guild": {"id": ctx.guild.id, "name": ctx.guild.name},
            "roles": [{"id": r.id, "name": r.name, "color": r.color.value, "permissions": r.permissions.value} for r in ctx.guild.roles],
            "channels": [{"id": c.id, "name": c.name, "type": c.__class__.__name__, "position": c.position} for c in ctx.guild.channels],
        }
        path = BACKUPS / f"{ctx.guild.id}-{int(ui.now().timestamp())}.json"
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        await ctx.respond(embed=ui.success("Backup crÃ©Ã©", f"Structure sauvegardÃ©e: `{path.name}`"), file=discord.File(path), ephemeral=True)

    @commands.slash_command(name="purge_bots", description="Supprime les derniers messages de bots.")
    @commands.has_permissions(manage_messages=True)
    @commands.bot_has_permissions(manage_messages=True)
    async def purge_bots(self, ctx: discord.ApplicationContext, amount: int = 100):
        await ctx.defer(ephemeral=True)
        deleted = await ctx.channel.purge(limit=max(1, min(amount, 500)), check=lambda message: message.author.bot)
        await ctx.followup.send(embed=ui.success("Bots nettoyÃ©s", f"`{len(deleted)}` message(s) supprimÃ©(s)."), ephemeral=True)

    @commands.Cog.listener()
    async def on_message_delete(self, message: discord.Message):
        if message.guild and not message.author.bot:
            await send_log(message.guild, "Message supprimÃ©", f"Salon: {message.channel.mention}\nAuteur: {message.author.mention}\nContenu: {message.content[:900]}", color=ui.WARNING)

    @commands.Cog.listener()
    async def on_message_edit(self, before: discord.Message, after: discord.Message):
        if before.guild and not before.author.bot and before.content != after.content:
            await send_log(before.guild, "Message modifiÃ©", f"Salon: {before.channel.mention}\nAuteur: {before.author.mention}\nAvant: {before.content[:400]}\nAprÃ¨s: {after.content[:400]}")

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        await send_log(member.guild, "Membre arrivÃ©", f"{member.mention} â€¢ `{member.id}`", color=ui.SUCCESS)

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        await send_log(member.guild, "Membre parti", f"{member} â€¢ `{member.id}`", color=ui.WARNING)

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or not message.guild:
            return
        with sqlite3.connect(DB) as conn:
            words = [row[0] for row in conn.execute("SELECT word FROM automod_words WHERE guild_id = ?", (message.guild.id,))]
            afk_mentions = []
            for member in message.mentions:
                row = conn.execute("SELECT reason, since FROM afk WHERE guild_id = ? AND user_id = ?", (message.guild.id, member.id)).fetchone()
                if row:
                    afk_mentions.append((member, row[0], row[1]))
            was_afk = conn.execute("DELETE FROM afk WHERE guild_id = ? AND user_id = ?", (message.guild.id, message.author.id)).rowcount
        lowered = message.content.lower()
        if any(word in lowered for word in words):
            await message.delete()
            await message.channel.send(message.author.mention, embed=ui.warning("Automod", "Message supprimÃ©: mot surveillÃ©."), delete_after=8)
            await send_log(message.guild, "Automod", f"{message.author.mention} dans {message.channel.mention}: mot surveillÃ©.", color=ui.DANGER)
            return
        if was_afk:
            await message.channel.send(message.author.mention, embed=ui.success("AFK retirÃ©", "Bon retour."), delete_after=8)
        for member, reason, since in afk_mentions[:3]:
            await message.channel.send(embed=ui.info(f"{member.display_name} est AFK", f"Raison: {reason}\nDepuis: `{since[:19]}`"), delete_after=10)

