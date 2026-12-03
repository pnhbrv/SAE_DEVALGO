# Vues de la billetterie [Source : TP 3 — render_template ; TP 4 — Blueprint ; maquettes — formules disponibles]
from datetime import date, timedelta
from flask import flash, redirect, render_template, request, session, url_for
from flask_login import current_user
from . import billeterie_bp
from monApp.app import db
from monApp.models import JOURS_PAR_PASS, Journee, TypeBillet
from monApp.programmation.routes import date_en_francais


def jour_valide(libelle, jour):
    """Vérifie que tous les jours couverts par le pass existent au festival."""
    # le jour choisi et les suivants compris dans le pass doivent être des journées du festival
    return all(db.session.get(Journee, jour + timedelta(days=i)) for i in range(JOURS_PAR_PASS[libelle]))


# Descriptions associées aux formules de billets selon la maquette
DESCRIPTIONS_BILLETS = {
    "Pass 1 jour": "Accès aux concerts du jour sélectionné",
    "Pass 2 jours": "Accès aux concerts des 2 jours",
    "Pass tout festival": "Accès aux concerts de tout le festival",
    "Pass étudiant": "Accès aux concerts du jour sélectionné",
}

# Données de démonstration alignées sur les types de billets de la base
FORMULES_DEFAUT = [
    {
        "id_type_billet": 1,
        "libelle": "Pass 1 jour",
        "prix": 35.00,
        "description": "Accès aux concerts du jour sélectionné",
    },
    {
        "id_type_billet": 2,
        "libelle": "Pass 2 jours",
        "prix": 60.00,
        "description": "Accès aux concerts des 2 jours",
    },
    {
        "id_type_billet": 3,
        "libelle": "Pass étudiant",
        "prix": 25.00,
        "description": "Accès aux concerts de tout le festival",
    },
    {
        "id_type_billet": 4,
        "libelle": "Pass tout festival",
        "prix": 120.00,
        "description": "Accès aux concerts de tout le festival",
    },
]


@billeterie_bp.route('/billetterie/')
@billeterie_bp.route('/billeterie/')
def billeterie():
    """Affiche les formules de billets."""
    if not current_user.is_authenticated:
        flash("Veuillez vous connecter pour accéder à la billetterie.", "danger")
        return redirect(url_for('auth.login', next=url_for('billeterie.billeterie')))

    # Récupération des types de billets en base [Source : TP 2 — requêtes SQLAlchemy]
    types = TypeBillet.query.all()
    if types:
        billets = []
        for t in types:
            desc = DESCRIPTIONS_BILLETS.get(t.libelle, "Accès aux concerts du festival")
            billets.append({
                "id_type_billet": t.id_type_billet,
                "libelle": t.libelle,
                "prix": float(t.prix),
                "description": desc,
            })
    else:
        billets = FORMULES_DEFAUT

    billets_disponibles = {billet["id_type_billet"] for billet in billets}
    billets_selectionnes = [
        id_billet for id_billet in session.get("selected_ticket_ids", []) if id_billet in billets_disponibles
    ]
    session["selected_ticket_ids"] = billets_selectionnes
    jours_choisis = session.get("selected_ticket_days", {})
    lesJournees = Journee.query.order_by(Journee.date_jour).all()
    quantites_billets = {}
    for id_billet in billets_selectionnes:
        quantites_billets[id_billet] = quantites_billets.get(id_billet, 0) + 1

    return render_template(
        "billeterie.html",
        title="Billeterie",
        billets=billets,
        billets_selectionnes=billets_selectionnes,
        quantites_billets=quantites_billets,
        jours_possibles={
            libelle: lesJournees[:len(lesJournees) - nb + 1]
            for libelle, nb in JOURS_PAR_PASS.items()
        },
        jours_choisis=jours_choisis,
        jours_libelles={
            id_billet: date_en_francais(date.fromisoformat(jour))
            for id_billet, jour in jours_choisis.items()
        },
        jours_par_pass=JOURS_PAR_PASS,
        date_en_francais=date_en_francais,
    )


@billeterie_bp.route('/billeterie/selection/<int:id_type_billet>/', methods=("GET", "POST"))
def selectionner(id_type_billet):
    """Ajoute le billet choisi à la sélection."""
    if not current_user.is_authenticated:
        flash("Veuillez vous connecter pour réserver votre billet.", "danger")
        return redirect(url_for(
            'auth.login',
            next=url_for('billeterie.selectionner', id_type_billet=id_type_billet),
        ))

    types = TypeBillet.query.all()
    if types:
        billet = next((type_billet for type_billet in types if type_billet.id_type_billet == id_type_billet), None)
        nom_billet = billet.libelle if billet else None
    else:
        billet = next((formule for formule in FORMULES_DEFAUT if formule["id_type_billet"] == id_type_billet), None)
        nom_billet = billet["libelle"] if billet else None

    if nom_billet is None:
        flash("Ce billet n'est pas disponible.", "danger")
        return redirect(url_for('billeterie.billeterie'))

    billets_selectionnes = session.get("selected_ticket_ids", [])
    jours_choisis = session.get("selected_ticket_days", {})
    quantite_brute = request.form.get("quantite") or request.args.get("quantite")
    quantite = None
    if quantite_brute is not None:
        try:
            quantite = max(0, min(20, int(quantite_brute)))
        except ValueError:
            flash("Quantité invalide.", "danger")
            return redirect(url_for('billeterie.billeterie'))

    ajout = quantite > 0 if quantite is not None else id_type_billet not in billets_selectionnes
    if ajout and nom_billet in JOURS_PAR_PASS:
        try:
            jour = date.fromisoformat(request.form.get("jour") or request.args.get("jour") or "")
        except ValueError:
            jour = None
        if jour is None or not jour_valide(nom_billet, jour):
            flash(f"Choisissez le jour de votre {nom_billet}.", "danger")
            return redirect(url_for('billeterie.billeterie'))
        jours_choisis[str(id_type_billet)] = jour.isoformat()

    if quantite is not None:
        billets_selectionnes = [b for b in billets_selectionnes if b != id_type_billet]
        if quantite > 0:
            billets_selectionnes.extend([id_type_billet] * quantite)
            flash(f"Quantité sélectionnée pour {nom_billet} : {quantite}.", "succes")
        else:
            jours_choisis.pop(str(id_type_billet), None)
            flash(f"Vous avez retiré : {nom_billet}.", "succes")
    elif id_type_billet in billets_selectionnes:
        billets_selectionnes = [b for b in billets_selectionnes if b != id_type_billet]
        jours_choisis.pop(str(id_type_billet), None)
        flash(f"Vous avez retiré : {nom_billet}.", "succes")
    else:
        billets_selectionnes.append(id_type_billet)
        flash(f"Vous avez sélectionné : {nom_billet}.", "succes")
    session["selected_ticket_ids"] = billets_selectionnes
    session["selected_ticket_days"] = jours_choisis
    return redirect(url_for('billeterie.billeterie'))
