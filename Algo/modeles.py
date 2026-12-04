"""Un concert, tel que les algorithmes de recommandation le manipulent."""


class Concert:
    """Concert manipulé par les algorithmes."""

    def __init__(self, id, debut, fin, genres=(), score=0.0, lieu=None):  # pylint: disable=redefined-builtin
        """Crée un concert avec ses horaires, ses genres, son score et son lieu."""
        self.id = id  # id de l'événement
        self.debut = debut  # heure de début
        self.fin = fin  # heure de fin
        self.genres = genres  # genres du groupe
        self.score = score  # score pour le spectateur
        self.lieu = lieu  # id du lieu (optionnel)
