# Imports
import time
from RFIDReader import RFIDReader
from prettytable import PrettyTable
from datetime import datetime, timedelta
from Badge import Badge
from Employe import Employe
from Pointage import Pointage
from fonctions_texte import saisie_texte_valide, retire_accents, saisie_date_valide, titre, succes, warning, alert
from fonctions_conn import get_connection
from ReglesPlanning import ReglesPlanning
from CalculTempsTravail import CalculTempsTravail

# Fonction : détection d'un badge
def test_badge():
    reader = RFIDReader()

    try:
        print("Approcher une carte ou badge RFID...")
        while True:
            uid = reader.detect_badge()
            if uid:
                succes(f"Badge détecté : {uid}")
                print("Badge suivant (Ctrl+C pour quitter)...")
                time.sleep(1)

    except KeyboardInterrupt:
        alert("Interruption du pointage automatique.")
        alert("Retour au menu principal.")
        reader.cleanup()
        return None

# Fonction : enregistrement badge
def enregistrement_badge():
    reader = RFIDReader()
    confirmation = "y"

    try:
        while confirmation == "y":
            print("Approcher une carte ou badge RFID...")
            uid_str = None

            while not uid_str:
                uid_str = reader.detect_badge()
                time.sleep(0.5)

            succes(f"Badge détecté: {uid_str}")

            badge1 = Badge(uid_str)
            badge1.save()

            # Confirmation de poursuite de la boucle
            while True:
                confirmation = input("Enregistrer un autre badge ? [Y/N] : ").strip().lower()
                if confirmation in ("y", "n"):
                    break

                alert("Entrée invalide. Veuillez entrer Y ou N.")

        alert("Arrêt du mode enregistrement badge.")
        alert("Retour au menu.")

    except KeyboardInterrupt:
        alert("Interruption du mode enregistrement badge.")
        alert("Retour au menu.")
        return None

    finally:
        reader.cleanup()

# Fonction : assignation badge
def assignation_badge():
    reader = RFIDReader()
    confirmation = "y"

    try:
        while confirmation == "y":
            print("Approcher une carte ou badge RFID...")
            uid_str = None

            # En attente de la détection d'un badge
            while not uid_str:
                uid_str = reader.detect_badge()
                time.sleep(0.5)

            succes(f"Badge détecté: {uid_str}")

            # Connexion a la base de données
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)

            try:
                # Vérification si le badge existe dans la base de données
                cursor.execute("SELECT BADGES.id FROM BADGES WHERE uid_badge = %s", (uid_str,))

                badge_result = cursor.fetchone()

                if badge_result: # Badge existant
                    # Assignation
                    badge1 = Badge(uid_str)
                    badge1.assign_badge()
                else:
                    alert(f"Badge {uid_str} non-enregistré dans la base de données.")

                #Boucle de confirmation
                while True:
                    confirmation = input("Traiter un autre badge ? [Y/N] : ").strip().lower()
                    if confirmation in ("y", "n"):
                        break
                    else:
                        alert("Entrée invalide. Veuillez entrer Y ou N.")

            finally:
                cursor.close()
                conn.close()

            alert("Arrêt du mode assignation badge.")
            alert("Retour au menu.")

    except KeyboardInterrupt:
        alert("Interruption du mode assignation.")
        alert("Retour au menu.")
        return None

    finally:
        reader.cleanup()

def enregistrement_employe():
    confirmation = "y"

    try:
        while confirmation == "y":
            # Saisie de l'utilisateur avec vérification inputs valides
            nom_input = saisie_texte_valide("Entrez le nom de l'employé : ", lambda x: x.upper())
            prenom_input = saisie_texte_valide("Entrez le prénom de l'employé : ", lambda x: x.lower().title())

            # Suppression des accents
            nom = retire_accents(nom_input)
            prenom = retire_accents(prenom_input)

            # Creation de l'employé et enregistrement
            employe1 = Employe(nom, prenom)
            employe1.save()

            # Boucle de confirmation
            while True:
                confirmation = input("Enregistrer un autre employé ? [Y/N] : ").strip().lower()
                if confirmation in ("y", "n"):
                    break
                else:
                    alert("Entrée invalide. Veuillez entrer Y ou N.")

        alert("Arrêt du mode enregistrement employé.")
        alert("Retour au menu.")

    except KeyboardInterrupt:
        alert("Interruption du mode enregistrement employé.")
        alert("Retour au menu principal.")
        return None

