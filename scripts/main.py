#!/usr/bin/env python

# Imports
from fonctions_menu import menu_principal, menu_enregistrement_employe, menu_enregistrement_badge, menu_test_badge, menu_assignation_badge, menu_pointage
from fonctions_menu import menu_traitement
from fonctions_menu import menu_rapport_horaire
from fonctions_texte import alert

# Fonction principale
def main():
    selection = 7

    while selection != 0:
        # Affichage du menu principal
        menu_principal()

        try:
            selection = int(input("Choisir un menu (0-7): "))
            if selection not in range(0, 8):
                print("Entrer un nombre entre 0 et 7.")
                continue

        except ValueError:
            alert("Entrée invalide. Entrer un nombre entre 0 et 7.")
            continue

        match selection:
            case 1:
                menu_test_badge()
            case 2:
                menu_enregistrement_badge()
            case 3:
                menu_assignation_badge()
            case 4:
                menu_enregistrement_employe()
            case 5:
                menu_pointage()
            case 6:
                menu_traitement()
            case 7:
                menu_rapport_horaire()
            case 0:
                print("Au revoir")

if __name__ == "__main__":
    main()