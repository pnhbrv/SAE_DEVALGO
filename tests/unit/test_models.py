"""Tests : models."""
import datetime
import decimal
from monApp.models import (Acheter, AvoirStyle, Composer, DateAchat, DateNuit, DonnerAcces, EstSimilaire, Evenement,
                           Groupe, Hebergement, Instrument, Jouer, Journee, Lieu, Loger, Membre, MettreEnFavori,
                           Participer, PreInscrire, Spectateur, StyleMusical, TypeBillet, loadUser)


def testMembreInitGettersSetters():
    """Vérifie le constructeur et les accesseurs de Membre."""
    obj = Membre(nom="Texte", prenom="Texte")
    assert obj.getNom() == "Texte"
    assert obj.getPrenom() == "Texte"
    obj.setIdMembre(5)
    assert obj.getIdMembre() == 5
    obj.setNom("Texte")
    assert obj.getNom() == "Texte"
    obj.setPrenom("Texte")
    assert obj.getPrenom() == "Texte"
    assert repr(obj).startswith("<Membre (")


def testInstrumentInitGettersSetters():
    """Vérifie le constructeur et les accesseurs de Instrument."""
    obj = Instrument(libelle_instrument="Texte")
    assert obj.getLibelleInstrument() == "Texte"
    obj.setIdInstrument(5)
    assert obj.getIdInstrument() == 5
    obj.setLibelleInstrument("Texte")
    assert obj.getLibelleInstrument() == "Texte"
    assert repr(obj).startswith("<Instrument (")


def testGroupeInitGettersSetters():
    """Vérifie le constructeur et les accesseurs de Groupe."""
    obj = Groupe(nom_groupe="Texte",
                 description="Texte long",
                 liens_photos="Texte long",
                 liens_reseaux_sociaux="Texte long",
                 liens_videos="Texte long",
                 date_heure_arrivee=datetime.datetime(2026, 10, 10, 14, 0),
                 date_heure_depart=datetime.datetime(2026, 10, 10, 14, 0))
    assert obj.getNomGroupe() == "Texte"
    assert obj.getDescription() == "Texte long"
    assert obj.getLiensPhotos() == "Texte long"
    assert obj.getLiensReseauxSociaux() == "Texte long"
    assert obj.getLiensVideos() == "Texte long"
    assert obj.getDateHeureArrivee() == datetime.datetime(2026, 10, 10, 14, 0)
    assert obj.getDateHeureDepart() == datetime.datetime(2026, 10, 10, 14, 0)
    obj.setIdGroupe(5)
    assert obj.getIdGroupe() == 5
    obj.setNomGroupe("Texte")
    assert obj.getNomGroupe() == "Texte"
    obj.setDescription("Texte long")
    assert obj.getDescription() == "Texte long"
    obj.setLiensPhotos("Texte long")
    assert obj.getLiensPhotos() == "Texte long"
    obj.setLiensReseauxSociaux("Texte long")
    assert obj.getLiensReseauxSociaux() == "Texte long"
    obj.setLiensVideos("Texte long")
    assert obj.getLiensVideos() == "Texte long"
    obj.setDateHeureArrivee(datetime.datetime(2026, 10, 10, 14, 0))
    assert obj.getDateHeureArrivee() == datetime.datetime(2026, 10, 10, 14, 0)
    obj.setDateHeureDepart(datetime.datetime(2026, 10, 10, 14, 0))
    assert obj.getDateHeureDepart() == datetime.datetime(2026, 10, 10, 14, 0)
    assert repr(obj).startswith("<Groupe (")


def testStylemusicalInitGettersSetters():
    """Vérifie le constructeur et les accesseurs de StyleMusical."""
    obj = StyleMusical(libelle_style="Texte", id_style_parent=5)
    assert obj.getLibelleStyle() == "Texte"
    assert obj.getIdStyleParent() == 5
    obj.setIdStyle(5)
    assert obj.getIdStyle() == 5
    obj.setLibelleStyle("Texte")
    assert obj.getLibelleStyle() == "Texte"
    obj.setIdStyleParent(5)
    assert obj.getIdStyleParent() == 5
    assert repr(obj).startswith("<StyleMusical (")


def testTypebilletInitGettersSetters():
    """Vérifie le constructeur et les accesseurs de TypeBillet."""
    obj = TypeBillet(libelle="Texte", prix=decimal.Decimal("19.99"))
    assert obj.getLibelle() == "Texte"
    assert obj.getPrix() == decimal.Decimal("19.99")
    obj.setIdTypeBillet(5)
    assert obj.getIdTypeBillet() == 5
    obj.setLibelle("Texte")
    assert obj.getLibelle() == "Texte"
    obj.setPrix(decimal.Decimal("19.99"))
    assert obj.getPrix() == decimal.Decimal("19.99")
    assert repr(obj).startswith("<TypeBillet (")


