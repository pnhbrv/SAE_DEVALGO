from datetime import date, datetime, timedelta
from decimal import Decimal

from flask import flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required

from monApp.app import db
from monApp.billeterie.routes import jour_valide
from monApp.models import Acheter, DateAchat, JOURS_PAR_PASS, TypeBillet
from monApp.programmation.routes import date_en_francais
from . import paiement_bp
from .forms import PaiementForm


@paiement_bp.route('/paiement/')
def paiement():
    """Affiche le récapitulatif des billets à payer."""
    identifiants = request.args.getlist('id_type_billet')
    if not identifiants:
        identifiants = [str(id_billet) for id_billet in session.get('selected_ticket_ids', [])]
    if not current_user.is_authenticated:
        flash("Veuillez vous connecter pour accéder au paiement.", "danger")
        prochaine_page = url_for('paiement.paiement',
                                 id_type_billet=identifiants) if identifiants else url_for('paiement.paiement')
        return redirect(url_for('auth.login', next=prochaine_page))

    try:
        ids_billets = [int(identifiant) for identifiant in identifiants]
    except ValueError:
        flash("La sélection de billets est invalide.", "danger")
        return render_template(
            "paiement.html",
            title="Paiement",
            billets=[],
            total=Decimal("0.00"),
            form=PaiementForm(),
        )

    billets = []
    if ids_billets:
        types_billets = TypeBillet.query.filter(TypeBillet.id_type_billet.in_(set(ids_billets))).all()
        billets_par_id = {billet.id_type_billet: billet for billet in types_billets}
        if any(id_billet not in billets_par_id for id_billet in ids_billets):
            flash("Un ou plusieurs billets ne sont plus disponibles.", "danger")
        else:
            billets = [billets_par_id[id_billet] for id_billet in ids_billets]

    total = sum((billet.prix for billet in billets), Decimal("0.00"))
    # jour choisi sur la billetterie pour chaque billet (None pour le pass du festival entier)
    jours_choisis = session.get('selected_ticket_days', {})
    jours = [jours_choisis.get(str(billet.id_type_billet)) for billet in billets]
    return render_template(
        "paiement.html",
        title="Paiement",
        billets=billets,
        jours=jours,
        total=total,
        form=PaiementForm(),
        date_en_francais=date_en_francais,
        date_from_iso=date.fromisoformat,
    )


@paiement_bp.route('/achat/insert/', methods=("POST", ))
@login_required
def insertAchat():
    """Enregistre l'achat des billets."""
    unForm = PaiementForm()
    if unForm.validate_on_submit():
        #recherche des billets affichés sur la page de paiement
        lesBillets = []
        lesJours = []
        jours_saisis = request.form.getlist('date_jour')
        for position, identifiant in enumerate(request.form.getlist('id_type_billet')):
            unBillet = None
            if identifiant.isdigit():
                unBillet = db.session.get(TypeBillet, int(identifiant))
            if unBillet is None:
                flash("Un ou plusieurs billets ne sont plus disponibles.", "danger")
                return redirect(url_for('billeterie.billeterie'))
            lesBillets.append(unBillet)

            # jour de venue : obligatoire pour ces pass et limité aux journées du festival
            unJour = None
            if unBillet.libelle in JOURS_PAR_PASS:
                try:
                    unJour = date.fromisoformat(jours_saisis[position])
                except (IndexError, ValueError):
                    unJour = None
                if unJour is None or not jour_valide(unBillet.libelle, unJour):
                    flash(f"Choisissez le jour de votre {unBillet.libelle}.", "danger")
                    return redirect(url_for('billeterie.billeterie'))
            lesJours.append(unJour)
        if len(lesBillets) == 0:
            flash("Aucun billet sélectionné.", "danger")
            return redirect(url_for('billeterie.billeterie'))

        #enregistrement d'un achat par billet (paiement fictif)
        #la date d'achat fait partie de la clé de ACHETER : on décale d'une seconde par billet
        #pour pouvoir acheter plusieurs billets du même type en une seule fois
        maintenant = datetime.now().replace(microsecond=0)
        for i in range(len(lesBillets)):
            date_achat = maintenant + timedelta(seconds=i)
            db.session.add(DateAchat(date_achat=date_achat))
            insertedAchat = Acheter(id_spectateur=current_user.id_spectateur,
                                    id_type_billet=lesBillets[i].id_type_billet,
                                    date_achat=date_achat,
                                    date_jour_choisi=lesJours[i])
            db.session.add(insertedAchat)
        db.session.commit()

        session["selected_ticket_ids"] = []
        session["selected_ticket_days"] = {}
        flash("Paiement confirmé : vos billets sont dans Mon espace.", "succes")
        return redirect(url_for('preference.monEspace'))
    flash("Le paiement n'a pas pu être validé, veuillez réessayer.", "danger")
    return redirect(url_for('paiement.paiement'))
