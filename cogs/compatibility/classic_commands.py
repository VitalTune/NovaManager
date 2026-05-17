import asyncio
import random
import re
import sqlite3
from collections import deque
from pathlib import Path

import discord
from discord.ext import commands

from utils import ui


DB = Path("Data") / "compatibility.db"
DB.parent.mkdir(exist_ok=True)


def init_db():
    with sqlite3.connect(DB) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS muted_roles (guild_id INTEGER PRIMARY KEY, role_id INTEGER)")
        conn.execute("CREATE TABLE IF NOT EXISTS giveaways (message_id INTEGER PRIMARY KEY, guild_id INTEGER, channel_id INTEGER, prize TEXT, host_id INTEGER, ended INTEGER DEFAULT 0)")


def parse_color(value: str) -> discord.Color:
    value = value.strip().lower()
    named = {
        "rouge": discord.Color.red(),
        "bleu": discord.Color.blue(),
        "vert": discord.Color.green(),
        "jaune": discord.Color.gold(),
        "violet": discord.Color.purple(),
        "rose": discord.Color.magenta(),
        "gris": discord.Color.light_grey(),
        "noir": discord.Color.dark_grey(),
        "blanc": discord.Color.light_grey(),
    }
    if value in named:
        return named[value]
    if re.fullmatch(r"#?[0-9a-f]{6}", value):
        return discord.Color(int(value.replace("#", ""), 16))
    return discord.Color(ui.PRIMARY)


def parse_duration(value: str) -> int:
    match = re.fullmatch(r"(\d+)(s|m|h|d)?", value.strip().lower())
    if not match:
        raise ValueError("DurÃ©e invalide")
    amount = int(match.group(1))
    unit = match.group(2) or "m"
    return amount * {"s": 1, "m": 60, "h": 3600, "d": 86400}[unit]


async def ensure_muted_role(guild: discord.Guild) -> discord.Role:
    with sqlite3.connect(DB) as conn:
        row = conn.execute("SELECT role_id FROM muted_roles WHERE guild_id = ?", (guild.id,)).fetchone()
    role = guild.get_role(row[0]) if row else None
    if role:
        return role
    role = await guild.create_role(name="Muted", color=discord.Color.dark_grey(), reason="NovaManager muted role")
    for channel in guild.channels:
        try:
            await channel.set_permissions(role, send_messages=False, speak=False, add_reactions=False, reason="NovaManager muted role")
        except discord.HTTPException:
            pass
    with sqlite3.connect(DB) as conn:
        conn.execute("REPLACE INTO muted_roles VALUES (?, ?)", (guild.id, role.id))
    return role


class ClassicCommandsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.music_queues: dict[int, deque[dict[str, str]]] = {}
        self.now_playing: dict[int, dict[str, str]] = {}
        init_db()

    async def cog_before_invoke(self, ctx: commands.Context):
        if not ctx.guild:
            raise commands.NoPrivateMessage()

    async def muted_add(self, member: discord.Member, reason: str):
        role = await ensure_muted_role(member.guild)
        await member.add_roles(role, reason=reason)
        return role

    async def muted_remove(self, member: discord.Member, reason: str):
        role = await ensure_muted_role(member.guild)
        if role in member.roles:
            await member.remove_roles(role, reason=reason)
        return role

    @commands.slash_command(name="tempmute", description="Mute textuel temporaire avec rÃ´le Muted.")
    @commands.has_permissions(moderate_members=True)
    @commands.bot_has_permissions(manage_roles=True, manage_channels=True)
    async def tempmute(self, ctx: discord.ApplicationContext, member: discord.Member, duration: str, reason: str = "Aucune raison fournie"):
        seconds = parse_duration(duration)
        role = await self.muted_add(member, f"{reason} â€¢ par {ctx.author}")
        await ui.respond(ctx, ui.warning("Mute temporaire", f"{member.mention} reÃ§oit {role.mention} pendant `{ui.human_delta(seconds)}`.\nRaison: {reason}"))

        async def release():
            await asyncio.sleep(seconds)
            try:
                await self.muted_remove(member, "Fin tempmute NovaManager")
            except discord.HTTPException:
                pass

        self.bot.loop.create_task(release())

    @commands.slash_command(name="createrole", description="CrÃ©e un rÃ´le avec nom et couleur.")
    @commands.has_permissions(manage_roles=True)
    @commands.bot_has_permissions(manage_roles=True)
    async def createrole(self, ctx: discord.ApplicationContext, name: str, color: str = "gris"):
        role = await ctx.guild.create_role(name=name, color=parse_color(color), reason=f"CrÃ©Ã© par {ctx.author}")
        await ui.respond(ctx, ui.success("RÃ´le crÃ©Ã©", f"{role.mention} est prÃªt."))

    @commands.slash_command(name="deleterole", description="Supprime un rÃ´le.")
    @commands.has_permissions(manage_roles=True)
    @commands.bot_has_permissions(manage_roles=True)
    async def deleterole(self, ctx: discord.ApplicationContext, role: discord.Role):
        if role >= ctx.guild.me.top_role:
            return await ui.respond(ctx, ui.error("RÃ´le trop haut", "Je ne peux pas supprimer ce rÃ´le."), ephemeral=True)
        name = role.name
        await role.delete(reason=f"SupprimÃ© par {ctx.author}")
        await ui.respond(ctx, ui.success("RÃ´le supprimÃ©", f"`{name}` a Ã©tÃ© supprimÃ©."))

    @commands.slash_command(name="assignrole", description="Attribue un rÃ´le Ã  un membre.")
    @commands.has_permissions(manage_roles=True)
    @commands.bot_has_permissions(manage_roles=True)
    async def assignrole(self, ctx: discord.ApplicationContext, member: discord.Member, role: discord.Role):
        if role >= ctx.guild.me.top_role:
            return await ui.respond(ctx, ui.error("RÃ´le trop haut", "Place mon rÃ´le au-dessus de celui-ci."), ephemeral=True)
        await member.add_roles(role, reason=f"Assignrole par {ctx.author}")
        await ui.respond(ctx, ui.success("RÃ´le attribuÃ©", f"{member.mention} reÃ§oit {role.mention}."))

    @commands.slash_command(name="removerole", description="Retire un rÃ´le Ã  un membre.")
    @commands.has_permissions(manage_roles=True)
    @commands.bot_has_permissions(manage_roles=True)
    async def removerole(self, ctx: discord.ApplicationContext, member: discord.Member, role: discord.Role):
        await member.remove_roles(role, reason=f"Removerole par {ctx.author}")
        await ui.respond(ctx, ui.success("RÃ´le retirÃ©", f"{role.mention} retirÃ© de {member.mention}."))

    @commands.slash_command(name="rolemembers", description="Affiche les membres d'un rÃ´le.")
    async def rolemembers(self, ctx: discord.ApplicationContext, role: discord.Role):
        members = sorted(role.members, key=lambda m: m.display_name.lower())
        embed = ui.info(f"Membres â€¢ {role.name}", "\n".join(m.mention for m in members[:40]) or "Aucun membre.")
        embed.add_field(name="Total", value=str(len(members)), inline=True)
        await ui.respond(ctx, embed, ephemeral=True)

    @commands.slash_command(name="createchannel", description="CrÃ©e un salon textuel.")
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def createchannel(self, ctx: discord.ApplicationContext, name: str, category: discord.CategoryChannel | None = None):
        channel = await ctx.guild.create_text_channel(name=name, category=category, reason=f"CrÃ©Ã© par {ctx.author}")
        await ui.respond(ctx, ui.success("Salon crÃ©Ã©", channel.mention))

    @commands.slash_command(name="deletechannel", description="Supprime un salon textuel.")
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def deletechannel(self, ctx: discord.ApplicationContext, channel: discord.TextChannel):
        name = channel.name
        await channel.delete(reason=f"SupprimÃ© par {ctx.author}")
        await ui.respond(ctx, ui.success("Salon supprimÃ©", f"`{name}` supprimÃ©."), ephemeral=True)

    @commands.slash_command(name="createvoicechannel", description="CrÃ©e un salon vocal.")
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def createvoicechannel(self, ctx: discord.ApplicationContext, name: str, category: discord.CategoryChannel | None = None):
        channel = await ctx.guild.create_voice_channel(name=name, category=category, reason=f"CrÃ©Ã© par {ctx.author}")
        await ui.respond(ctx, ui.success("Salon vocal crÃ©Ã©", channel.mention))

    @commands.slash_command(name="deletevoicechannel", description="Supprime un salon vocal.")
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def deletevoicechannel(self, ctx: discord.ApplicationContext, channel: discord.VoiceChannel):
        name = channel.name
        await channel.delete(reason=f"SupprimÃ© par {ctx.author}")
        await ui.respond(ctx, ui.success("Salon vocal supprimÃ©", f"`{name}` supprimÃ©."), ephemeral=True)

    @commands.slash_command(name="addchanneltocategory", description="DÃ©place un salon dans une catÃ©gorie.")
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def addchanneltocategory(self, ctx: discord.ApplicationContext, channel: discord.abc.GuildChannel, category: discord.CategoryChannel):
        await channel.edit(category=category, reason=f"DÃ©placÃ© par {ctx.author}")
        await ui.respond(ctx, ui.success("Salon dÃ©placÃ©", f"`{channel.name}` est maintenant dans `{category.name}`."))

    @commands.slash_command(name="removechannelfromcategory", description="Retire un salon de sa catÃ©gorie.")
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def removechannelfromcategory(self, ctx: discord.ApplicationContext, channel: discord.abc.GuildChannel):
        await channel.edit(category=None, reason=f"RetirÃ© de catÃ©gorie par {ctx.author}")
        await ui.respond(ctx, ui.success("CatÃ©gorie retirÃ©e", f"`{channel.name}` n'est plus dans une catÃ©gorie."))

    @commands.slash_command(name="categoryinfo", description="Affiche les informations d'une catÃ©gorie.")
    async def categoryinfo(self, ctx: discord.ApplicationContext, category: discord.CategoryChannel):
        embed = ui.info(f"CatÃ©gorie â€¢ {category.name}")
        ui.add_fields(embed, [
            ("ID", str(category.id), True),
            ("Position", str(category.position), True),
            ("Salons", str(len(category.channels)), True),
            ("CrÃ©Ã©e", discord.utils.format_dt(category.created_at, "F"), False),
        ])
        await ui.respond(ctx, embed)

    @commands.slash_command(name="createcategory", description="Crée une catégorie.")
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def createcategory(self, ctx: discord.ApplicationContext, name: str):
        category = await ctx.guild.create_category(name=name, reason=f"Créée par {ctx.author}")
        await ui.respond(ctx, ui.success("Catégorie créée", f"`{category.name}` est prête."))

    @commands.slash_command(name="deletecategory", description="Supprime une catégorie vide.")
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def deletecategory(self, ctx: discord.ApplicationContext, category: discord.CategoryChannel):
        if category.channels:
            return await ui.respond(ctx, ui.warning("Catégorie non vide", "Déplace ou supprime ses salons avant."), ephemeral=True)
        name = category.name
        await category.delete(reason=f"Supprimée par {ctx.author}")
        await ui.respond(ctx, ui.success("Catégorie supprimée", f"`{name}` a été supprimée."))

    @commands.slash_command(name="ticket", description="Ouvre un ticket support direct.")
    async def ticket(self, ctx: discord.ApplicationContext, subject: str = "support"):
        overwrites = {
            ctx.guild.default_role: discord.PermissionOverwrite(view_channel=False),
            ctx.author: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
            ctx.guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True),
        }
        safe_subject = re.sub(r"[^a-z0-9-]", "-", subject.lower())[:24].strip("-") or "support"
        channel = await ctx.guild.create_text_channel(f"ticket-{safe_subject}", overwrites=overwrites, reason=f"Ticket par {ctx.author}")
        await channel.send(ctx.author.mention, embed=ui.info("Ticket ouvert", subject))
        await ui.respond(ctx, ui.success("Ticket crÃ©Ã©", channel.mention), ephemeral=True)

    @commands.slash_command(name="closeticket", description="Ferme le ticket actuel ou ciblÃ©.")
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def closeticket(self, ctx: discord.ApplicationContext, channel: discord.TextChannel | None = None):
        channel = channel or ctx.channel
        if not channel.name.startswith("ticket-"):
            return await ui.respond(ctx, ui.warning("Pas un ticket", "Cette commande vise un salon ticket."), ephemeral=True)
        await ui.respond(ctx, ui.warning("Ticket fermÃ©", f"`{channel.name}` va Ãªtre supprimÃ©."), ephemeral=True)
        await channel.delete(reason=f"Ticket fermÃ© par {ctx.author}")

    @commands.slash_command(name="add", description="Ajoute un utilisateur au ticket actuel.")
    @commands.has_permissions(manage_channels=True)
    async def ticket_add(self, ctx: discord.ApplicationContext, member: discord.Member, channel: discord.TextChannel | None = None):
        channel = channel or ctx.channel
        await channel.set_permissions(member, view_channel=True, send_messages=True, read_message_history=True)
        await ui.respond(ctx, ui.success("Utilisateur ajoutÃ©", f"{member.mention} a accÃ¨s Ã  {channel.mention}."))

    @commands.slash_command(name="remove", description="Retire un utilisateur du ticket actuel.")
    @commands.has_permissions(manage_channels=True)
    async def ticket_remove(self, ctx: discord.ApplicationContext, member: discord.Member, channel: discord.TextChannel | None = None):
        channel = channel or ctx.channel
        await channel.set_permissions(member, overwrite=None)
        await ui.respond(ctx, ui.success("Utilisateur retirÃ©", f"{member.mention} n'a plus d'accÃ¨s spÃ©cifique."))

    @commands.slash_command(name="startgiveaway", description="Lance un giveaway classique.")
    @commands.has_permissions(manage_messages=True)
    async def startgiveaway(self, ctx: discord.ApplicationContext, duration: str, prize: str):
        seconds = parse_duration(duration)
        embed = ui.make_embed("Giveaway", f"Prix: **{prize}**\nRÃ©agis avec ðŸŽ‰ pour participer.\nFin: {discord.utils.format_dt(ui.now() + discord.utils.utcnow().utcoffset() if False else ui.now(), 'R')}")
        embed.description = f"Prix: **{prize}**\nRÃ©agis avec ðŸŽ‰ pour participer.\nDurÃ©e: `{ui.human_delta(seconds)}`."
        message = await ctx.channel.send(embed=embed)
        await message.add_reaction("ðŸŽ‰")
        with sqlite3.connect(DB) as conn:
            conn.execute("REPLACE INTO giveaways VALUES (?, ?, ?, ?, ?, 0)", (message.id, ctx.guild.id, ctx.channel.id, prize, ctx.author.id))
        await ui.respond(ctx, ui.success("Giveaway lancÃ©", f"ID: `{message.id}`"), ephemeral=True)

        async def finish_later():
            await asyncio.sleep(seconds)
            await self.finish_giveaway(ctx.guild, ctx.channel.id, message.id)

        self.bot.loop.create_task(finish_later())

    async def finish_giveaway(self, guild: discord.Guild, channel_id: int, message_id: int):
        channel = guild.get_channel(channel_id)
        if not channel:
            return None
        with sqlite3.connect(DB) as conn:
            row = conn.execute("SELECT prize, ended FROM giveaways WHERE message_id = ?", (message_id,)).fetchone()
            if not row or row[1]:
                return None
            conn.execute("UPDATE giveaways SET ended = 1 WHERE message_id = ?", (message_id,))
        try:
            message = await channel.fetch_message(message_id)
        except discord.HTTPException:
            return None
        reaction = discord.utils.get(message.reactions, emoji="ðŸŽ‰")
        users = [user async for user in reaction.users() if not user.bot] if reaction else []
        if not users:
            await channel.send(embed=ui.warning("Giveaway terminÃ©", f"Aucun participant pour **{row[0]}**."))
            return None
        winner = random.choice(users)
        await channel.send(winner.mention, embed=ui.success("Giveaway terminÃ©", f"**{winner}** remporte **{row[0]}**."))
        return winner

    @commands.slash_command(name="endgiveaway", description="Termine un giveaway avec son ID message.")
    @commands.has_permissions(manage_messages=True)
    async def endgiveaway(self, ctx: discord.ApplicationContext, message_id: str):
        winner = await self.finish_giveaway(ctx.guild, ctx.channel.id, int(message_id))
        await ui.respond(ctx, ui.success("Giveaway terminÃ©", f"Gagnant: {winner.mention if winner else 'aucun'}."), ephemeral=True)

    @commands.slash_command(name="reroll", description="Relance le tirage d'un giveaway.")
    @commands.has_permissions(manage_messages=True)
    async def reroll(self, ctx: discord.ApplicationContext, message_id: str):
        message = await ctx.channel.fetch_message(int(message_id))
        reaction = discord.utils.get(message.reactions, emoji="ðŸŽ‰")
        users = [user async for user in reaction.users() if not user.bot] if reaction else []
        if not users:
            return await ui.respond(ctx, ui.warning("Aucun participant", "Impossible de reroll."), ephemeral=True)
        winner = random.choice(users)
        await ui.respond(ctx, ui.success("Nouveau gagnant", f"{winner.mention} remporte le reroll."))

    @commands.slash_command(name="info", description="Alias de botinfo.")
    async def info_alias(self, ctx: discord.ApplicationContext):
        embed = ui.info("NovaManager", "Bot Pycord 2.7.2 | interface sobre | modules modernes.")
        ui.add_fields(embed, [
            ("Cogs", str(len(self.bot.cogs)), True),
            ("Commandes slash", str(len(self.bot.pending_application_commands) + len(self.bot.application_commands)), True),
            ("Latence", f"{self.bot.latency * 1000:.0f} ms", True),
        ])
        await ui.respond(ctx, embed)

    async def extract_audio(self, query: str):
        import imageio_ffmpeg
        import yt_dlp

        ydl_opts = {"format": "bestaudio/best", "quiet": True, "default_search": "ytsearch1", "noplaylist": True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = await asyncio.to_thread(ydl.extract_info, query, download=False)
        if "entries" in info:
            info = info["entries"][0]
        return {"title": info.get("title", "Audio"), "url": info["url"], "webpage_url": info.get("webpage_url", query), "ffmpeg": imageio_ffmpeg.get_ffmpeg_exe()}

    async def play_next(self, guild: discord.Guild):
        queue = self.music_queues.setdefault(guild.id, deque())
        voice = guild.voice_client
        if not voice or voice.is_playing() or not queue:
            return
        track = queue.popleft()
        self.now_playing[guild.id] = track
        source = discord.FFmpegPCMAudio(track["url"], executable=track["ffmpeg"], before_options="-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5")
        voice.play(source, after=lambda _: self.bot.loop.create_task(self.play_next(guild)))

    @commands.slash_command(name="play", description="Joue une piste audio YouTube ou URL.")
    async def play(self, ctx: discord.ApplicationContext, query: str):
        if not ctx.author.voice or not ctx.author.voice.channel:
            return await ui.respond(ctx, ui.warning("Vocal requis", "Rejoins un salon vocal avant."), ephemeral=True)
        await ctx.defer()
        if not ctx.guild.voice_client:
            await ctx.author.voice.channel.connect()
        track = await self.extract_audio(query)
        self.music_queues.setdefault(ctx.guild.id, deque()).append(track)
        await ctx.followup.send(embed=ui.success("AjoutÃ© Ã  la queue", f"[{track['title']}]({track['webpage_url']})"))
        await self.play_next(ctx.guild)

    @commands.slash_command(name="skip", description="Passe Ã  la piste suivante.")
    async def skip(self, ctx: discord.ApplicationContext):
        if ctx.guild.voice_client and ctx.guild.voice_client.is_playing():
            ctx.guild.voice_client.stop()
            return await ui.respond(ctx, ui.success("Skip", "Piste passÃ©e."))
        await ui.respond(ctx, ui.warning("Rien Ã  skip", "Aucune piste en lecture."), ephemeral=True)

    @commands.slash_command(name="pause", description="Met la musique en pause.")
    async def pause(self, ctx: discord.ApplicationContext):
        if ctx.guild.voice_client and ctx.guild.voice_client.is_playing():
            ctx.guild.voice_client.pause()
            return await ui.respond(ctx, ui.success("Pause", "Lecture mise en pause."))
        await ui.respond(ctx, ui.warning("Rien en lecture", "Aucune piste active."), ephemeral=True)

    @commands.slash_command(name="resume", description="Reprend la musique.")
    async def resume(self, ctx: discord.ApplicationContext):
        if ctx.guild.voice_client and ctx.guild.voice_client.is_paused():
            ctx.guild.voice_client.resume()
            return await ui.respond(ctx, ui.success("Reprise", "Lecture relancÃ©e."))
        await ui.respond(ctx, ui.warning("Rien en pause", "Aucune piste en pause."), ephemeral=True)

    @commands.slash_command(name="queue", description="Affiche la queue musicale.")
    async def queue(self, ctx: discord.ApplicationContext):
        queue = self.music_queues.get(ctx.guild.id, deque())
        embed = ui.info("Queue musicale", "\n".join(f"`{i}` â€¢ {track['title']}" for i, track in enumerate(list(queue)[:10], 1)) or "Queue vide.")
        current = self.now_playing.get(ctx.guild.id)
        if current:
            embed.add_field(name="En cours", value=current["title"], inline=False)
        await ui.respond(ctx, embed)

    @commands.slash_command(name="stop", description="ArrÃªte la musique et vide la queue.")
    async def stop(self, ctx: discord.ApplicationContext):
        self.music_queues.setdefault(ctx.guild.id, deque()).clear()
        if ctx.guild.voice_client:
            await ctx.guild.voice_client.disconnect(force=True)
        await ui.respond(ctx, ui.success("Musique arrÃªtÃ©e", "Queue vidÃ©e et vocal quittÃ©."))

    @commands.command(name="mute")
    @commands.has_permissions(moderate_members=True)
    async def prefix_mute(self, ctx: commands.Context, member: discord.Member, *, reason: str = "Aucune raison fournie"):
        role = await self.muted_add(member, f"{reason} â€¢ par {ctx.author}")
        await ctx.send(embed=ui.warning("Mute textuel", f"{member.mention} reÃ§oit {role.mention}.\nRaison: {reason}"))

    @commands.command(name="tempmute")
    @commands.has_permissions(moderate_members=True)
    async def prefix_tempmute(self, ctx: commands.Context, member: discord.Member, duration: str, *, reason: str = "Aucune raison fournie"):
        seconds = parse_duration(duration)
        role = await self.muted_add(member, f"{reason} â€¢ par {ctx.author}")
        await ctx.send(embed=ui.warning("Mute temporaire", f"{member.mention} reÃ§oit {role.mention} pendant `{ui.human_delta(seconds)}`."))
        self.bot.loop.create_task(self._prefix_release(member, seconds))

    async def _prefix_release(self, member: discord.Member, seconds: int):
        await asyncio.sleep(seconds)
        await self.muted_remove(member, "Fin tempmute NovaManager")

    @commands.command(name="unmute")
    @commands.has_permissions(moderate_members=True)
    async def prefix_unmute(self, ctx: commands.Context, member: discord.Member):
        await self.muted_remove(member, f"Unmute par {ctx.author}")
        await ctx.send(embed=ui.success("Unmute", f"{member.mention} peut reparler."))

    @commands.command(name="play")
    async def prefix_play(self, ctx: commands.Context, *, query: str):
        await ctx.send(embed=ui.info("Musique", "Utilise `/play` pour une expÃ©rience slash complÃ¨te et fiable."))


