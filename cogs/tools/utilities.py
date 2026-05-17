import asyncio
import random

import discord
from discord.ext import commands

from utils import ui


class FuturisticCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="dashboard", description="Tableau de bord instantanÃ© du serveur.")
    async def dashboard(self, ctx: discord.ApplicationContext):
        guild = ctx.guild
        embed = ui.make_embed("NovaManager â€¢ Dashboard", "Vue rapide, claire et ui.")
        if guild.icon:
            embed.set_thumbnail(url=guild.icon.url)
        ui.add_fields(embed, [
            ("Membres", str(guild.member_count), True),
            ("Salons", str(len(guild.channels)), True),
            ("RÃ´les", str(len(guild.roles)), True),
            ("Boost", f"Niveau {guild.ui_tier}", True),
            ("Latence", f"{self.bot.latency * 1000:.0f} ms", True),
            ("SÃ©curitÃ©", "Permissions, logs console, confirmations sensibles", False),
        ])
        await ui.respond(ctx, embed)

    @commands.slash_command(name="poll", description="CrÃ©e un sondage avec rÃ©actions.")
    async def poll(self, ctx: discord.ApplicationContext, question: str, option_1: str, option_2: str, option_3: str | None = None, option_4: str | None = None):
        options = [option for option in [option_1, option_2, option_3, option_4] if option]
        icons = ["1ï¸âƒ£", "2ï¸âƒ£", "3ï¸âƒ£", "4ï¸âƒ£"]
        embed = ui.info("Sondage", question)
        for icon, option in zip(icons, options):
            embed.add_field(name=icon, value=option, inline=False)
        message = await ctx.channel.send(embed=embed)
        for icon in icons[:len(options)]:
            await message.add_reaction(icon)
        await ui.respond(ctx, ui.success("Sondage publiÃ©", f"Vote ouvert dans {ctx.channel.mention}."), ephemeral=True)

    @commands.slash_command(name="giveaway", description="Lance un giveaway express.")
    @commands.has_permissions(manage_messages=True)
    async def giveaway(self, ctx: discord.ApplicationContext, prize: str, minutes: int = 10):
        if minutes < 1 or minutes > 10080:
            return await ui.respond(ctx, ui.warning("DurÃ©e invalide", "Choisis entre 1 minute et 7 jours."), ephemeral=True)
        embed = ui.make_embed("Giveaway", f"Prix: **{prize}**\nRÃ©agis avec ðŸŽ‰ pour participer.\nFin dans `{minutes} min`.")
        message = await ctx.channel.send(embed=embed)
        await message.add_reaction("ðŸŽ‰")
        await ui.respond(ctx, ui.success("Giveaway lancÃ©", f"Message: {message.jump_url}"), ephemeral=True)

        async def finish():
            await asyncio.sleep(minutes * 60)
            refreshed = await ctx.channel.fetch_message(message.id)
            reaction = discord.utils.get(refreshed.reactions, emoji="ðŸŽ‰")
            users = [user async for user in reaction.users() if not user.bot] if reaction else []
            if not users:
                return await ctx.channel.send(embed=ui.warning("Giveaway terminÃ©", f"Aucun participant pour **{prize}**."))
            winner = random.choice(users)
            await ctx.channel.send(winner.mention, embed=ui.success("Giveaway terminÃ©", f"**{winner}** remporte **{prize}**."))

        self.bot.loop.create_task(finish())

    @commands.slash_command(name="remindme", description="CrÃ©e un rappel personnel.")
    async def remindme(self, ctx: discord.ApplicationContext, minutes: int, text: str):
        if minutes < 1 or minutes > 10080:
            return await ui.respond(ctx, ui.warning("DurÃ©e invalide", "Choisis entre 1 minute et 7 jours."), ephemeral=True)
        await ui.respond(ctx, ui.success("Rappel crÃ©Ã©", f"Je te ping dans `{minutes} min`."), ephemeral=True)

        async def remind():
            await asyncio.sleep(minutes * 60)
            await ctx.channel.send(ctx.author.mention, embed=ui.info("Rappel", text))

        self.bot.loop.create_task(remind())

    @commands.slash_command(name="say", description="Fait parler NovaManager dans un salon.")
    @commands.has_permissions(manage_messages=True)
    async def say(self, ctx: discord.ApplicationContext, text: str, channel: discord.TextChannel | None = None):
        target = channel or ctx.channel
        await target.send(text)
        await ui.respond(ctx, ui.success("Message envoyÃ©", f"PubliÃ© dans {target.mention}."), ephemeral=True)

    @commands.slash_command(name="dm", description="Envoie un DM a un membre.")
    @commands.has_permissions(manage_messages=True)
    async def dm(self, ctx: discord.ApplicationContext, member: discord.Member, text: str):
        await member.send(embed=ui.info(f"Message de {ctx.guild.name}", text, author=ctx.author))
        await ui.respond(ctx, ui.success("DM envoyÃ©", f"Message transmis Ã  {member.mention}."), ephemeral=True)

    @commands.slash_command(name="avatar", description="Affiche l'avatar d'un membre.")
    async def avatar(self, ctx: discord.ApplicationContext, user: discord.User | None = None):
        user = user or ctx.author
        embed = ui.info(f"Avatar â€¢ {user}")
        embed.set_image(url=ui.avatar_url(user))
        await ui.respond(ctx, embed)

    @commands.slash_command(name="servericon", description="Affiche l'icÃ´ne du serveur.")
    async def servericon(self, ctx: discord.ApplicationContext):
        if not ctx.guild.icon:
            return await ui.respond(ctx, ui.info("Aucune icÃ´ne", "Ce serveur n'a pas d'icÃ´ne."), ephemeral=True)
        embed = ui.info(f"IcÃ´ne â€¢ {ctx.guild.name}")
        embed.set_image(url=ctx.guild.icon.url)
        await ui.respond(ctx, embed)

    @commands.slash_command(name="channelinfo", description="Affiche les informations d'un salon.")
    async def channelinfo(self, ctx: discord.ApplicationContext, channel: discord.abc.GuildChannel | None = None):
        channel = channel or ctx.channel
        embed = ui.info(f"Salon â€¢ {channel.name}")
        ui.add_fields(embed, [
            ("ID", str(channel.id), True),
            ("Type", channel.__class__.__name__, True),
            ("Position", str(channel.position), True),
            ("CrÃ©Ã©", discord.utils.format_dt(channel.created_at, "F"), False),
        ])
        await ui.respond(ctx, embed)

    @commands.slash_command(name="nick", description="Change le pseudo d'un membre.")
    @commands.has_permissions(manage_nicknames=True)
    @commands.bot_has_permissions(manage_nicknames=True)
    async def nick(self, ctx: discord.ApplicationContext, member: discord.Member, nickname: str | None = None):
        await member.edit(nick=nickname, reason=f"Nick par {ctx.author}")
        label = nickname or "pseudo rÃ©initialisÃ©"
        await ui.respond(ctx, ui.success("Pseudo mis Ã  jour", f"{member.mention}: `{label}`."))


