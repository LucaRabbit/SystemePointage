# Imports
from fonctions_conn import get_connection
from fonctions_texte import saisie_texte_valide, retire_accents, warning, succes, alert


# Definition de la classe Badge
class Badge:
    def __init__(self, uid_str, id_badge=None, id_employes=None):
        self.id = id_badge              # Identifiant du badge
        self.uid = uid_str              # UID du badge
        self.id_employes = id_employes  # Identifiant de l'employé

    def save(self):
        # Connexion à la base de données
        conn = get_connection()
        cursor = conn.cursor()

        try:
            # Récuperation de l'id du badge
            cursor.execute("SELECT id FROM BADGES WHERE uid_badge = %s", (self.uid,))

            badge_result = cursor.fetchone()

            # Vérification si le badge existe déjà dans la base de données
            if badge_result: # Badge déja enregistré
                alert("Badge " + self.uid + " est déja enregistré.")
                uid_str = self.uid
                return uid_str

            else:
                # Confirmation de l'enregistrement du badge
                while True:
                    confirmation = input(f"Enregistrer le badge {self.uid} ? [Y/N] : ").strip().lower()

                    if confirmation == "y": #Enregistrement du badge
                        cursor.execute("INSERT INTO BADGES (uid_badge) VALUES (%s)", (self.uid,))

                        conn.commit()

                        succes("Badge " + self.uid + " enregistré avec succès.")

                        uid_str = self.uid

                        return uid_str

                    elif confirmation == "n": # Abandon de l'enregistrement
                        warning("Badge " + self.uid + " non enregistré.")
                        break

                    else:
                        alert("Entrée invalide. Veuillez entrer Y ou N.")

        except KeyboardInterrupt:
            alert("Interruption de l'enregistrement du badge.")
            return None

        finally:
            cursor.close()
            conn.close()

    def assign_badge(self):
        # Connexion à la base de données
        conn = get_connection()
        cursor = conn.cursor(dictionary=True, buffered=True)

        try:
            # Récuperation des données de l'employé associé au badge
            cursor.execute("""
                           SELECT E.nom, E.prenom 
                           FROM BADGES B JOIN EMPLOYES E ON B.id_EMPLOYES = E.id 
                           WHERE B.uid_badge = %s AND B.id_EMPLOYES IS NOT NULL
                           """, (self.uid,))

            badge_result = cursor.fetchone()

            # Vérification si le badge est déjà assigné
            if badge_result is not None:
                nom = badge_result['nom']
                prenom = badge_result['prenom']
                alert(f"Ce badge est déjà assigné à l'employé {nom} {prenom}.")
                return

            try:
                while True: # Boucle d'assignation
                    # Saisie de l'utilisateur avec vérification inputs valides
                    nom_input = saisie_texte_valide("Entrez le nom de l'employé : ", lambda x: x.upper())
                    prenom_input = saisie_texte_valide("Entrez le prénom de l'employé : ", lambda x: x.lower().title())

                    # Suppression des accents
                    nom = retire_accents(nom_input)
                    prenom = retire_accents(prenom_input)

                    # Récuperation des données de l'employé
                    cursor.execute("SELECT EMPLOYES.id FROM EMPLOYES WHERE nom = %s AND prenom = %s", (nom, prenom))

                    employe_result = cursor.fetchone()

                    # Vérification de l'existence de l'employé
                    if not employe_result:  # Aucun employé correspondant trouvé dans la base de données
                        alert(f"Aucun employé nommé {nom} {prenom} trouvé.")
                        continue # Relance la saisie

                    else: # Employé trouvé
                        employe_id = employe_result["id"]

                    # Confirmation de l'assignation
                    while True:
                        confirmation = input(f"Assigner le badge {self.uid} à l'employé {nom} {prenom} ? [Y/N] ").strip().lower()
                        if confirmation == "y":
                            cursor.execute("UPDATE BADGES SET id_EMPLOYES = %s WHERE uid_badge = %s", (employe_id, self.uid,))
                            conn.commit()
                            succes(f"Badge assigné à l'employé {nom} {prenom} avec succès.")
                            return # Sortie de la fonction

                        elif confirmation == "n":
                            warning("Abandon de l'assignation.")
                            warning("Sélectionner un autre employé.")
                            break # Relance la boucle externe

                        else:
                            alert("Entrée invalide. Veuillez entrer Y ou N.")

            except KeyboardInterrupt:
                alert("Interruption de l'enregistrement du badge.")
                return

        finally:
            cursor.close()
            conn.close()

    def identification_badge(self):
        # Connexion à la base de données
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            # Récuperation des données du badge
            cursor.execute("SELECT BADGES.id FROM BADGES WHERE uid_badge = %s", (self.uid,))

            badge_result = cursor.fetchone()

            # Vérification si le badge existe dans la base de données
            if not badge_result:
                alert("Badge " + self.uid + " non-reconnu.")
                return None

            else:
                # Récuperation des données de l'employé assigné au badge
                cursor.execute("""
                               SELECT EMPLOYES.id, nom, prenom 
                               FROM EMPLOYES JOIN BADGES ON EMPLOYES.id = BADGES.id_EMPLOYES 
                               WHERE uid_badge = %s
                               """, (self.uid,))

                employe_result = cursor.fetchone()

                # Vérification si le badge est assigné à un employé
                if not employe_result:
                    alert("Ce badge n'a pas d'assignation")
                    return None
                else:
                    print(f"Badge assigné à : {employe_result['nom']} {employe_result['prenom']}")
                    return employe_result['id']

        finally:
            cursor.close()
            conn.close()