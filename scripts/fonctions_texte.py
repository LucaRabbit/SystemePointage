# Imports
import re
import unicodedata
from datetime import datetime
from colorama import Fore, Style, init
init(autoreset=True) # Réinitialisation pour ne pas rester dans le style après affichage

# Fonction pour traiter les accents dans les inputs
def retire_accents(texte):
    return ''.join(
        c for c in unicodedata.normalize('NFD', texte)
        if unicodedata.category(c) != 'Mn'
    )

# Fonction qui vérifie que l'input ne contient que des entrées valides (uniquement des lettres, des espaces, des apostrophes ou tirets)
def saisie_texte_valide(message, transformateur):
    def est_valide(result):
        return re.fullmatch(r"[A-Za-zÀ-ÖØ-öø-ÿ' -]+", result) is not None

    while True:
        texte = input(message).strip()
        texte = transformateur(texte)
        if est_valide(texte):
            return texte
        alert("La saisie contient des caractères non valides. Réessayer.")

def saisie_date_valide(message):
    while True:
        date_input = input(message).strip()
        try:
            date_obj = datetime.strptime(date_input, "%Y-%m-%d").date()
            return date_obj
        except ValueError:
            alert("Format de date invalide. Utiliser AAAA-MM-JJ (ex: 2025-10-30).")

# Fonction qui convertit un timedelta en format TIME pour insertion dans la database
def timedelta_to_time_str(td):
    total_seconds = int(td.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

def titre(text):
    print("=" * 40)
    print(Style.BRIGHT + f"{text:^40}")
    print("=" * 40)

def succes(text):
    print(Fore.GREEN + f"{text}")

def warning(text):
    print(Fore.YELLOW + f"{text}")

def alert(text):
    print(Fore.RED + f"{text}")

def retour(text):
    print("-")