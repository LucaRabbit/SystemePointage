# Imports
from fonctions_conn import get_connection
from datetime import datetime
from fonctions_texte import warning, alert

# Definition de la classe Pointage
class Pointage:
    def __init__(self, date, type_pointage, horodatage, id_employes, correction=False, id_horodatage_corrige=None, id_pointage=None):
        self.id = id_pointage
        self.date = date
        self.type_pointage = type_pointage
        self.horodatage = horodatage
        self.id_employes = id_employes
        self.correction = correction
        self.id_horodatage_corrige = id_horodatage_corrige

    def save(self):
        # Connexion à la base de données
        conn = get_connection()
        cursor = conn.cursor()
        try:
            # Enregistrement du pointage
            cursor.execute("""
                           INSERT INTO POINTAGES (date, type_pointage, horodatage, id_EMPLOYES, correction, id_horodatage_corrige) 
                           VALUES (%s, %s, %s, %s, %s, %s)
                           """, (
                                self.date,
                                self.type_pointage,
                                self.horodatage,
                                self.id_employes,
                                self.correction,
                                self.id_horodatage_corrige
                            ))

            self.id = cursor.lastrowid

            conn.commit()

        finally:
            cursor.close()
            conn.close()

    @classmethod
    def get_dernier_pointage(cls, id_employes, date):
        # Connexion à la base de données
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            # Récuperation du dernier pointage de l'employé
            cursor.execute("""
                           SELECT * 
                           FROM POINTAGES 
                           WHERE id_EMPLOYES = %s AND DATE = %s 
                           ORDER BY horodatage DESC LIMIT 1
                           """, (id_employes, date))

            result = cursor.fetchone()

            if result:
                return cls(
                    date=result["date"],
                    type_pointage=result["type_pointage"],
                    horodatage=result["horodatage"],
                    id_employes=result["id_EMPLOYES"],
                    correction=result["correction"],
                    id_horodatage_corrige=result["id_horodatage_corrige"]
                )
            return None

        finally:
            cursor.close()
            conn.close()

    @classmethod
    def correction_sortie_automatique(cls, id_employes, date_travail, heure_estimee=None):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            # Récupération de la dernière entrée à la date donnée
            cursor.execute("""
                           SELECT horodatage
                           FROM POINTAGES
                           WHERE id_EMPLOYES = %s
                             AND DATE = %s
                             AND type_pointage IN ('entrée'
                               , 'entrée corrigée')
                           ORDER BY horodatage DESC LIMIT 1
                           """, (id_employes, date_travail))

            derniere_entree = cursor.fetchone()

            # Vérification de l'entrée à la date donnée
            if not derniere_entree:
                alert(f"Aucune entrée trouvée pour le {date_travail}.")
                return None

            # Récuperation de la dernière sortie à la date donnée
            cursor.execute("""
                           SELECT horodatage
                           FROM POINTAGES
                           WHERE id_EMPLOYES = %s AND DATE = %s AND type_pointage IN ('sortie', 'sortie corrigée')
                           ORDER BY horodatage DESC LIMIT 1
                           """, (id_employes, date_travail))

            derniere_sortie = cursor.fetchone()

            # Vérification de la sortie à la date donnée
            # Si une sortie existe après l'entrée -> ne rien faire
            if derniere_sortie and derniere_sortie["horodatage"] > derniere_entree["horodatage"]:
                return None

            # Création de la sortie corrigée
            if heure_estimee is None:
                heure_estimee = datetime.combine(date_travail, datetime.strptime("17:00:00", "%H:%M:%S").time())

            pointage_corrige = cls(
                date=date_travail,
                type_pointage="sortie corrigée",
                horodatage=heure_estimee,
                id_employes=id_employes,
                correction=True
            )
            pointage_corrige.save()

            warning(f"Pas de pointage sortie détecté à la fin du {date_travail}")
            warning(f"Sortie corrigée automatiquement pour le {date_travail} à {heure_estimee.strftime('%H:%M')}")
            return pointage_corrige

        finally:
            cursor.close()
            conn.close()


    @classmethod
    def corriger_sorties_manquantes(cls, date_travail):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                           SELECT DISTINCT id_EMPLOYES
                           FROM POINTAGES
                           WHERE DATE = %s AND type_pointage IN ('entrée', 'entrée corrigée')
                           """, (date_travail,))
            employes_du_jour = cursor.fetchall()
            for emp in employes_du_jour:
                cls.correction_sortie_automatique(emp["id_EMPLOYES"], date_travail)
        finally:
            cursor.close()
            conn.close()

    def get_type_pointage_suivant(self):
            if self.type_pointage in ("entrée", "entrée corrigée"):
                return "sortie"

            else:
                return "entrée"

    def is_pause_ecourte(self, horodatage_actuel, pause_min):
        if self.type_pointage != "sortie":
            return None

        ecart = horodatage_actuel - self.horodatage

        if ecart < pause_min:
            return ecart

        else:
            return None