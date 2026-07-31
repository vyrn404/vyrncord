"""
analyzers/activity_analyzer.py — Détecte les salons inactifs.
Compare la date du dernier message à des seuils configurables
et produit des recommandations de nettoyage.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta
from collector.server_collector import ServerData, ChannelData


# ---------------------------------------------------------------------------
# Seuils d'inactivité (en jours)
# ---------------------------------------------------------------------------

INACTIVE_WARN_DAYS = 30     # inactif depuis 30 jours → avertissement
INACTIVE_DEAD_DAYS = 90     # inactif depuis 90 jours → salon "mort"
NEVER_USED_LABEL = "Jamais utilisé"


# ---------------------------------------------------------------------------
# Résultat
# ---------------------------------------------------------------------------

@dataclass
class InactiveChannel:
    name: str
    category: str | None
    last_activity: str          # date formatée ou NEVER_USED_LABEL
    days_inactive: int | None   # None si jamais utilisé
    status: str                 # "inactif" | "mort" | "jamais utilisé"


@dataclass
class ActivityResult:
    total_text_channels: int = 0
    active_channels: int = 0
    inactive_channels: list[InactiveChannel] = field(default_factory=list)
    dead_channels: list[InactiveChannel] = field(default_factory=list)
    never_used_channels: list[InactiveChannel] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Analyzer
# ---------------------------------------------------------------------------

class ActivityAnalyzer:

    def analyze(self, data: ServerData) -> ActivityResult:
        result = ActivityResult()
        now = datetime.now(timezone.utc)

        text_channels = [
            ch for ch in data.channels
            if ch.type in ("text", "news", "forum")
        ]
        result.total_text_channels = len(text_channels)

        for ch in text_channels:
            self._classify_channel(ch, result, now)

        result.active_channels = (
            result.total_text_channels
            - len(result.inactive_channels)
            - len(result.dead_channels)
            - len(result.never_used_channels)
        )

        self._build_recommendations(result)
        return result

    # -----------------------------------------------------------------------

    def _classify_channel(
        self,
        ch: ChannelData,
        result: ActivityResult,
        now: datetime,
    ) -> None:

        # Jamais utilisé
        if ch.last_message_at is None:
            entry = InactiveChannel(
                name=ch.name,
                category=ch.category,
                last_activity=NEVER_USED_LABEL,
                days_inactive=None,
                status="jamais utilisé",
            )
            result.never_used_channels.append(entry)
            return

        days = (now - ch.last_message_at).days

        if days >= INACTIVE_DEAD_DAYS:
            entry = InactiveChannel(
                name=ch.name,
                category=ch.category,
                last_activity=self._fmt_date(ch.last_message_at),
                days_inactive=days,
                status="mort",
            )
            result.dead_channels.append(entry)

        elif days >= INACTIVE_WARN_DAYS:
            entry = InactiveChannel(
                name=ch.name,
                category=ch.category,
                last_activity=self._fmt_date(ch.last_message_at),
                days_inactive=days,
                status="inactif",
            )
            result.inactive_channels.append(entry)

    def _fmt_date(self, dt: datetime) -> str:
        return dt.strftime("%d/%m/%Y")

    def _build_recommendations(self, result: ActivityResult) -> None:
        recs = []

        if result.dead_channels:
            recs.append(
                f"{len(result.dead_channels)} salon(s) sans activité depuis plus de "
                f"{INACTIVE_DEAD_DAYS} jours — envisagez de les archiver ou supprimer."
            )

        if result.never_used_channels:
            recs.append(
                f"{len(result.never_used_channels)} salon(s) n'ont jamais reçu de message "
                "— supprimez-les ou donnez-leur un objectif clair."
            )

        if result.inactive_channels:
            recs.append(
                f"{len(result.inactive_channels)} salon(s) inactifs depuis "
                f"{INACTIVE_WARN_DAYS} à {INACTIVE_DEAD_DAYS} jours "
                "— relancez-les avec du contenu ou regroupez-les."
            )

        total_inactive = (
            len(result.dead_channels)
            + len(result.never_used_channels)
            + len(result.inactive_channels)
        )
        ratio = total_inactive / result.total_text_channels if result.total_text_channels else 0

        if ratio > 0.5:
            recs.append(
                f"Plus de 50% de vos salons texte sont inactifs ({total_inactive}/"
                f"{result.total_text_channels}) — une restructuration du serveur "
                "améliorerait significativement l'expérience des membres."
            )

        result.recommendations = recs