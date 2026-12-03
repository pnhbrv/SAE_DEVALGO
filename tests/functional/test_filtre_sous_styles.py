import pytest
from monApp.app import db
from monApp.models import StyleMusical


@pytest.mark.parametrize("page", ["/artistes/", "/evenements/"])
def test_sous_styles_imbriques_dans_les_filtres(client, testapp, page):
    """Vérifie l'imbrication des sous-styles dans les filtres."""
    with testapp.app_context():
        for id_style, libelle, parent in [(1, "Rock", None), (2, "Folk rock", 1), (3, "Folk punk", 2)]:
            unStyle = StyleMusical(libelle_style=libelle, id_style_parent=parent)
            unStyle.set_id_style(id_style)
            db.session.add(unStyle)
        db.session.commit()
    html = client.get(page).data.decode()
    assert html.count("style=2\"") == 1 and html.count("style=3\"") == 1
    assert html.index("Rock") < html.index('filtre-liste ms-3') < html.index("Folk rock") < html.index("Folk punk")
