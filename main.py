import importlib
import json
import logging
import os
from pathlib import Path

import discord
from discord.ext import commands

from utils import ui


ROOT = Path(__file__).parent
TOKEN_FILE = ROOT / "token.json"
os.chdir(ROOT)

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s:%(name)s: %(message)s",
)
log = logging.getLogger("NovaManager")


def load_token() -> str:
    with TOKEN_FILE.open("r", encoding="utf-8") as file:
        token = json.load(file).get("token", "").strip()
    if not token:
        raise RuntimeError("token.json ne contient pas de token valide.")
    return token


intents = discord.Intents.all()
bot = commands.Bot(
    command_prefix=commands.when_mentioned_or("!"),
    intents=intents,
    case_insensitive=True,
    help_command=None,
    activity=discord.Activity(type=discord.ActivityType.watching, name="NovaManager | /help"),
)


COGS = [
    ("cogs.moderation.ban", "BanCog"),
    ("cogs.moderation.banned_members", "BannedMembersCog"),
    ("cogs.moderation.clear", "ClearCog"),
    ("cogs.moderation.clear_warn", "ClearWarnCog"),
    ("cogs.moderation.create_category", "CreateCategoryCog"),
    ("cogs.moderation.create_channel", "CreateChannelCog"),
    ("cogs.moderation.deafen", "DeafenCog"),
    ("cogs.moderation.delete_category", "DeleteCategoryCog"),
    ("cogs.moderation.delete_channel", "DeleteChannelCog"),
    ("cogs.moderation.derank", "DerankCog"),
    ("cogs.moderation.invited", "InvitedCog"),
    ("cogs.moderation.invites", "InvitesCog"),
    ("cogs.moderation.kick", "KickCog"),
    ("cogs.moderation.kick", "KickedCog"),
    ("cogs.moderation.leaderboard_message", "MessageLeaderboardCog"),
    ("cogs.moderation.leaderboard_invite", "InviteLeaderboardCog"),
    ("cogs.moderation.lock", "LockCog"),
    ("cogs.moderation.member_count", "MemberCountCog"),
    ("cogs.moderation.member_list", "MemberListCog"),
    ("cogs.moderation.mute", "MuteCog"),
    ("cogs.moderation.rank", "RankCog"),
    ("cogs.moderation.remove_warn", "RemoveWarnCog"),
    ("cogs.moderation.renew", "RenewCog"),
    ("cogs.moderation.resetinvites", "ResetInvitesCog"),
    ("cogs.moderation.roleinfo", "RoleInfoCog"),
    ("cogs.moderation.slowmode", "SlowModeCog"),
    ("cogs.moderation.slowmode", "SlowModeStateCog"),
    ("cogs.moderation.unban", "UnbanCog"),
    ("cogs.moderation.unlock", "UnlockCog"),
    ("cogs.moderation.unmute", "UnmuteCog"),
    ("cogs.moderation.userinfo", "UserInfoCog"),
    ("cogs.moderation.vocalkick", "VocalKickCog"),
    ("cogs.moderation.voice_mute", "VoiceMuteCog"),
    ("cogs.moderation.voice_unmute", "VoiceUnmuteCog"),
    ("cogs.moderation.warn", "WarnCog"),
    ("cogs.moderation.warn", "WarningsCog"),
    ("cogs.compatibility.classic_commands", "ClassicCommandsCog"),
    ("cogs.community.community", "CommunityCog"),
    ("cogs.automation.automation", "AutomationCog"),
    ("cogs.tools.banner", "BannerCog"),
    ("cogs.tools.embed", "EmbedCog"),
    ("cogs.tools.utilities", "FuturisticCog"),
    ("cogs.tools.timer", "TimerCog"),
    ("cogs.events.captcha", "SetCaptchaCog"),
    ("cogs.events.captcha", "CaptchaCog"),
    ("cogs.events.goodbye", "SetGoodbyeCog"),
    ("cogs.events.goodbye", "GoodbyeCog"),
    ("cogs.events.welcome", "SetWelcomeCog"),
    ("cogs.events.welcome", "WelcomeCog"),
    ("cogs.info.botinfo", "BotInfoCog"),
    ("cogs.info.help", "HelpCog"),
    ("cogs.info.ping", "PingCog"),
    ("cogs.info.server_info", "ServerInfoCog"),
]

DISABLED_SLASH_COMMANDS = {
    "banned_members",
    "botinfo",
    "clear_warn",
    "create_category",
    "create_channel",
    "delete_category",
    "delete_channel",
    "derank",
    "emoji_info",
    "faq_list",
    "giveaway",
    "invited",
    "kicked",
    "leaderboard_invite",
    "leaderboard_message",
    "member_count",
    "rank",
    "resetinvites",
    "role_members",
    "role_panel",
    "roles_overview",
    "slowmode_state",
    "ticket_panel",
    "automod_words",
}


def apply_slash_command_limit():
    bot._pending_application_commands = [
        command for command in bot.pending_application_commands
        if command.name not in DISABLED_SLASH_COMMANDS
    ]
    bot._application_commands = {
        key: command for key, command in bot._application_commands.items()
        if command.name not in DISABLED_SLASH_COMMANDS
    }


@bot.event
async def on_ready():
    log.info("Connecte en tant que %s | latence %.0f ms", bot.user, bot.latency * 1000)
    total_commands = len(bot.application_commands) + len(bot.pending_application_commands)
    log.info("Commandes slash preparees: %s", total_commands)


@bot.event
async def on_application_command_error(ctx: discord.ApplicationContext, error: Exception):
    original = getattr(error, "original", error)
    log.exception("Erreur slash command: %s", original)

    if isinstance(original, commands.MissingPermissions):
        embed = ui.error("Permission refusee", "Tu n'as pas les permissions necessaires pour cette action.")
    elif isinstance(original, commands.BotMissingPermissions):
        embed = ui.error("Permission bot manquante", "Il me manque une permission Discord pour terminer cette action.")
    elif isinstance(original, commands.CommandOnCooldown):
        embed = ui.warning("Doucement", f"Reessaie dans {original.retry_after:.1f}s.")
    else:
        embed = ui.error("Action interrompue", "J'ai rencontre une erreur. Elle a ete enregistree cote console.")

    await ui.respond(ctx, embed, ephemeral=True)


def load_cogs():
    for module_name, class_name in COGS:
        try:
            module = importlib.import_module(module_name)
            cog_class = getattr(module, class_name)
            bot.add_cog(cog_class(bot))
            log.info("Cog charge: %s.%s", module_name, class_name)
        except Exception as exc:
            log.exception("Impossible de charger %s.%s: %s", module_name, class_name, exc)
    apply_slash_command_limit()


if __name__ == "__main__":
    load_cogs()
    bot.run(load_token())
