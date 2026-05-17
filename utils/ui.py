import datetime as dt
from typing import Iterable, Optional

import discord


BRAND = "NovaManager"
PRIMARY = 0x8A94A6
SUCCESS = 0x7BAE8F
WARNING = 0xD9B56D
DANGER = 0xC97474
INFO = 0x7F9BB8


def now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def avatar_url(user) -> str:
    avatar = getattr(user, "display_avatar", None) or getattr(user, "avatar", None)
    return avatar.url if avatar else ""


def make_embed(
    title: str,
    description: Optional[str] = None,
    *,
    color: int = PRIMARY,
    author=None,
    footer: Optional[str] = None,
) -> discord.Embed:
    embed = discord.Embed(title=title, description=description, color=color, timestamp=now())
    if author:
        embed.set_author(name=str(author), icon_url=avatar_url(author))
    embed.set_footer(text=footer or f"{BRAND} | interface sobre")
    return embed


def success(title: str, description: Optional[str] = None, **kwargs) -> discord.Embed:
    return make_embed(title, description, color=SUCCESS, **kwargs)


def error(title: str, description: Optional[str] = None, **kwargs) -> discord.Embed:
    return make_embed(title, description, color=DANGER, **kwargs)


def warning(title: str, description: Optional[str] = None, **kwargs) -> discord.Embed:
    return make_embed(title, description, color=WARNING, **kwargs)


def info(title: str, description: Optional[str] = None, **kwargs) -> discord.Embed:
    return make_embed(title, description, color=INFO, **kwargs)


def add_fields(embed: discord.Embed, fields: Iterable[tuple[str, str, bool]]) -> discord.Embed:
    for name, value, inline in fields:
        embed.add_field(name=name, value=value or "Aucune donnÃ©e", inline=inline)
    return embed


def human_delta(seconds: int) -> str:
    seconds = max(0, int(seconds))
    units = (
        ("j", 86400),
        ("h", 3600),
        ("min", 60),
        ("s", 1),
    )
    parts: list[str] = []
    for label, size in units:
        value, seconds = divmod(seconds, size)
        if value:
            parts.append(f"{value}{label}")
    return " ".join(parts) or "0s"


async def respond(ctx: discord.ApplicationContext, embed: discord.Embed, *, ephemeral: bool = False):
    try:
        return await ctx.respond(embed=embed, ephemeral=ephemeral)
    except discord.errors.InteractionResponded:
        return await ctx.followup.send(embed=embed, ephemeral=ephemeral)


class ConfirmView(discord.ui.View):
    def __init__(self, author: discord.Member, *, timeout: float = 30):
        super().__init__(timeout=timeout)
        self.author = author
        self.value: Optional[bool] = None

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.author.id:
            await interaction.response.send_message(
                embed=warning("Action rÃ©servÃ©e", "Seule la personne qui a lancÃ© la commande peut confirmer."),
                ephemeral=True,
            )
            return False
        return True

    @discord.ui.button(label="Confirmer", style=discord.ButtonStyle.danger)
    async def confirm(self, button: discord.ui.Button, interaction: discord.Interaction):
        self.value = True
        for child in self.children:
            child.disabled = True
        await interaction.response.edit_message(view=self)
        self.stop()

    @discord.ui.button(label="Annuler", style=discord.ButtonStyle.secondary)
    async def cancel(self, button: discord.ui.Button, interaction: discord.Interaction):
        self.value = False
        for child in self.children:
            child.disabled = True
        await interaction.response.edit_message(view=self)
        self.stop()

