"""
collector/server_collector.py — Collecte les données brutes d'un serveur Discord.
Ce module se connecte via le bot, récupère tout ce dont on a besoin,
puis se déconnecte proprement. Pas d'état persistant.
"""

import asyncio
import discord
from datetime import datetime, timezone
from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# Structures de données
# ---------------------------------------------------------------------------

@dataclass
class ChannelData:
    id: int
    name: str
    type: str                        # text, voice, forum, stage, category...
    category: str | None             # nom de la catégorie parente
    position: int
    last_message_at: datetime | None  # pour détecter l'inactivité
    permissions_overwrites: list[dict] = field(default_factory=list)


@dataclass
class RoleData:
    id: int
    name: str
    color: int
    position: int
    is_managed: bool                 # rôle géré par un bot/intégration
    permissions: discord.Permissions
    member_count: int


@dataclass
class ServerData:
    # Infos générales
    id: int
    name: str
    owner_id: int
    created_at: datetime
    member_count: int
    collected_at: datetime

    # Contenu
    channels: list[ChannelData] = field(default_factory=list)
    roles: list[RoleData] = field(default_factory=list)

    # Paramètres de sécurité natifs Discord
    verification_level: str = ""
    explicit_content_filter: str = ""
    mfa_level: str = ""
    default_notifications: str = ""


# ---------------------------------------------------------------------------
# Collector
# ---------------------------------------------------------------------------

class ServerCollector:
    """
    Se connecte à Discord, collecte les données du serveur cible,
    puis se déconnecte. Retourne un objet ServerData.
    """

    def __init__(self, token: str, guild_id: int) -> None:
        self.token = token
        self.guild_id = guild_id
        self._data: ServerData | None = None

    async def collect(self) -> ServerData:
        """Point d'entrée principal. Retourne les données collectées."""
        intents = discord.Intents.default()
        intents.members = True
        intents.message_content = True

        client = discord.Client(intents=intents)

        @client.event
        async def on_ready() -> None:
            print(f"🤖 Bot connecté en tant que : {client.user}")
            try:
                guild = client.get_guild(self.guild_id)
                if guild is None:
                    raise ValueError(
                        f"Serveur introuvable (ID: {self.guild_id}). "
                        "Vérifiez que le bot est bien invité sur ce serveur."
                    )

                print(f"📡 Collecte en cours sur : {guild.name}")
                self._data = await self._extract(guild)
                print(f"✅ Collecte terminée — {len(self._data.channels)} salons, "
                      f"{len(self._data.roles)} rôles")
            finally:
                await client.close()

        await client.start(self.token)

        if self._data is None:
            raise RuntimeError("La collecte a échoué sans erreur explicite.")

        return self._data

    # -----------------------------------------------------------------------
    # Méthodes privées
    # -----------------------------------------------------------------------

    async def _extract(self, guild: discord.Guild) -> ServerData:
        """Extrait toutes les données utiles depuis l'objet Guild Discord."""

        data = ServerData(
            id=guild.id,
            name=guild.name,
            owner_id=guild.owner_id,
            created_at=guild.created_at,
            member_count=guild.member_count,
            collected_at=datetime.now(timezone.utc),
            verification_level=str(guild.verification_level),
            explicit_content_filter=str(guild.explicit_content_filter),
            mfa_level=str(guild.mfa_level),
            default_notifications=str(guild.default_notifications),
        )

        data.channels = await self._extract_channels(guild)
        data.roles = self._extract_roles(guild)

        return data

    async def _extract_channels(self, guild: discord.Guild) -> list[ChannelData]:
        """Extrait tous les salons avec leur dernière activité."""
        channels = []

        for channel in guild.channels:
            last_message_at = None

            # On récupère le dernier message uniquement pour les salons texte
            if isinstance(channel, discord.TextChannel):
                try:
                    # fetch_history avec limit=1 est l'appel le moins coûteux
                    messages = [m async for m in channel.history(limit=1)]
                    if messages:
                        last_message_at = messages[0].created_at
                except (discord.Forbidden, discord.HTTPException):
                    pass  # Pas accès à ce salon — on ignore proprement

            # Permissions spécifiques au salon (overwrites)
            overwrites = []
            for target, overwrite in channel.overwrites.items():
                allow, deny = overwrite.pair()
                overwrites.append({
                    "target": str(target),
                    "type": "role" if isinstance(target, discord.Role) else "member",
                    "allow": list(allow),
                    "deny": list(deny),
                })

            channels.append(ChannelData(
                id=channel.id,
                name=channel.name,
                type=str(channel.type),
                category=channel.category.name if channel.category else None,
                position=channel.position,
                last_message_at=last_message_at,
                permissions_overwrites=overwrites,
            ))

        return channels

    def _extract_roles(self, guild: discord.Guild) -> list[RoleData]:
        """Extrait tous les rôles avec leurs permissions."""
        roles = []

        for role in guild.roles:
            # Compte le nombre de membres ayant ce rôle
            member_count = sum(1 for m in guild.members if role in m.roles)

            roles.append(RoleData(
                id=role.id,
                name=role.name,
                color=role.color.value,
                position=role.position,
                is_managed=role.managed,
                permissions=role.permissions,
                member_count=member_count,
            ))

        return roles