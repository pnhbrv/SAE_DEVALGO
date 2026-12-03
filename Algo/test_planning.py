"""Tests : planning."""
from datetime import datetime
from jeux_essai_planning import PROGRAMMATION_JOURNEE
from modeles import Concert
from planning import planifierConcerts, sontCompatibles, tempsTrajetEntre, versMinutes


def testAucunConcertAPlanifier():
    """Vérifie le planning sans concert."""
    selection, score = planifierConcerts([])
    assert selection == []
    assert score == 0.0


def testDeuxConcertsSansConflitSontTousLesDeuxGardes():
    """Vérifie que deux concerts compatibles sont gardés."""
    c1 = Concert(id=1, debut=datetime(2026, 7, 10, 14, 0), fin=datetime(2026, 7, 10, 15, 30), score=4.0)
    c2 = Concert(id=2, debut=datetime(2026, 7, 10, 16, 0), fin=datetime(2026, 7, 10, 17, 30), score=5.0)
    selection, score = planifierConcerts([c1, c2])
    assert selection == [c1, c2]
    assert score == 9.0


def testDeuxConcertsEnConflitOnGardeLeMeilleurScore():
    """Vérifie qu'en conflit le meilleur score gagne."""
    c1 = Concert(id=1, debut=datetime(2026, 7, 10, 16, 0), fin=datetime(2026, 7, 10, 18, 0), score=3.0)
    c2 = Concert(id=2, debut=datetime(2026, 7, 10, 16, 30), fin=datetime(2026, 7, 10, 17, 30), score=5.0)
    selection, score = planifierConcerts([c1, c2])
    assert selection == [c2]
    assert score == 5.0


def testLaProgrammationDynamiqueBatLAlgoGlouton():
    """Vérifie un cas où le glouton serait moins bon."""
    # c1 (14h-17h, 10) et c3 (18h-21h, 10) rapportent 20 à eux deux
    # un algorithme glouton prendrait c2 (16h-19h, 15) seul
    c1 = Concert(id=1, debut=datetime(2026, 7, 10, 14, 0), fin=datetime(2026, 7, 10, 17, 0), score=10.0)
    c2 = Concert(id=2, debut=datetime(2026, 7, 10, 16, 0), fin=datetime(2026, 7, 10, 19, 0), score=15.0)
    c3 = Concert(id=3, debut=datetime(2026, 7, 10, 18, 0), fin=datetime(2026, 7, 10, 21, 0), score=10.0)
    selection, score = planifierConcerts([c1, c2, c3])
    assert selection == [c1, c3]
    assert score == 20.0


def testLePassageDeMinuitSurDeuxJours():
    """Vérifie deux concerts de part et d'autre de minuit."""
    # Journée du 10 au 11 juillet : 23h00 à 00h30 puis 01h00 à 02h30
    c1 = Concert(id=1, debut=datetime(2026, 7, 10, 23, 0), fin=datetime(2026, 7, 11, 0, 30), score=4.0)
    c2 = Concert(id=2, debut=datetime(2026, 7, 11, 1, 0), fin=datetime(2026, 7, 11, 2, 30), score=5.0)
    selection, score = planifierConcerts([c1, c2])
    assert selection == [c1, c2]
    assert score == 9.0


def testLePassageDeMinuitAvecChevauchement():
    """Vérifie un chevauchement autour de minuit."""
    # c1 finit le 11 à 01h15 et c2 commence le 11 à 00h45 : vrai chevauchement
    c1 = Concert(id=1, debut=datetime(2026, 7, 10, 23, 30), fin=datetime(2026, 7, 11, 1, 15), score=3.0)
    c2 = Concert(id=2, debut=datetime(2026, 7, 11, 0, 45), fin=datetime(2026, 7, 11, 2, 0), score=4.5)
    selection, score = planifierConcerts([c1, c2])
    assert selection == [c2]
    assert score == 4.5


def testTrajetEntreDeuxLieuxDifferents():
    """Vérifie la prise en compte du trajet entre deux lieux."""
    # c1 finit à 17h00 sur la Scène A
    c1 = Concert(id=1, debut=datetime(2026, 7, 10, 16, 0), fin=datetime(2026, 7, 10, 17, 0), score=4.0, lieu="Scène A")

    # c2 commence à 17h10 sur Scène B : 10 min d'écart, incompatible avec 20 min de marche
    c2 = Concert(id=2, debut=datetime(2026, 7, 10, 17, 10), fin=datetime(2026, 7, 10, 18, 0), score=5.0, lieu="Scène B")
    selectionIncompatible, scoreIncompatible = planifierConcerts([c1, c2], trajets=20)
    assert selectionIncompatible == [c2]
    assert scoreIncompatible == 5.0

    # c3 commence à 17h30 sur Scène B : 30 min d'écart, compatible avec 20 min de marche
    c3 = Concert(id=3,
                 debut=datetime(2026, 7, 10, 17, 30),
                 fin=datetime(2026, 7, 10, 18, 30),
                 score=5.0,
                 lieu="Scène B")
    selectionCompatible, scoreCompatible = planifierConcerts([c1, c3], trajets=20)
    assert selectionCompatible == [c1, c3]
    assert scoreCompatible == 9.0


