"""
reporters/txt_reporter.py — Génère le rapport d'analyse au format .txt.
Prend les résultats des 3 analyzers et produit un fichier structuré et lisible.
"""

import os
from datetime import datetime, timezone
from collector.server_collector import ServerData
from analyzers.structure_analyzer import StructureResult
from analyzers.security_analyzer import SecurityResult, DANGEROUS_PERMISSIONS
from analyzers.activity_analyzer import ActivityResult


# ---------------------------------------------------------------------------
# Constantes de mise en page
# ---------------------------------------------------------------------------

WIDTH = 60
SEP_HEAVY = "═" * WIDTH
SEP_LIGHT = "─" * WIDTH
SEP_DOT   = "·" * WIDTH


def _header(title: str) -> str:
    return f"\n{SEP_HEAVY}\n  {title}\n{SEP_HEAVY}"


def _section(title: str) -> str:
    return f"\n{SEP_LIGHT}\n  {title}\n{SEP_LIGHT}"


def _bullet(text: str, indent: int = 2) -> str:
    prefix = " " * indent
    # Gestion du retour à la ligne pour les textes longs
    words = text.split()
    lines = []
    current = f"{prefix}• "
    for word in words:
        if len(current) + len(word) + 1 > WIDTH:
            lines.append(current)
            current = " " * (indent + 2) + word + " "
        else:
            current += word + " "
    lines.append(current.rstrip())
    return "\n".join(lines)


