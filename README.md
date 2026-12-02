# Festiut'O

Festiut'O est une application web qui permet d'organiser un festival de musiques sur plusieurs jours et dans plusieurs lieux d'Orléans.

Le public peut consulter la programmation, acheter des billets et se pré-inscrire aux concerts. 
Les administrateurs s'en servent pour organiser le festival : groupes, événements, hébergements des artistes et suivi des billets.

Un algorithme de recommandation propose à chaque spectateur des concerts adaptés à ses goûts musicaux.

Projet réalisé pour la SAE 3.01 par : Pinheiro-Berville Yael (chef de projet) - Maamatou Gihed -  Mouzaine Rayan - Karbal Adam .

---

## Installation

Prérequis : Python 3.11 ou plus récent.

```bash
git clone https://github.com/pnhbrv/SAE_DEVALGO.git
cd SAE_DEVALGO
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Créer la base de données

```bash
flask loaddb monApp/data/data.yml
```

Cette commande recrée la base `monApp.db` à partir des données de démonstration.

## Lancer l'application 

```bash
flask run
```

ouvrir ensuite http://127.0.0.1:5000.

## Comptes de démonstration

| Rôle | Mail | Mot de passe |
|---|---|---|
| Organisateur | `admin@festiuto.fr` | `demo-admin` |
| Spectateur | `emma.leroy@example.com` | `demo-emma` |

L'espace organisateur s'ouvre depuis le menu "engrenage" « Espace Administrateur ».

## Lancer les tests

```bash
python3 -m pytest
python3 -m coverage run -m pytest
python3 -m coverage report
```

## Organisation du projet

| Dossier | Contenu |
|---|---|
| `monApp/` | Application Flask : un blueprint par partie du site (`routes.py`, `forms.py`, `templates/`), modèles dans `models.py` |
| `tests/` | Tests unitaires et fonctionnels |
| `Algo/` | Algorithme de recommandation, expliqué dans [`MODELISATION.md`](Algo/MODELISATION.md) |
| `Partie_BD/` | Scripts SQL MariaDB, mode d'emploi dans [`Test.md`](Partie_BD/Test.md) |
