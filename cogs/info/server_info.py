import discord
from discord.ext import commands

from utils import ui


class ServerInfoCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="serverinfo", description="Dashboard avancÃ© du serveur.")
    async def serverinfo(self, ctx: discord.ApplicationContext):
        guild = ctx.guild
        humans = len([m for m in guild.members if not m.bot])
        bots = len([m for m in guild.members if m.bot])
        embed = ui.info(f"Dashboard â€¢ {guild.name}")
        if guild.icon:
            embed.set_thumbnail(url=guild.icon.url)
        ui.add_fields(embed, [
            ("PropriÃ©taire", f"<@{guild.owner_id}>", True),
            ("Membres", f"{guild.member_count} ({humans} humains / {bots} bots)", True),
            ("Boosts", f"Niveau {guild.ui_tier} â€¢ {guild.ui_subscription_count}", True),
            ("Salons", str(len(guild.channels)), True),
            ("RÃ´les", str(len(guild.roles)), True),
            ("CrÃ©Ã©", discord.utils.format_dt(guild.created_at, "F"), False),
        ])
        await ui.respond(ctx, embed)