def pointage_automatique():
    try:
        print(f"{'Mode pointage automatique activé.':^40}")

        while True:
            id_employes = init_pointage()
            if id_employes is None:
                print("Retour au menu.")
                break

            # Enregistrement du pointage
            enregistrement_pointage(id_employes)
            time.sleep(2)

    except KeyboardInterrupt:
        alert("Interruption du mode pointage automatique.")
        return None

def init_pointage():
    reader = RFIDReader()
    try:
        print("Approcher une carte ou badge RFID (Ctrl+C pour quitter) ...")

        while True:
            uid_str = reader.detect_badge()
            if uid_str:
                succes(f"Badge détecté: {uid_str}")
                badge = Badge(uid_str)
                id_employes = badge.identification_badge()
                if id_employes:
                    return id_employes
                else:
                    alert("Pointage refusé.")
                    print("Approcher une carte ou badge RFID (Ctrl+C pour quitter) ...")
            else:
                pass

            time.sleep(2)

    except KeyboardInterrupt:
        alert("Interruption du pointage automatique.")
        return None

    finally:
        reader.cleanup()


def type_pointage(id_employes):
    # Connexion à la base de données
    conn = get_connection()
    cursor = conn.cursor()

    try:
        date_actuelle = datetime.now().date()

        # Selection du dernier horodatage effectué par l'employé à cette date
        cursor.execute("SELECT type_pointage FROM POINTAGES WHERE id_EMPLOYES = %s AND date = %s ORDER BY horodatage DESC LIMIT 1",
                       (id_employes,date_actuelle))

        type_result = cursor.fetchone()

        # Vérification si pointage trouvé
        if type_result is None:
            return "entrée"

        type_pointage_val = type_result[0]

        # Pointage trouvé
        return "sortie" if type_pointage_val in ("entrée", "entrée corrigée") else "entrée"

    finally:
        cursor.close()
        conn.close()

def enregistrement_pointage(id_employes):
    horodatage = datetime.now()
    date = horodatage.date()

    # Connexion a la base de données
    conn = get_connection()

    # Récuperation des règles de planning
    try:
        regle = ReglesPlanning.load_from_db(conn)
        # Sélection de la règle de pause obligatoire
        pause_min = regle.pause_obligatoire

        # Récupération du dernier pointage de l'employé
        dernier_pointage = Pointage.get_dernier_pointage(id_employes, date)

        # Détermination du type de pointage à insérer
        if dernier_pointage:  # Pointage(s) détecté(s) à cette date
            type_pointage_val = dernier_pointage.get_type_pointage_suivant()  # Récuperation du type de pointage suivant
        else:  # Pas de pointage détecté à cette date
            type_pointage_val = "entrée"

        # Enregistrement du pointage réel
        horodatage_reel = Pointage(date, type_pointage_val, horodatage, id_employes)
        horodatage_reel.save()

        # Vérification si correction nécessaire
        if dernier_pointage and dernier_pointage.is_pause_ecourte(horodatage, pause_min) and type_pointage_val == "entrée":
            pause = dernier_pointage.is_pause_ecourte(horodatage, pause_min)
            warning(f"Pause trop courte : {pause} minutes.")
            warning(f"Correction automatique à +{pause_min} minutes.")

            # Correction de l'horodatage
            horodatage_corrige = dernier_pointage.horodatage + pause_min

            # Enregistrement de l'horodatage corrigé
            pointage_corrige = Pointage(
                date=horodatage_corrige.date(),
                type_pointage="entrée corrigée",
                horodatage=horodatage_corrige,
                id_employes=id_employes,
                correction=True,
                id_horodatage_corrige=horodatage_reel.id
            )

            pointage_corrige.save()

            # Message d'enregistrement si correction
            succes(f"Pointage {type_pointage_val} à {horodatage_corrige.strftime('%H:%M:%S')} enregistré avec succès.")
            return

        # Message d'enregistrement si pas de correction
        succes(f"Pointage {type_pointage_val} à {horodatage.strftime('%H:%M:%S')} enregistré avec succès.")

    finally:
        conn.close()

