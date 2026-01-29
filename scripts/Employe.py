# Imports
from fonctions_conn import get_connection
from fonctions_texte import warning, succes
from fonctions_texte import alert


# Définition de la classe Employe
class Employe:
    def __init__(self,nom ,prenom, id=None):
        self.id = id
        self.nom = nom
        self.prenom = prenom

    def save(self):
        if self.is_exist():
            alert(f"L'employé {self.nom} {self.prenom} existe déjà.")

        try:
            while True:
                confirmation = input(f"Enregistrer l'employé {self.nom} {self.prenom} ? [Y/N] : ").strip().lower()

                if confirmation == "y":
                    # Connexion à la base de données
                    conn = get_connection()
                    cursor = conn.cursor()

                    try:
                        # Enregistrement de l'employé
                        cursor.execute("INSERT INTO EMPLOYES (nom, prenom) VALUES (%s, %s)", (self.nom,self.prenom))

                        conn.commit()

                        succes(f"Employé {self.nom} {self.prenom} enregistré avec succes.")

                    finally:
                        cursor.close()
                        conn.close()

                    break  # Sortie après l'insertion

                elif confirmation == "n":
                    warning(f"Employé {self.nom} {self.prenom} non enregistré.")
                    break
                else:
                    alert("Entrée invalide. Veuillez entrer Y ou N.")

        except KeyboardInterrupt:
            alert("Interruption de l'enregistrement de l'employé.")
            return None

    def is_exist(self):
        # Connexion à la base de données
        conn = get_connection()
        cursor = conn.cursor()

        try:
            # Récupération de l'id de l'employé qui a pointé
            cursor.execute("SELECT id FROM EMPLOYES WHERE nom = %s AND prenom = %s", (self.nom,self.prenom))

            result = cursor.fetchone()

            # Vérification si l'employé existe déjà dans la base de données
            if result:  # Employé existant
                self.id = result[0]
                return self.id

            return None

        finally:
            cursor.close()
            conn.close()