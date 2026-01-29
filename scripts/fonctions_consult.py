# Imports
from fonctions_conn import get_connection
from prettytable import PrettyTable

# Fonction pour afficher le contenu d'une table de la base de données
def afficher_table(nom_table):
    # Connexion à la base de données
    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Récuperation des données de la table
        cursor.execute(f"SELECT * FROM {nom_table}")

        colonnes = [desc[0] for desc in cursor.description]
        lignes = cursor.fetchall()

        table = PrettyTable()
        table.field_names = colonnes

        for ligne in lignes:
            table.add_row(ligne)

        # Affichage de la table
        print(f"\nContenu de la table {nom_table} :")
        print(table)

    except KeyboardInterrupt:
        print("Retour au menu.")

    finally:
        cursor.close()
        conn.close()

# Fonction pour afficher les assignations badges
def afficher_assign():
    # Connexion à la base de données
    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Récuperation des données d'assignation
        cursor.execute(f"SELECT B.uid_badge, E.nom, E.prenom FROM BADGES B LEFT JOIN EMPLOYES E ON B.id_EMPLOYES = E.id;")

        colonnes = [desc[0] for desc in cursor.description]
        lignes = cursor.fetchall()

        table = PrettyTable()
        table.field_names = colonnes

        for ligne in lignes:
            table.add_row(ligne)

        # Affichage des assignations
        print(f"\n Badges enregistrés et leur assignations : ")
        print(table)

    except KeyboardInterrupt:
        print("Retour au menu.")

    finally:
        cursor.close()
        conn.close()