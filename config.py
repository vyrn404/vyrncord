"""
config.py — Gestion de la configuration VyrnCord
Le token et l'ID sont demandés interactivement au lancement.
Peuvent aussi être passés en arguments CLI pour les utilisateurs avancés.
"""


class Config:
    TOKEN: str = ""
    GUILD_ID: int = 0
    OUTPUT_DIR: str = "./rapports"

    @classmethod
    def prompt(cls) -> None:
        """Demande le token et l'ID du serveur à l'utilisateur."""
        print("  Entrez votre token de bot Discord.")
        print("  (Discord Developer Portal > Votre app > Bot > Token)\n")

        while not cls.TOKEN:
            token = input("  🔑 Token : ").strip()
            if token:
                cls.TOKEN = token
            else:
                print("  ❌ Le token ne peut pas être vide.\n")

        print()
        print("  Entrez l'ID de votre serveur Discord.")
        print("  (Clic droit sur le serveur > Copier l'identifiant)\n")

        while cls.GUILD_ID == 0:
            guild_raw = input("  🏠 ID du serveur : ").strip()
            if guild_raw.isdigit():
                cls.GUILD_ID = int(guild_raw)
            else:
                print("  ❌ L'ID doit être un nombre entier.\n")

    @classmethod
    def apply_args(cls, token: str | None, guild: int | None, output: str | None) -> None:
        """Applique les arguments CLI s'ils sont fournis (optionnel)."""
        if token:
            cls.TOKEN = token
        if guild:
            cls.GUILD_ID = guild
        if output:
            cls.OUTPUT_DIR = output

    @classmethod
    def is_complete(cls) -> bool:
        return bool(cls.TOKEN) and cls.GUILD_ID != 0