def testTrajetIgnoreSiMemeLieu():
    """Vérifie qu'il n'y a pas de trajet dans un même lieu."""
    # Deux concerts dans le même lieu avec 5 min d'écart : le trajet de 20 min ne s'applique pas
    c1 = Concert(id=1, debut=datetime(2026, 7, 10, 16, 0), fin=datetime(2026, 7, 10, 17, 0), score=4.0, lieu="Scène A")
    c2 = Concert(id=2, debut=datetime(2026, 7, 10, 17, 5), fin=datetime(2026, 7, 10, 18, 0), score=5.0, lieu="Scène A")
    selection, score = planifierConcerts([c1, c2], trajets=20)
    assert selection == [c1, c2]
    assert score == 9.0


def testUnConcertSansScoreOuScoreNulEstEcarte():
    """Vérifie qu'un concert à score nul est écarté."""
    c1 = Concert(id=1, debut=datetime(2026, 7, 10, 15, 0), fin=datetime(2026, 7, 10, 16, 0), score=0.0)
    c2 = Concert(id=2, debut=datetime(2026, 7, 10, 15, 30), fin=datetime(2026, 7, 10, 16, 30), score=3.0)
    selection, score = planifierConcerts([c1, c2])
    assert selection == [c2]
    assert score == 3.0


def testLeTempsDeTrajetEstRespecte():
    """Vérifie que la sélection laisse le temps du trajet."""
    # a finit à 20h30 (lieu 1) et c commence à 20h45 (lieu 2) : 15 min pour 30 min de trajet
    a = Concert(id=1, debut=datetime(2026, 7, 10, 20, 0), fin=datetime(2026, 7, 10, 20, 30), score=9.0, lieu=1)
    b = Concert(id=2, debut=datetime(2026, 7, 10, 20, 5), fin=datetime(2026, 7, 10, 20, 40), score=1.0, lieu=2)
    c = Concert(id=3, debut=datetime(2026, 7, 10, 20, 45), fin=datetime(2026, 7, 10, 21, 15), score=5.0, lieu=2)
    selection, score = planifierConcerts([a, b, c], trajets=30)
    assert selection == [a]
    assert score == 9.0


def testUnSeulConcert():
    """Vérifie le planning d'un seul concert."""
    c1 = Concert(id=1, debut=datetime(2026, 7, 10, 18, 0), fin=datetime(2026, 7, 10, 19, 30), score=4.5)
    selection, score = planifierConcerts([c1])
    assert selection == [c1]
    assert score == 4.5


def testConcertsDosADosSansTrajet():
    """Vérifie deux concerts qui se suivent sans trajet demandé."""
    c1 = Concert(id=1, debut=datetime(2026, 7, 10, 18, 0), fin=datetime(2026, 7, 10, 19, 0), score=3.0, lieu="A")
    c2 = Concert(id=2, debut=datetime(2026, 7, 10, 19, 0), fin=datetime(2026, 7, 10, 20, 0), score=4.0, lieu="B")
    selection, score = planifierConcerts([c1, c2], trajets=0)
    assert selection == [c1, c2]
    assert score == 7.0


def testTrajetExactALaLimite():
    """Vérifie un écart égal au temps de trajet."""
    c1 = Concert(id=1, debut=datetime(2026, 7, 10, 16, 0), fin=datetime(2026, 7, 10, 17, 0), score=4.0, lieu="A")
    c2 = Concert(id=2, debut=datetime(2026, 7, 10, 17, 20), fin=datetime(2026, 7, 10, 18, 20), score=5.0, lieu="B")

    selectionOk, scoreOk = planifierConcerts([c1, c2], trajets=20)
    assert selectionOk == [c1, c2]
    assert scoreOk == 9.0

    selectionKo, scoreKo = planifierConcerts([c1, c2], trajets=21)
    assert selectionKo == [c2]
    assert scoreKo == 5.0


