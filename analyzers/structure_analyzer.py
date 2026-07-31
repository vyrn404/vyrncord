"""
analyzers/structure_analyzer.py — Analyse la structure du serveur.
Catégorise les salons, compte les rôles, détecte les anomalies de structure.
"""

from dataclasses import dataclass, field
from collector.server_collector import ServerData, ChannelData


# ---------------------------------------------------------------------------
# Résultat
# ---------------------------------------------------------------------------

@dataclass
class ChannelBreakdown:
    total: int = 0
    text: int = 0
    voice: int = 0
    forum: int = 0
    stage: int = 0
    announcement: int = 0
    category: int = 0
    other: int = 0


@dataclass
class StructureResult:
    # Salons
    channel_breakdown: ChannelBreakdown = field(default_factory=ChannelBreakdown)
    categories: list[str] = field(default_factory=list)          # noms des catégories
    channels_without_category: list[str] = field(default_factory=list)

    # Rôles
    total_roles: int = 0
    managed_roles: int = 0       # rôles gérés par des bots
    empty_roles: int = 0         # rôles sans membres
    empty_role_names: list[str] = field(default_factory=list)

    # Anomalies de structure
    warnings: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Analyzer
# ---------------------------------------------------------------------------

class StructureAnalyzer:

    # Seuils configurables
    MAX_CHANNELS = 500          # limite Discord
    WARN_CHANNELS = 400         # seuil d'alerte
    WARN_CHANNELS_NO_CAT = 5    # salons sans catégorie — au delà c'est du désordre
    WARN_EMPTY_ROLES = 10       # trop de rôles vides = mauvaise hygiène

    def analyze(self, data: ServerData) -> StructureResult:
        result = StructureResult()

        self._analyze_channels(data, result)
        self._analyze_roles(data, result)
        self._detect_warnings(result)

        return result

    # -----------------------------------------------------------------------

    def _analyze_channels(self, data: ServerData, result: StructureResult) -> None:
        breakdown = ChannelBreakdown()
        categories_seen: set[str] = set()

        for ch in data.channels:
            breakdown.total += 1

            match ch.type:
                case "text":
                    breakdown.text += 1
                case "voice":
                    breakdown.voice += 1
                case "forum":
                    breakdown.forum += 1
                case "stage_voice":
                    breakdown.stage += 1
                case "news":
                    breakdown.announcement += 1
                case "category":
                    breakdown.category += 1
                    categories_seen.add(ch.name)
                case _:
                    breakdown.other += 1

            if ch.category is None and ch.type != "category":
                result.channels_without_category.append(ch.name)

        result.channel_breakdown = breakdown
        result.categories = sorted(categories_seen)

    def _analyze_roles(self, data: ServerData, result: StructureResult) -> None:
        result.total_roles = len(data.roles)

        for role in data.roles:
            if role.is_managed:
                result.managed_roles += 1

            # Le rôle @everyone (position 0) a toujours 0 membres listés — on l'ignore
            if role.member_count == 0 and role.position != 0 and not role.is_managed:
                result.empty_roles += 1
                result.empty_role_names.append(role.name)

    def _detect_warnings(self, result: StructureResult) -> None:
        bd = result.channel_breakdown

        if bd.total >= self.WARN_CHANNELS:
            result.warnings.append(
                f"Nombre de salons élevé ({bd.total}/{self.MAX_CHANNELS}) "
                "— risque d'atteindre la limite Discord."
            )

        if len(result.channels_without_category) > self.WARN_CHANNELS_NO_CAT:
            result.warnings.append(
                f"{len(result.channels_without_category)} salons sans catégorie "
                "— la navigation peut être confuse pour les membres."
            )

        if result.empty_roles > self.WARN_EMPTY_ROLES:
            result.warnings.append(
                f"{result.empty_roles} rôles vides détectés "
                "— nettoyage recommandé pour plus de lisibilité."
            )