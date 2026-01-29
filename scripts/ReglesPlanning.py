# Imports
from datetime import timedelta

# Definition de la classe RèglesPlanning
class ReglesPlanning:
    def __init__(self, seuil_journalier, pause_obligatoire, id_regle=None):
        self.id_regle = id_regle                    # Identifiant de la règle
        self.seuil_journalier = seuil_journalier    # Seuil horaire à ne pas dépasser
        self.pause_obligatoire = pause_obligatoire  # Pause minimum à respecter

    @classmethod
    def load_from_db(cls, conn):
        # Connexion à la base de données
        cursor = conn.cursor()

        try:
            # Récuperation des règles de planning
            cursor.execute("SELECT id, seuil_journalier, pause_obligatoire FROM REGLES_PLANNING LIMIT 1")

            result = cursor.fetchone()

            if result:
                id_regle, seuil_str, pause_str = result
                h1, m1, s1 = [int(x) for x in str(seuil_str).split(':')]
                h2, m2, s2 = [int(x) for x in str(pause_str).split(':')]
                seuil_td = timedelta(hours=h1, minutes=m1, seconds=s1)
                pause_td = timedelta(hours=h2, minutes=m2, seconds=s2)
                return cls(seuil_td, pause_td, id_regle)
            else:
                # Valeurs par défaut si aucune règle trouvée
                return cls(timedelta(hours=7), timedelta(hours=1))

        finally:
            cursor.close()
            conn.close()