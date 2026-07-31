"""
analyzers/security_analyzer.py — Analyse les permissions et la sécurité du serveur.
Détecte les permissions dangereuses, les rôles trop puissants,
et vérifie les paramètres de sécurité natifs Discord.
"""

import discord
from dataclasses import dataclass, field
from collector.server_collector import ServerData, RoleData


# ---------------------------------------------------------------------------
# Permissions considérées comme dangereuses
# ---------------------------------------------------------------------------

DANGEROUS_PERMISSIONS: dict[str, str] = {
    "administrator":          "Accès total au serveur — contourne toutes les restrictions.",
    "manage_guild":           "Peut modifier les paramètres du serveur.",
    "manage_roles":           "Peut créer, modifier et supprimer des rôles.",
    "manage_channels":        "Peut créer, modifier et supprimer des salons.",
    "manage_webhooks":        "Peut créer des webhooks (risque de fuite de données).",
    "mention_everyone":       "Peut mentionner @everyone et @here.",
    "ban_members":            "Peut bannir des membres.",
    "kick_members":           "Peut expulser des membres.",
    "manage_messages":        "Peut supprimer les messages des autres.",
    "manage_nicknames":       "Peut changer les pseudos des membres.",
    "view_audit_log":         "Peut voir le journal d'audit du serveur.",
    "move_members":           "Peut déplacer des membres entre salons vocaux.",
}


# ---------------------------------------------------------------------------
# Résultat
# ---------------------------------------------------------------------------

@dataclass
class RiskRole:
    name: str
    member_count: int
    dangerous_permissions: list[str] = field(default_factory=list)
    risk_level: str = "moyen"   # faible | moyen | élevé | critique


@dataclass
class SecurityResult:
    # Paramètres natifs Discord
    verification_level: str = ""
    explicit_content_filter: str = ""
    mfa_enabled: bool = False
    default_notifications: str = ""

    # Rôles à risque
    risk_roles: list[RiskRole] = field(default_factory=list)
    admin_roles: list[str] = field(default_factory=list)        # rôles avec administrator
    everyone_dangerous_perms: list[str] = field(default_factory=list)  # @everyone trop permissif

    # Score global (0 = parfait, plus c'est haut, plus c'est risqué)
    risk_score: int = 0

    # Recommandations de sécurité
    recommendations: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Analyzer
# ---------------------------------------------------------------------------

class SecurityAnalyzer:

    def analyze(self, data: ServerData) -> SecurityResult:
        result = SecurityResult(
            verification_level=data.verification_level,
            explicit_content_filter=data.explicit_content_filter,
            mfa_enabled=data.mfa_level not in ("none", "0"),
            default_notifications=data.default_notifications,
        )

        self._analyze_roles(data, result)
        self._analyze_everyone(data, result)
        self._compute_risk_score(result)
        self._build_recommendations(result)

        return result

    # -----------------------------------------------------------------------

    def _analyze_roles(self, data: ServerData, result: SecurityResult) -> None:
        for role in data.roles:
            if role.name == "@everyone":
                continue  # Traité séparément

            dangerous = self._get_dangerous_perms(role.permissions)
            if not dangerous:
                continue

            risk_role = RiskRole(
                name=role.name,
                member_count=role.member_count,
                dangerous_permissions=dangerous,
            )

            # Niveau de risque selon les permissions
            if "administrator" in dangerous:
                risk_role.risk_level = "critique"
                result.admin_roles.append(role.name)
            elif len(dangerous) >= 4:
                risk_role.risk_level = "élevé"
            elif len(dangerous) >= 2:
                risk_role.risk_level = "moyen"
            else:
                risk_role.risk_level = "faible"

            result.risk_roles.append(risk_role)

    def _analyze_everyone(self, data: ServerData, result: SecurityResult) -> None:
        """Vérifie si @everyone a des permissions trop larges."""
        for role in data.roles:
            if role.name == "@everyone":
                dangerous = self._get_dangerous_perms(role.permissions)
                result.everyone_dangerous_perms = dangerous
                break

    def _get_dangerous_perms(self, permissions: discord.Permissions) -> list[str]:
        """Retourne la liste des permissions dangereuses activées."""
        found = []
        for perm_name in DANGEROUS_PERMISSIONS:
            if getattr(permissions, perm_name, False):
                found.append(perm_name)
        return found

    def _compute_risk_score(self, result: SecurityResult) -> None:
        score = 0

        # Vérification Discord
        level_scores = {"none": 20, "low": 10, "medium": 5, "high": 2, "highest": 0}
        score += level_scores.get(result.verification_level, 10)

        # 2FA non obligatoire pour les modérateurs
        if not result.mfa_enabled:
            score += 15

        # Rôles à risque
        for role in result.risk_roles:
            match role.risk_level:
                case "critique":
                    score += 25
                case "élevé":
                    score += 15
                case "moyen":
                    score += 8
                case "faible":
                    score += 3

        # @everyone trop permissif
        score += len(result.everyone_dangerous_perms) * 10

        result.risk_score = score

    def _build_recommendations(self, result: SecurityResult) -> None:
        recs = []

        if result.verification_level in ("none", "low"):
            recs.append(
                "Augmentez le niveau de vérification du serveur (Paramètres > Modération) "
                "— le niveau actuel laisse entrer n'importe qui sans friction."
            )

        if not result.mfa_enabled:
            recs.append(
                "Activez l'authentification 2FA obligatoire pour les modérateurs "
                "(Paramètres > Sécurité) — protège contre les comptes compromis."
            )

        if result.admin_roles:
            roles_str = ", ".join(f"'{r}'" for r in result.admin_roles)
            recs.append(
                f"Les rôles {roles_str} ont la permission Administrateur. "
                "Préférez des permissions granulaires — Administrator contourne toutes les restrictions."
            )

        if result.everyone_dangerous_perms:
            perms_str = ", ".join(result.everyone_dangerous_perms)
            recs.append(
                f"@everyone possède des permissions sensibles : {perms_str}. "
                "Retirez-les — tous les nouveaux membres les obtiennent automatiquement."
            )

        if result.explicit_content_filter == "disabled":
            recs.append(
                "Le filtre de contenu explicite est désactivé "
                "— activez-le pour protéger votre communauté."
            )

        result.recommendations = recs