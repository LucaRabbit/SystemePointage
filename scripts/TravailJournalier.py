# Imports
from datetime import timedelta
from fonctions_texte import timedelta_to_time_str, succes

# Definition de la classe du travail journalier d'un employé
class TravailJournalier:
    def __init__(self, id_employe, date, seuil_journalier):
        self.id_employe = id_employe              # Identifiant de l'employé
        self.date = date                          # Date du jour travaillé
        self.seuil_journalier = seuil_journalier  # Seuil horaire à ne pas dépasser
        self.pointages = []                       # Liste des pointages du jour
        self.correction = {}                      # Dictionnaire des corrections (clé = id_horodatage_corrige)

    def save(self, conn):
        # Connexion à la base de données
        if not conn.is_connected():
            conn.reconnect()

        cursor = conn.cursor()

        try:
            total = self.calcul_duree_totale()
            depassement = self.calcul_depassement()

            # Vérification si données déja existantes
            cursor.execute("SELECT COUNT(*) FROM TEMPS_TRAVAIL_JOURNALIER WHERE DATE = %s AND id_EMPLOYES = %s",
                           (self.date, self.id_employe))

            exists = cursor.fetchone()[0] > 0

            if not exists:  # Pas de données existantes détectées : insertion des données dans la database
                cursor.execute("""
                               INSERT INTO TEMPS_TRAVAIL_JOURNALIER (date, temps_travail, depassement, id_EMPLOYES)
                               VALUES (%s, %s, %s, %s)
                               """, (
                                   self.date,
                                   timedelta_to_time_str(total),
                                   timedelta_to_time_str(depassement),
                                   self.id_employe
                                ))

                # Affichage des données enregistrées
                print(f"Employé {self.id_employe} | Date : {self.date}")
                print(f"  - Temps travaillé : {round(total.total_seconds() / 3600, 2)} h")
                print(f"  - Dépassement : {round(depassement.total_seconds() / 3600, 2)} h")
                succes(f"Enregistrement effectué avec succès.\n")

            else:
                self.update(conn)

            conn.commit()

        finally:
            cursor.close()

    # Mettre à jour si des données déja présentes
    def update(self, conn):
        # Connexion à la base de données
        if not conn.is_connected():
            conn.reconnect()

        cursor = conn.cursor()
        try:
            total = self.calcul_duree_totale()
            depassement = self.calcul_depassement()

            # Mise à jour des données
            cursor.execute("""
                           UPDATE TEMPS_TRAVAIL_JOURNALIER
                           SET temps_travail = %s, depassement   = %s
                           WHERE DATE = %s AND id_EMPLOYES = %s
                           """, (
                               timedelta_to_time_str(total),
                               timedelta_to_time_str(depassement),
                               self.date,
                               self.id_employe
                            ))

            # Affichage des données mises à jour
            print(f"Mise à jour du travail journalier pour l'employé {self.id_employe} le {self.date}")
            print(f"  - Temps travaillé : {round(total.total_seconds() / 3600, 2)} h")
            print(f"  - Dépassement : {round(depassement.total_seconds() / 3600, 2)} h")
            succes(f"Mise à jour effectuée avec succès.\n")

            conn.commit()

        finally:
            cursor.close()

    # Traite les pointages + application des corrections
    def traiter_pointage(self, pointage):
        if pointage.id_horodatage_corrige:
            # # Enregistrement pointage corrigé dans le dictionnaire correction, remplaçant pointage original
            self.correction[pointage.id_horodatage_corrige] = pointage.horodatage
        else: # Si pas de pointage original existant : ajout direct du pointage corrigé
            self.pointages.append(pointage)

    # Calcul de la durée totale de travail en associant les entrées et sorties par paires
    def calcul_duree_totale(self):
        entrees = []
        sorties = []

        # Application des corrections aux pointages existants
        for p in self.pointages:
            horo = self.correction.get(p.id, p.horodatage)

            if 'entrée' in p.type_pointage:
                entrees.append(horo)
            elif 'sortie' in p.type_pointage:
                sorties.append(horo)

        # Ajout des corrections orphelines (ex : sortie corrigée sans sortie originale)
        for id_corrige, horo_corrige in self.correction.items():
            if not any(p.id == id_corrige for p in self.pointages):
                # Si ID corrigé n'existe pas = sortie oubliée
                sorties.append(horo_corrige)

        # Triage des horodatages
        entrees.sort()
        sorties.sort()

        # # Calcul de la durée totale en associant chaque entrée à une sortie
        total = timedelta()
        for entree, sortie in zip(entrees, sorties):
            if sortie > entree:
                total += sortie - entree

        return total

    # Calcul du dépassement
    def calcul_depassement(self):
        total = self.calcul_duree_totale()
        if total > self.seuil_journalier:
            return total - self.seuil_journalier
        else:
            return timedelta(0)