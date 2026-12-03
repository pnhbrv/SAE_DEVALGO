"""Arbre simple créé uniquement pour tests"""
from genres import ArbreGenres

# (nom du genre, nom de son parent)
GENRES = [
    ("Rock", None),
    ("Folk rock", "Rock"),
    ("Folk punk", "Folk rock"),
    ("Garage rock", "Rock"),
    ("Garage punk", "Garage rock"),
    ("Punk rock", "Rock"),
    ("Hardcore punk", "Punk rock"),
    ("Pop punk", "Punk rock"),
    ("Hip-hop", None),
    ("Trap", "Hip-hop"),
    ("Cloud rap", "Trap"),
    ("Drill", "Hip-hop"),
    ("Électro", None),
    ("Techno", "Électro"),
    ("Minimal techno", "Techno"),
    ("House", "Électro"),
    ("Deep house", "House"),
    ("Pop", None),
    ("Synth-pop", "Pop"),
    ("New wave", "Synth-pop"),
]

# nom du genre -> son id (1, 2, 3... dans l'ordre de la liste)
ID = {}
numero = 1
for nom, parent in GENRES:
    ID[nom] = numero
    numero = numero + 1


def creer_arbre():
    """Construit l'arbre des genres d'essai."""
    arbre = ArbreGenres()
    for nomGenre, nomParent in GENRES:
        if nomParent is None:
            arbre.ajouter(ID[nomGenre], nomGenre)
        else:
            arbre.ajouter(ID[nomGenre], nomGenre, ID[nomParent])
    return arbre
