# Imports
import mysql.connector

# Fonction pour se connecter à la base de données
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="mysql",
        database="systeme_pointage"
    )