"""Arbre des genres musicaux (table STYLE_MUSICAL).

L'arbre est un dictionnaire {id_genre: id_parent}. Une racine a pour parent None.
On a seulement besoin de remonter d'un genre vers sa racine : le dictionnaire donne
directement le parent, comme la colonne id_style_parent de la base.
"""


class ArbreGenres:
    """Arbre des genres musicaux."""

    def __init__(self):
        """Crée un arbre de genres vide."""
        self.parent = {}  # id_genre -> id_parent (None si c'est une racine)
        self.libelle = {}  # id_genre -> nom du genre

    def ajouter(self, idGenre, libelle, idParent=None):
        """Ajoute un genre et le rattache à son parent."""
        self.parent[idGenre] = idParent
        self.libelle[idGenre] = libelle

    def remonter(self, idGenre):
        """Renvoie la liste des (genre, distance), du genre jusqu'à sa racine.

        Le genre lui-même est à distance 0, son parent à 1, son grand-parent à 2...
        Exemple : [(Garage punk, 0), (Garage rock, 1), (Rock, 2)]
        """
        chemin = []
        distance = 0
        # distance <= taille de l'arbre : sécurité au cas où les données auraient une boucle
        while idGenre is not None and distance <= len(self.parent):
            chemin.append((idGenre, distance))
            idGenre = self.parent.get(idGenre)
            distance = distance + 1
        return chemin


def construireArbre(lignes):
    """Construit l'arbre à partir du résultat de
    SELECT id_style, libelle_style, id_style_parent FROM STYLE_MUSICAL."""
    arbre = ArbreGenres()
    for idGenre, libelle, idParent in lignes:
        arbre.ajouter(idGenre, libelle, idParent)
    return arbre