def testJourneeInitGettersSetters():
    """Vérifie le constructeur et les accesseurs de Journee."""
    obj = Journee(date_jour=datetime.date(2026, 10, 10),
                  heure_debut_officielle=datetime.time(14, 0),
                  heure_fin_officielle=datetime.time(14, 0))
    assert obj.getDateJour() == datetime.date(2026, 10, 10)
    assert obj.getHeureDebutOfficielle() == datetime.time(14, 0)
    assert obj.getHeureFinOfficielle() == datetime.time(14, 0)
    obj.setDateJour(datetime.date(2026, 10, 10))
    assert obj.getDateJour() == datetime.date(2026, 10, 10)
    obj.setHeureDebutOfficielle(datetime.time(14, 0))
    assert obj.getHeureDebutOfficielle() == datetime.time(14, 0)
    obj.setHeureFinOfficielle(datetime.time(14, 0))
    assert obj.getHeureFinOfficielle() == datetime.time(14, 0)
    assert repr(obj).startswith("<Journee (")


def testLieuInitGettersSetters():
    """Vérifie le constructeur et les accesseurs de Lieu."""
    obj = Lieu(nom_lieu="Texte", adresse="Texte", jauge_max=5)
    assert obj.getNomLieu() == "Texte"
    assert obj.getAdresse() == "Texte"
    assert obj.getJaugeMax() == 5
    obj.setIdLieu(5)
    assert obj.getIdLieu() == 5
    obj.setNomLieu("Texte")
    assert obj.getNomLieu() == "Texte"
    obj.setAdresse("Texte")
    assert obj.getAdresse() == "Texte"
    obj.setJaugeMax(5)
    assert obj.getJaugeMax() == 5
    assert repr(obj).startswith("<Lieu (")


def testHebergementInitGettersSetters():
    """Vérifie le constructeur et les accesseurs de Hebergement."""
    obj = Hebergement(nom_hebergement="Texte", adresse="Texte", capacite_places_par_jour=5)
    assert obj.getNomHebergement() == "Texte"
    assert obj.getAdresse() == "Texte"
    assert obj.getCapacitePlacesParJour() == 5
    obj.setIdHebergement(5)
    assert obj.getIdHebergement() == 5
    obj.setNomHebergement("Texte")
    assert obj.getNomHebergement() == "Texte"
    obj.setAdresse("Texte")
    assert obj.getAdresse() == "Texte"
    obj.setCapacitePlacesParJour(5)
    assert obj.getCapacitePlacesParJour() == 5
    assert repr(obj).startswith("<Hebergement (")


def testDateachatInitGettersSetters():
    """Vérifie le constructeur et les accesseurs de DateAchat."""
    obj = DateAchat(date_achat=datetime.datetime(2026, 10, 10, 14, 0))
    assert obj.getDateAchat() == datetime.datetime(2026, 10, 10, 14, 0)
    obj.setDateAchat(datetime.datetime(2026, 10, 10, 14, 0))
    assert obj.getDateAchat() == datetime.datetime(2026, 10, 10, 14, 0)
    assert repr(obj).startswith("<DateAchat (")


def testDatenuitInitGettersSetters():
    """Vérifie le constructeur et les accesseurs de DateNuit."""
    obj = DateNuit(date_nuit=datetime.date(2026, 10, 10))
    assert obj.getDateNuit() == datetime.date(2026, 10, 10)
    obj.setDateNuit(datetime.date(2026, 10, 10))
    assert obj.getDateNuit() == datetime.date(2026, 10, 10)
    assert repr(obj).startswith("<DateNuit (")


def testEvenementInitGettersSetters():
    """Vérifie le constructeur et les accesseurs de Evenement."""
    obj = Evenement(titre="Texte",
                    type_evenement="Texte",
                    date_heure_debut=datetime.datetime(2026, 10, 10, 14, 0),
                    duree=5,
                    temps_montage=5,
                    temps_demontage=5,
                    est_gratuit=True,
                    est_public=True,
                    date_jour=datetime.date(2026, 10, 10),
                    id_lieu=5)
    assert obj.getTitre() == "Texte"
    assert obj.getTypeEvenement() == "Texte"
    assert obj.getDateHeureDebut() == datetime.datetime(2026, 10, 10, 14, 0)
    assert obj.getDuree() == 5
    assert obj.getTempsMontage() == 5
    assert obj.getTempsDemontage() == 5
    assert obj.getEstGratuit() == True
    assert obj.getEstPublic() == True
    assert obj.getDateJour() == datetime.date(2026, 10, 10)
    assert obj.getIdLieu() == 5
    obj.setIdEvenement(5)
    assert obj.getIdEvenement() == 5
    obj.setTitre("Texte")
    assert obj.getTitre() == "Texte"
    obj.setTypeEvenement("Texte")
    assert obj.getTypeEvenement() == "Texte"
    obj.setDateHeureDebut(datetime.datetime(2026, 10, 10, 14, 0))
    assert obj.getDateHeureDebut() == datetime.datetime(2026, 10, 10, 14, 0)
    obj.setDuree(5)
    assert obj.getDuree() == 5
    obj.setTempsMontage(5)
    assert obj.getTempsMontage() == 5
    obj.setTempsDemontage(5)
    assert obj.getTempsDemontage() == 5
    obj.setEstGratuit(True)
    assert obj.getEstGratuit() == True
    obj.setEstPublic(True)
    assert obj.getEstPublic() == True
    obj.setDateJour(datetime.date(2026, 10, 10))
    assert obj.getDateJour() == datetime.date(2026, 10, 10)
    obj.setIdLieu(5)
    assert obj.getIdLieu() == 5
    assert repr(obj).startswith("<Evenement (")


