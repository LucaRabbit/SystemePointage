1. 	Description du projet
Ce projet met en place un système de pointage permettant aux employés d’une entreprise de badger leurs entrées et sorties via un lecteur RFID connecté à un Raspberry Pi 3B+.
Le service RH peut ensuite consulter les temps de présence et générer un état mensuel pour préparer les fiches de paie.
Le système gère :
• 	l’identification des employés via un badge RFID unique,
• 	la détection automatique entrée/sortie,
• 	les règles de planning (pause midi, durée journalière),
• 	la génération de rapports détaillés sur une période donnée.

2. 	Fonctionnalités principales
• 	Badge unique par employé.
• 	Détection automatique du type de pointage selon le dernier enregistrement.
• 	Gestion des cas de pointage : entrée matin, sortie midi, entrée après-midi, sortie soir.
• 	Rapport d’un salarié sur une plage de dates avec :
• 	temps travaillé par jour,
• 	total sur la période,
• 	heures supplémentaires éventuelles.
• 	Règles de planning :
• 	pause midi minimale de 1 heure (compensation automatique),
• 	durée journalière attendue de 7 heures,
• 	dépassements stockés dans un compteur d’heures supplémentaires.

3. 	Technologies utilisées
Matériel :
• 	Raspberry Pi 3B+ (OS Debian)
• 	Lecteur RFID
Logiciel :
• 	Python (programmation orientée objet)
• 	MariaDB
• 	Script SQL : projet/sql/queries.txt

4. 	Structure du projet
projet/
│
├── scripts/
│   ├── Badge.py                (Gestion des badges RFID)
│   ├── CalculTempsTravail.py   (Calcul des temps journaliers et totaux)
│   ├── Employe.py              (Classe Employé)
│   ├── Pointage.py             (Classe Pointage)
│   ├── ReglesPlanning.py       (Règles de planning : pause midi, 7h/jour…)
│   ├── RFIDReader.py           (Classe RFID)
│   ├── TempsJournalier.py      (Structure et calcul des temps par jour)
│   ├── main.py                 (Menu principal + switch)
│   ├── fonctions_utils.py      (Fonctions utilitaires)
│   ├── fonctions_texte.py      (Affichage texte)
│   ├── fonctions_menu.py       (Menus et navigation console)
│   ├── fonctions_conn.py       (Connexion à la base MariaDB)
│   └── fonctions_consult.py    (Consultation des données et rapports)
│
└── sql/
    └── queries.txt             (Création des tables de la base de données)

5. 	Installation
 5.1. Prérequis
    • 	Raspberry Pi 3B+ sous Debian
    • 	Python 3
    • 	MariaDB
    • 	Lecteur RFID compatible
 5.2. Installation des dépendances Python
    pip install -r requirements.txt
 5.3. Création de la base de données
    1. 	Ouvrir MariaDB :
    mysql -u root -p
    2. 	Créer la base de données SQL :
    DB : systeme_pointage
    Tables : projet/sql/queries.txt;
    3. 	Configuration
    Les paramètres de connexion à MariaDB sont définis dans fonctions_conn.py :
    • 	hôte
    • 	utilisateur
    • 	mot de passe
    • 	nom de base
    Le fichier RFIDReader.py doit être configuré selon le modèle du lecteur RFID utilisé.

7. 	Utilisation
 7.1. Lancement du système
    Depuis le dossier scripts :
    python main.py
 7.2. Fonctionnement du badgeage
    • 	L’employé présente son badge.
    • 	Le système identifie l’employé.
    • 	Le système détermine automatiquement s’il s’agit d’une entrée ou d’une sortie.
    • 	Le pointage est enregistré avec date et heure.
 7.4. Consultation des rapports
    Les fonctions de fonctions_consult.py permettent :
    • 	d’afficher les temps journaliers,
    • 	de générer un rapport sur une plage de dates,
    • 	de calculer les heures supplémentaires.
    8. 	Règles de calcul
    Pause midi :
    • 	Si la pause est inférieure à 1 heure, le système compense automatiquement.
    Durée journalière :
    • 	Si le temps travaillé dépasse 7 heures, l’excédent est ajouté au compteur d’heures supplémentaires.

Projet réalisé dans le cadre d’un système de pointage RFID sur Raspberry Pi.