def _risk_label(score: int) -> str:
    if score <= 10:
        return "✅ FAIBLE"
    if score <= 30:
        return "⚠️  MODÉRÉ"
    if score <= 60:
        return "🔶 ÉLEVÉ"
    return "🔴 CRITIQUE"


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TxtReporter:

    def __init__(self, output_dir: str = "./rapports") -> None:
        self.output_dir = output_dir

    def generate(
        self,
        server: ServerData,
        structure: StructureResult,
        security: SecurityResult,
        activity: ActivityResult,
    ) -> str:
        """Génère le rapport et retourne le chemin du fichier créé."""
        os.makedirs(self.output_dir, exist_ok=True)

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        safe_name = "".join(c if c.isalnum() else "_" for c in server.name)
        filename = f"vyrncord_{safe_name}_{timestamp}.txt"
        filepath = os.path.join(self.output_dir, filename)

        lines = self._build(server, structure, security, activity)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return filepath

    # -----------------------------------------------------------------------
    # Construction du rapport
    # -----------------------------------------------------------------------

    def _build(
        self,
        server: ServerData,
        structure: StructureResult,
        security: SecurityResult,
        activity: ActivityResult,
    ) -> list[str]:
        lines: list[str] = []

        lines += self._section_title(server)
        lines += self._section_summary(server, structure, security, activity)
        lines += self._section_structure(structure)
        lines += self._section_security(security)
        lines += self._section_activity(activity)
        lines += self._section_recommendations(structure, security, activity)
        lines += self._section_footer()

        return lines

    # -----------------------------------------------------------------------

    def _section_title(self, server: ServerData) -> list[str]:
        collected = server.collected_at.strftime("%d/%m/%Y à %H:%M UTC")
        created   = server.created_at.strftime("%d/%m/%Y")
        return [
            _header("⚔  V Y R N C O R D  —  Rapport d'analyse"),
            "",
            f"  Serveur    : {server.name}",
            f"  ID         : {server.id}",
            f"  Créé le    : {created}",
            f"  Membres    : {server.member_count}",
            f"  Analysé le : {collected}",
            "",
        ]

    def _section_summary(
        self,
        server: ServerData,
        structure: StructureResult,
        security: SecurityResult,
        activity: ActivityResult,
    ) -> list[str]:
        risk_label = _risk_label(security.risk_score)
        total_inactive = (
            len(activity.dead_channels)
            + len(activity.inactive_channels)
            + len(activity.never_used_channels)
        )
        all_recs = (
            structure.warnings
            + security.recommendations
            + activity.recommendations
        )

        return [
            _section("📊 RÉSUMÉ EXÉCUTIF"),
            "",
            f"  Salons           : {structure.channel_breakdown.total}",
            f"  Rôles            : {structure.total_roles}",
            f"  Salons inactifs  : {total_inactive}",
            f"  Score de risque  : {security.risk_score} — {risk_label}",
            f"  Recommandations  : {len(all_recs)}",
            "",
        ]

    def _section_structure(self, structure: StructureResult) -> list[str]:
        bd = structure.channel_breakdown
        lines = [
            _section("🏗  STRUCTURE DU SERVEUR"),
            "",
            "  Répartition des salons :",
            f"    Texte         : {bd.text}",
            f"    Vocal         : {bd.voice}",
            f"    Forum         : {bd.forum}",
            f"    Annonces      : {bd.announcement}",
            f"    Stage         : {bd.stage}",
            f"    Catégories    : {bd.category}",
            f"    Autres        : {bd.other}",
            f"    ─────────────────────",
            f"    Total         : {bd.total}",
            "",
        ]

        # Catégories
        if structure.categories:
            lines.append("  Catégories :")
            for cat in structure.categories:
                lines.append(f"    • {cat}")
            lines.append("")

        # Salons sans catégorie
        if structure.channels_without_category:
            lines.append(
                f"  ⚠️  Salons sans catégorie ({len(structure.channels_without_category)}) :"
            )
            for ch in structure.channels_without_category[:10]:
                lines.append(f"    • {ch}")
            if len(structure.channels_without_category) > 10:
                lines.append(f"    ... et {len(structure.channels_without_category) - 10} autres")
            lines.append("")

        # Rôles
        lines += [
            "  Rôles :",
            f"    Total         : {structure.total_roles}",
            f"    Gérés (bots)  : {structure.managed_roles}",
            f"    Vides         : {structure.empty_roles}",
        ]

        if structure.empty_role_names:
            lines.append("    Rôles vides :")
            for name in structure.empty_role_names[:8]:
                lines.append(f"      • {name}")
            if len(structure.empty_role_names) > 8:
                lines.append(f"      ... et {len(structure.empty_role_names) - 8} autres")

        lines.append("")

        # Avertissements de structure
        if structure.warnings:
            lines.append("  ⚠️  Avertissements :")
            for w in structure.warnings:
                lines.append(_bullet(w))
            lines.append("")

        return lines

    def _section_security(self, security: SecurityResult) -> list[str]:
        risk_label = _risk_label(security.risk_score)
        mfa_str = "✅ Activée" if security.mfa_enabled else "❌ Désactivée"

        lines = [
            _section("🔒 SÉCURITÉ"),
            "",
            "  Paramètres Discord :",
            f"    Vérification       : {security.verification_level}",
            f"    Filtre explicite   : {security.explicit_content_filter}",
            f"    2FA modérateurs    : {mfa_str}",
            f"    Notifications déf. : {security.default_notifications}",
            "",
            f"  Score de risque global : {security.risk_score} — {risk_label}",
            "",
        ]

        # Rôles à risque
        if security.risk_roles:
            lines.append(f"  Rôles à risque ({len(security.risk_roles)}) :")
            for role in security.risk_roles:
                perms_str = ", ".join(role.dangerous_permissions)
                lines.append(f"    [{role.risk_level.upper()}] @{role.name} "
                             f"({role.member_count} membre(s))")
                lines.append(f"      Permissions : {perms_str}")
            lines.append("")
        else:
            lines += ["  ✅ Aucun rôle à risque détecté.", ""]

        # @everyone
        if security.everyone_dangerous_perms:
            perms_str = ", ".join(security.everyone_dangerous_perms)
            lines += [
                "  ⚠️  @everyone — permissions sensibles :",
                f"    {perms_str}",
                "",
            ]
        else:
            lines += ["  ✅ @everyone — aucune permission sensible.", ""]

        return lines

    def _section_activity(self, activity: ActivityResult) -> list[str]:
        total_inactive = (
            len(activity.dead_channels)
            + len(activity.inactive_channels)
            + len(activity.never_used_channels)
        )

        lines = [
            _section("💤 ACTIVITÉ DES SALONS"),
            "",
            f"  Salons texte analysés : {activity.total_text_channels}",
            f"  Actifs                : {activity.active_channels}",
            f"  Inactifs (30-90j)     : {len(activity.inactive_channels)}",
            f"  Morts (90j+)          : {len(activity.dead_channels)}",
            f"  Jamais utilisés       : {len(activity.never_used_channels)}",
            "",
        ]

        if activity.dead_channels:
            lines.append(f"  🔴 Salons morts (90j+) :")
            for ch in activity.dead_channels:
                cat = f"[{ch.category}]" if ch.category else "[sans catégorie]"
                lines.append(f"    • #{ch.name} {cat} — dernier msg : {ch.last_activity}")
            lines.append("")

        if activity.never_used_channels:
            lines.append(f"  ⚫ Jamais utilisés :")
            for ch in activity.never_used_channels:
                cat = f"[{ch.category}]" if ch.category else "[sans catégorie]"
                lines.append(f"    • #{ch.name} {cat}")
            lines.append("")

        if activity.inactive_channels:
            lines.append(f"  🟡 Inactifs (30-90j) :")
            for ch in activity.inactive_channels:
                cat = f"[{ch.category}]" if ch.category else "[sans catégorie]"
                lines.append(f"    • #{ch.name} {cat} — dernier msg : {ch.last_activity} "
                             f"({ch.days_inactive}j)")
            lines.append("")

        if total_inactive == 0:
            lines += ["  ✅ Tous les salons sont actifs.", ""]

        return lines

    def _section_recommendations(
        self,
        structure: StructureResult,
        security: SecurityResult,
        activity: ActivityResult,
    ) -> list[str]:
        all_recs = structure.warnings + security.recommendations + activity.recommendations

        lines = [_section("💡 RECOMMANDATIONS"), ""]

        if not all_recs:
            lines += ["  ✅ Aucune recommandation — votre serveur est en bonne santé !", ""]
            return lines

        for i, rec in enumerate(all_recs, 1):
            lines.append(f"  {i}. {rec}")
            lines.append("")

        return lines

    def _section_footer(self) -> list[str]:
        return [
            SEP_HEAVY,
            "  Rapport généré par VyrnCord v1.0.0",
            "  github.com/vyrn404/vyrncord",
            SEP_HEAVY,
            "",
        ]