def testSpectateur():
    """Vérifie les accesseurs de Spectateur."""
    s = Spectateur(nom="Leroy", prenom="Emma", email="emma.leroy@example.com", mot_de_passe="x")
    assert s.getEmail() == "emma.leroy@example.com"
    assert s.get_id() == "emma.leroy@example.com"
    s.setIdSpectateur(1)
    assert s.getIdSpectateur() == 1
    for a in ["nom", "prenom", "email", "mot_de_passe"]:
        accesseur = "".join(mot.title() for mot in a.split("_"))
        getattr(s, "set" + accesseur)("v")
        assert getattr(s, "get" + accesseur)() == "v"
    assert repr(s) == "<Spectateur (1) v v>"
    assert s.getEstAdmin() is False
    s.setEstAdmin(True)
    assert s.getEstAdmin() is True


def testJouer():
    """Vérifie les attributs et la représentation de Jouer."""
    obj = Jouer(id_membre=5, id_instrument=5)
    assert obj.id_membre == 5
    assert obj.id_instrument == 5
    assert repr(obj).startswith("<Jouer ")


def testComposer():
    """Vérifie les attributs et la représentation de Composer."""
    obj = Composer(id_membre=5, id_groupe=5)
    assert obj.id_membre == 5
    assert obj.id_groupe == 5
    assert repr(obj).startswith("<Composer ")


def testEstsimilaire():
    """Vérifie les attributs et la représentation de EstSimilaire."""
    obj = EstSimilaire(id_groupe=5, id_groupe_similaire=5)
    assert obj.id_groupe == 5
    assert obj.id_groupe_similaire == 5
    assert repr(obj).startswith("<EstSimilaire ")


def testAvoirstyle():
    """Vérifie les attributs et la représentation de AvoirStyle."""
    obj = AvoirStyle(id_groupe=5, id_style=5)
    assert obj.id_groupe == 5
    assert obj.id_style == 5
    assert repr(obj).startswith("<AvoirStyle ")


def testMettreenfavori():
    """Vérifie les attributs et la représentation de MettreEnFavori."""
    obj = MettreEnFavori(id_spectateur=5, id_groupe=5)
    assert obj.id_spectateur == 5
    assert obj.id_groupe == 5
    assert repr(obj).startswith("<MettreEnFavori ")


def testAcheter():
    """Vérifie les attributs et la représentation de Acheter."""
    obj = Acheter(id_spectateur=5, id_type_billet=5, date_achat=datetime.datetime(2026, 10, 10, 14, 0))
    assert obj.id_spectateur == 5
    assert obj.id_type_billet == 5
    assert obj.date_achat == datetime.datetime(2026, 10, 10, 14, 0)
    assert repr(obj).startswith("<Acheter ")


def testDonneracces():
    """Vérifie les attributs et la représentation de DonnerAcces."""
    obj = DonnerAcces(id_type_billet=5, date_jour=datetime.date(2026, 10, 10))
    assert obj.id_type_billet == 5
    assert obj.date_jour == datetime.date(2026, 10, 10)
    assert repr(obj).startswith("<DonnerAcces ")


def testPreinscrire():
    """Vérifie les attributs et la représentation de PreInscrire."""
    obj = PreInscrire(id_spectateur=5, id_evenement=5)
    assert obj.id_spectateur == 5
    assert obj.id_evenement == 5
    assert repr(obj).startswith("<PreInscrire ")


def testParticiper():
    """Vérifie les attributs et la représentation de Participer."""
    obj = Participer(id_groupe=5, id_evenement=5)
    assert obj.id_groupe == 5
    assert obj.id_evenement == 5
    assert repr(obj).startswith("<Participer ")


def testLoger():
    """Vérifie les attributs et la représentation de Loger."""
    obj = Loger(id_groupe=5, id_hebergement=5, date_nuit=datetime.date(2026, 10, 10), nb_places_necessaires=5)
    assert obj.id_groupe == 5
    assert obj.id_hebergement == 5
    assert obj.date_nuit == datetime.date(2026, 10, 10)
    assert obj.nb_places_necessaires == 5
    assert repr(obj).startswith("<Loger ")


def testLoadUser(testapp):
    """Vérifie le chargement d'un utilisateur par email."""
    from monApp.app import db
    with testapp.app_context():
        db.session.add(Spectateur(nom="Leroy", prenom="Emma", email="emma.leroy@example.com", mot_de_passe="x"))
        db.session.commit()
        assert loadUser("emma.leroy@example.com").nom == "Leroy"
        assert loadUser("inconnu@mail.com") is None
