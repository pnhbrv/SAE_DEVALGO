from monApp.app import db
from monApp.artiste.routes import vignette
from monApp.models import AvoirStyle, Groupe, StyleMusical
from monApp.recommandation import groupes_similaires

COMMONS = 'https://upload.wikimedia.org/wikipedia/commons'


def test_vignette_reduit_les_photos():
    """Vérifie la réduction des adresses de photos."""
    assert vignette('https://thumb.wikimedia.org/wikipedia/commons/thumb/a/ab/X.jpg/960px-X.jpg?utm_source=a') \
        == 'https://thumb.wikimedia.org/wikipedia/commons/thumb/a/ab/X.jpg/250px-X.jpg'
    assert vignette(COMMONS + '/a/ab/X.jpg', 500) == COMMONS + '/thumb/a/ab/X.jpg/500px-X.jpg'
    assert vignette('https://exemple.fr/photo.jpg') == 'https://exemple.fr/photo.jpg'
    assert vignette(None) is None


def test_liste_artistes_charge_les_vignettes_a_la_demande(client, testapp):
    """Vérifie le chargement différé des vignettes."""
    with testapp.app_context():
        db.session.add(Groupe(nom_groupe="Muse", liens_photos=COMMONS + "/a/ab/L'X.jpg"))
        db.session.commit()
    html = client.get('/artistes/').data.decode()
    assert 'loading="lazy"' in html and '/250px-' in html
    # une apostrophe dans l'adresse ne doit pas casser le code de secours
    assert 'this.src=&#34;' in html and '\\u0027' in html


def test_similaires_le_meme_sous_style_passe_devant(testapp):
    """Vérifie la priorité au même sous-style."""
    with testapp.app_context():
        for id_style, nom, parent in [(1, "Rock", None), (2, "Grunge", 1)]:
            unStyle = StyleMusical(libelle_style=nom, id_style_parent=parent)
            unStyle.set_id_style(id_style)
            db.session.add(unStyle)
        # le groupe grunge a le plus petit identifiant : sans le départage, il passerait en dernier
        for id_groupe, styles in [(1, [1, 2]), (2, [1, 2]), (3, [1])]:
            unGroupe = Groupe(nom_groupe="G%d" % id_groupe)
            unGroupe.set_id_groupe(id_groupe)
            db.session.add(unGroupe)
            for id_style in styles:
                db.session.add(AvoirStyle(id_groupe=id_groupe, id_style=id_style))
        db.session.commit()
        similaires = groupes_similaires(db.session.get(Groupe, 1))
        assert [g.nom_groupe for g in similaires] == ["G2", "G3"]