def traitement_manuel():
    try:
        while True:
            while True:
                # Saisie des dates de début et de fin
                date_debut = saisie_date_valide("Entrer la date de début (format AAAA-MM-JJ): ")
                date_fin = saisie_date_valide("Entrer la date de fin (format AAAA-MM-JJ): ")

                # Vérification de l'ordre chronologique
                if date_fin < date_debut:
                    alert("La date de fin doit être postérieure ou égale à la date de début. Réessayer.")
                    continue

                break # Dates valides, sortie de la boucle

            date_actuelle = date_debut

            # Traitement de chaque jour dans la période
            while date_actuelle <= date_fin:
                print(f"Traitement du {date_actuelle}")

                # Correction des sorties manquantes
                Pointage.corriger_sorties_manquantes(date_actuelle)

                # Calcul du temps de travail
                calculateur = CalculTempsTravail()
                calculateur.get_pointages(date_actuelle)
                calculateur.save()

                date_actuelle += timedelta(days=1)

            # Boucle de confirmation pour une autre période
            while True:
                confirmation = input("Traiter une autre période ? [Y/N] : ").strip().lower()
                if confirmation in ("y", "n"):
                    break
                else:
                    alert("Entrée invalide. Veuillez entrer Y ou N.")

            if confirmation == "n":
                alert("Fin du traitement manuel.")
                alert("Retour au menu.")
                break

    except KeyboardInterrupt:
        alert("Interruption du traitement manuel.")
        alert("Retour au menu.")
        return None

def generate_rapport_employe():
    confirmation = "y"
    try:
        while confirmation == "y":
            employe_id = None

            while employe_id is None: # Boucle de saisie de l'utilisateur avec vérification inputs valides
                nom_input = saisie_texte_valide("Entrez le nom de l'employé : ", lambda x: x.upper())
                prenom_input = saisie_texte_valide("Entrez le prénom de l'employé : ", lambda x: x.lower().title())

                # Suppression des accents
                nom = retire_accents(nom_input)
                prenom = retire_accents(prenom_input)

                # Création de l'objet employé et vérification
                employe1 = Employe(nom, prenom)
                employe_id = employe1.is_exist()

                if not employe_id:
                    # Boucle de confirmation
                    while True:
                        alert(f"Employé {nom} {prenom} n'existe pas.")
                        confirmation = input("Réessayer ? [Y/N] : ").strip().lower()
                        if confirmation in ["y", "n"]:
                            break

                        alert("Entrée invalide. Veuillez entrer Y ou N.")

                    if confirmation != "y":
                        alert("Fin du mode génération de rapport.")
                        alert("Retour au menu principal.")
                        return None # Sortie de la fonction
                    else:
                        employe_id = None  # Réinitialisation pour relancer la saisie

            while True:
                # Saisie des dates de début et de fin
                date_debut = saisie_date_valide("Entrer la date de début (format AAAA-MM-JJ): ")
                date_fin = saisie_date_valide("Entrer la date de fin (format AAAA-MM-JJ): ")

                # Vérification de l'ordre chronologique
                if date_fin < date_debut:
                    alert("La date de fin doit être postérieure ou égale à la date de début. Réessayer.")
                    continue

                break  # Dates valides, sortie de la boucle

            # Affichage des données saisies
            print(f"\nEmployé : {nom} {prenom}")
            print(f"Période validée : du {date_debut} au {date_fin}")

            # Connexion a la base de données
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)

            # Récuperation
            try:
                cursor.execute("""
                               SELECT ttj.date, ttj.id_EMPLOYES, e.nom, e.prenom, ttj.temps_travail, ttj.depassement 
                               FROM TEMPS_TRAVAIL_JOURNALIER ttj JOIN EMPLOYES e ON ttj.id_EMPLOYES = %s AND ttj.id_EMPLOYES = e.id 
                               WHERE ttj.date BETWEEN %s AND %s 
                               ORDER BY ttj.date, ttj.id_EMPLOYES
                               """, (employe_id, date_debut, date_fin))

                rows = cursor.fetchall()

                table = PrettyTable()
                table.field_names = ["Date", "Id Employé", "NOM", "Prénom", "Temps travaillé", "Dépassement"]

                for row in rows:
                    table.add_row([
                        row["date"].strftime("%Y-%m-%d"),
                        row["id_EMPLOYES"],
                        str(row["nom"]),
                        str(row["prenom"]),
                        str(row["temps_travail"]),
                        str(row["depassement"])
                    ])

                # Affichage du rapport
                print(f"\n Rapport horaire de l'employé {nom} {prenom} : ")
                print(table)

                # Confirmation de poursuite de la boucle
                while True:
                    confirmation = input("Générer un autre rapport ? [Y/N] : ").strip().lower()
                    if confirmation in ["y", "n"]:
                        break
                    else:
                        alert("Entrée invalide. Veuillez entrer Y ou N.")

            finally:
                cursor.close()
                conn.close()

        alert("Fin du mode génération de rapport.")
        alert("Retour au menu principal.")

    except KeyboardInterrupt:
        alert("Interruption de la generation de rapport.")
        alert("Retour au menu principal.")
        return None