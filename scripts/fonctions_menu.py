# Imports
from fonctions_util import enregistrement_employe, enregistrement_badge, assignation_badge, traitement_manuel, pointage_automatique, test_badge, generate_rapport_employe
from fonctions_texte import titre, alert
from fonctions_consult import afficher_table, afficher_assign

# Fonction pour afficher le menu principal
def menu_principal():
    titre("Bienvenue dans le menu principal")
    print("1. Test Badge")
    print("2. Menu Enregistrement Badge")
    print("3. Menu Assignation Badge")
    print("4. Menu Enregistrement Employé")
    print("5. Menu Pointage")
    print("6. Menu Traitement")
    print("7. Rapport Horaire")
    print("0. Quitter")

# Menu : test badge
def menu_test_badge():
    titre("Test badge")
    test_badge()

# Menu : enregistrement badge
def menu_enregistrement_badge():
    selection = 2

    while selection != 0:
        # Affichage du menu
        titre("Menu Enregistrement Badge")
        print("1. Enregistrer un badge")
        print("2. Consulter les badges enregistrés")
        print("0. Retour au menu principal")

        try:
            selection = int(input("Choisir un menu (0-2): "))
            if selection not in range(0, 3):
                print("Entrer un nombre entre 0 et 2.")
                continue

        except ValueError:
            alert("Entrée invalide. Entrer un nombre entre 0 et 2.")
            continue

        match selection:
            case 1:
                titre("1. Enregistrer un badge")
                enregistrement_badge()
            case 2:
                titre("2. Consultation des badges enregistrés")
                afficher_table("BADGES")
            case 0:
                print("Retour au menu principal")


# Menu : Assignation badge
def menu_assignation_badge():
    selection = 2

    while selection != 0:
        # Affichage du menu
        titre("Menu Assignation")
        print("1. Assigner un badge")
        print("2. Consulter les assignations")
        print("0. Retour au menu principal")

        try:
            selection = int(input("Choisir un menu (0-2): "))
            if selection not in range(0, 3):
                print("Entrer un nombre entre 0 et 2.")
                continue

        except ValueError:
            alert("Entrée invalide. Entrer un nombre entre 0 et 2.")
            continue

        match selection:
            case 1:
                titre("1. Assigner un badge")
                assignation_badge()
            case 2:
                titre("2. Consultation des assignations")
                afficher_assign()
            case 0:
                print("Retour au menu principal")

# Menu : enregistrement employé
def menu_enregistrement_employe():
    selection = 2

    while selection != 0:
        # Affichage du menu
        titre("Menu Enregistrement Employe")
        print("1. Enregistrer un employé")
        print("2. Consulter les employés enregistrés")
        print("0. Retour au menu principal")

        try:
            selection = int(input("Choisir un menu (0-2): "))
            if selection not in range(0, 3):
                print("Entrer un nombre entre 0 et 2.")
                continue

        except ValueError:
            alert("Entrée invalide. Entrer un nombre entre 0 et 2.")
            continue

        match selection:
            case 1:
                titre("1. Enregistrer un employé")
                enregistrement_employe()
            case 2:
                titre("2. Consultation des employés enregistrés")
                afficher_table("EMPLOYES")
            case 0:
                print("Retour au menu principal")

# Menu : pointage
def menu_pointage():
    selection = 2

    while selection != 0:
        # Affichage du menu
        titre("Menu Pointage")
        print("1. Lancer le mode de pointage automatique")
        print("2. Consulter les pointages enregistrés")
        print("0. Retour au menu principal")

        try:
            selection = int(input("Choisir un menu (0-2): "))
            if selection not in range(0, 3):
                print("Entrer un nombre entre 0 et 2.")
                continue

        except ValueError:
            alert("Entrée invalide. Entrer un nombre entre 0 et 2.")
            continue

        match selection:
            case 1:
                titre("1. Mode Pointage Automatique")
                pointage_automatique()
            case 2:
                titre("2. Consultation des pointages enregistrés")
                afficher_table("POINTAGES")
            case 0:
                print("Retour au menu principal")

# Menu : traitement temps de travail journalier
def menu_traitement():
    selection = 2

    while selection != 0:
        # Affichage du menu
        titre("Menu Traitement")
        print("1. Traiter manuellement le temps de travail journalier")
        print("2. Consulter les temps de travail journaliers enregistrés")
        print("0. Retour au menu principal")

        try:
            selection = int(input("Choisir un menu (0-2): "))
            if selection not in range(0, 3):
                print("Entrer un nombre entre 0 et 2.")
                continue

        except ValueError:
            alert("Entrée invalide. Entrer un nombre entre 0 et 2.")
            continue

        match selection:
            case 1:
                titre("1. Traitement Manuel")
                traitement_manuel()
            case 2:
                titre("2. Consultation des pointages enregistrés")
                afficher_table("TEMPS_TRAVAIL_JOURNALIER")
            case 0:
                print("Retour au menu principal")

# Menu : rapport horaire
def menu_rapport_horaire():
    titre("Rapport horaire")
    generate_rapport_employe()