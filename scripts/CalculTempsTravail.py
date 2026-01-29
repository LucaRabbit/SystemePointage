# Imports
from TravailJournalier import TravailJournalier
from ReglesPlanning import ReglesPlanning
from Pointage import Pointage
from fonctions_conn import get_connection

# Definition de la classe pour le calcul et l'enregistrement du temps de travail
class CalculTempsTravail:
    def __init__(self):
        self.conn = get_connection()                        # Connexion à la base de données
        self.regle = ReglesPlanning.load_from_db(self.conn) # Récupération des règles de planning
        self.seuil_journalier = self.regle.seuil_journalier # Sélection de la règle du seuil journalier
        self.jours = {}                                     # Dictionnaire des jours par employé

    def save(self):
        if not self.conn.is_connected():
            self.conn = get_connection()
        try:
            for jour in self.jours.values():
                jour.save(self.conn)
        finally:
            self.conn.close()

    # Récupère les pointages du jour + regroupement par employé
    def get_pointages(self, date_du_jour):
        # Connexion à la base de données
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            # Récuperation des pointages du jour + classement par employé et horodatage
            cursor.execute("SELECT * FROM POINTAGES WHERE date = %s ORDER BY id_EMPLOYES, horodatage", (date_du_jour,))

            for row in cursor.fetchall():

                # Transformation de chaque ligne en objet Pointage
                pointage = Pointage(
                    date=row["date"],
                    type_pointage=row["type_pointage"],
                    horodatage=row["horodatage"],
                    id_employes=row["id_EMPLOYES"],
                    correction=row["correction"],
                    id_horodatage_corrige=row["id_horodatage_corrige"],
                    id_pointage=row["id"]
                )
                # Création d'une clé unique pour chaque employé et chaque jour
                key = (pointage.id_employes, pointage.date)

                # Vérification si un travail journalier existe déjà pour cet employé
                if key not in self.jours: # Création pour cet employé
                    self.jours[key] = TravailJournalier(pointage.id_employes, pointage.date, self.seuil_journalier)

                # Ajout du pointage à la date correspondante
                self.jours[key].traiter_pointage(pointage)

        finally:
            cursor.close()
            conn.close()