def testTrajetIgnoreSiLieuNoneOuTrajetNone():
    """Vérifie que le trajet est ignoré sans lieu ou sans durée."""
    c1 = Concert(id=1, debut=datetime(2026, 7, 10, 16, 0), fin=datetime(2026, 7, 10, 17, 0), score=4.0, lieu=None)
    c2 = Concert(id=2, debut=datetime(2026, 7, 10, 17, 5), fin=datetime(2026, 7, 10, 18, 0), score=5.0, lieu="B")

    selectionLieuNone, scoreLieuNone = planifierConcerts([c1, c2], trajets=30)
    assert selectionLieuNone == [c1, c2]
    assert scoreLieuNone == 9.0

    c1.lieu = "A"
    selectionTrajetNone, scoreTrajetNone = planifierConcerts([c1, c2], trajets=None)
    assert selectionTrajetNone == [c1, c2]
    assert scoreTrajetNone == 9.0


def testTousLesConcertsEnConflit():
    """Vérifie le cas où tous les concerts se chevauchent."""
    c1 = Concert(id=1, debut=datetime(2026, 7, 10, 20, 0), fin=datetime(2026, 7, 10, 22, 0), score=2.0)
    c2 = Concert(id=2, debut=datetime(2026, 7, 10, 20, 30), fin=datetime(2026, 7, 10, 21, 30), score=5.0)
    c3 = Concert(id=3, debut=datetime(2026, 7, 10, 21, 0), fin=datetime(2026, 7, 10, 23, 0), score=3.5)
    selection, score = planifierConcerts([c1, c2, c3])
    assert selection == [c2]
    assert score == 5.0


def testConcertsNegatifsOuNoneEcartes():
    """Vérifie que les scores négatifs ou absents sont écartés."""
    c1 = Concert(id=1, debut=datetime(2026, 7, 10, 15, 0), fin=datetime(2026, 7, 10, 16, 0), score=None)
    c2 = Concert(id=2, debut=datetime(2026, 7, 10, 16, 0), fin=datetime(2026, 7, 10, 17, 0), score=-3.0)
    selection, score = planifierConcerts([c1, c2])
    assert selection == []
    assert score == 0.0


def testDpChoisitMemeLieuCompatiblePlutotQuUnConcertBloqueParTrajet():
    """Vérifie le choix entre deux lieux avec trajet."""
    # a (lieu 1) + c (lieu 1) = 7.0, alors que b (lieu 2) vaut 5.0 mais est incompatible avec a et c
    a = Concert(id=1, debut=datetime(2026, 7, 10, 14, 0), fin=datetime(2026, 7, 10, 15, 0), score=4.0, lieu=1)
    b = Concert(id=2, debut=datetime(2026, 7, 10, 15, 5), fin=datetime(2026, 7, 10, 16, 0), score=5.0, lieu=2)
    c = Concert(id=3, debut=datetime(2026, 7, 10, 15, 10), fin=datetime(2026, 7, 10, 16, 10), score=3.0, lieu=1)
    selection, score = planifierConcerts([a, b, c], trajets=20)
    assert selection == [a, c]
    assert score == 7.0


def testFonctionsUtilitairesPlanning():
    """Vérifie les fonctions utilitaires du planning."""
    t1 = datetime(2026, 7, 10, 23, 45)
    t2 = datetime(2026, 7, 11, 0, 15)
    assert versMinutes(t2, t1) == 30
    assert tempsTrajetEntre("Scène A", "Scène A", 15) == 0
    assert tempsTrajetEntre("Scène A", "Scène B", 15) == 15
    assert tempsTrajetEntre("Scène A", None, 15) == 0

    c1 = Concert(id=1, debut=datetime(2026, 7, 10, 22, 30), fin=t1, lieu="Scène A")
    c2 = Concert(id=2, debut=t2, fin=datetime(2026, 7, 11, 1, 30), lieu="Scène B")
    assert sontCompatibles(c1, c2, trajet=30) is True
    assert sontCompatibles(c1, c2, trajet=31) is False


def testJourneeComplete14hA4hSansChevauchement():
    """Vérifie une journée complète sans chevauchement."""
    concerts = [
        Concert(c.id, c.debut, c.fin, c.genres, score=float((c.id % 5) + 1), lieu=c.lieu) for c in PROGRAMMATION_JOURNEE
    ]
    selection, score = planifierConcerts(concerts, trajets=15)
    assert len(selection) > 0
    assert score > 0
    for i in range(len(selection) - 1):
        assert sontCompatibles(selection[i], selection[i + 1], trajet=15)
