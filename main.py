"""
main.py — Point d'entrée CLI de VyrnCord
Usage :
    python main.py
    python main.py --token MON_TOKEN --guild MON_GUILD_ID
"""

import argparse
import asyncio
import sys

from config import Config
from collector.server_collector import ServerCollector
from analyzers.structure_analyzer import StructureAnalyzer
from analyzers.security_analyzer import SecurityAnalyzer
from analyzers.activity_analyzer import ActivityAnalyzer
from reporters.txt_reporter import TxtReporter


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="vyrncord",
        description="VyrnCord — Analyseur et auditeur de serveurs Discord",
    )
    parser.add_argument("--token", type=str, help="Token du bot Discord (optionnel)")
    parser.add_argument("--guild", type=int, help="ID du serveur Discord (optionnel)")
    parser.add_argument(
        "--output",
        type=str,
        default="./rapports",
        help="Dossier de sortie des rapports (défaut : ./rapports)",
    )
    return parser.parse_args()


def banner() -> None:
    print("""
╔══════════════════════════════════════╗
║           V y r n C o r d            ║
║    Analyseur de serveurs Discord     ║
║            v1.0.0 — CLI              ║
╚══════════════════════════════════════╝
""")


async def run() -> None:
    banner()

    args = parse_args()

    # Appliquer les arguments CLI si fournis
    Config.apply_args(args.token, args.guild, args.output)

    # Si infos manquantes, on demande interactivement
    if not Config.is_complete():
        print("─" * 44)
        print("  Configuration\n")
        Config.prompt()

    print("─" * 44)
    print(f"  Guild ID : {Config.GUILD_ID}")
    print(f"  Sortie   : {Config.OUTPUT_DIR}")
    print("─" * 44 + "\n")

    # Collecte
    print("⏳ Connexion au serveur Discord...\n")
    try:
        collector = ServerCollector(Config.TOKEN, Config.GUILD_ID)
        server_data = await collector.collect()
    except ValueError as e:
        print(f"\n❌ Erreur : {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erreur inattendue : {e}")
        sys.exit(1)

    print(f"\n📊 Aperçu rapide :")
    print(f"   Serveur  : {server_data.name}")
    print(f"   Membres  : {server_data.member_count}")
    print(f"   Salons   : {len(server_data.channels)}")
    print(f"   Rôles    : {len(server_data.roles)}")

    # Analyse
    print(f"\n⏳ Analyse en cours...")
    structure = StructureAnalyzer().analyze(server_data)
    security  = SecurityAnalyzer().analyze(server_data)
    activity  = ActivityAnalyzer().analyze(server_data)
    print(f"   ✅ Structure analysée")
    print(f"   ✅ Sécurité analysée  — score de risque : {security.risk_score}")
    print(f"   ✅ Activité analysée  — {len(activity.dead_channels)} salon(s) mort(s)")

    # Rapport
    print(f"\n📝 Génération du rapport...")
    reporter = TxtReporter(output_dir=Config.OUTPUT_DIR)
    filepath = reporter.generate(server_data, structure, security, activity)
    print(f"\n✅ Rapport généré avec succès !")
    print(f"   📄 {filepath}\n")


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()