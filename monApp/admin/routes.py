from flask import abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from . import admin_bp
from monApp.admin.forms import FormGroupe, FormHebergement
from monApp.app import db
from monApp.models import (Acheter, AvoirStyle, Composer, EstSimilaire, Evenement, Groupe, Hebergement, Loger,
                           MettreEnFavori, Participer, Spectateur)


def verifier_admin():
    """Arrête la requête avec une erreur 403 (accès interdit) si le visiteur n'est pas organisateur."""
    if not current_user.est_admin:
        abort(403)


@admin_bp.route('/admin/')
@login_required
def tableauDeBord():
    verifier_admin()
    nbGroupes = Groupe.query.count()
    nbEvenements = Evenement.query.count()
    nbSpectateurs = Spectateur.query.filter_by(est_admin=False).count()
    nbBillets = Acheter.query.count()
    return render_template("tableau_de_bord.html", title="Espace Administrateur", nbGroupes=nbGroupes,
                           nbEvenements=nbEvenements, nbSpectateurs=nbSpectateurs, nbBillets=nbBillets)


@admin_bp.route('/admin/groupes/')
@login_required
def getGroupes():
    verifier_admin()
    lesGroupes = Groupe.query.order_by(Groupe.nom_groupe).all()
    return render_template("groupes_list.html", title="Liste des artistes", groupes=lesGroupes)


@admin_bp.route('/admin/groupe/')
@login_required
def createGroupe():
    verifier_admin()
    unForm = FormGroupe()
    return render_template("groupe_create.html", title="Ajouter un groupe", createForm=unForm)


@admin_bp.route('/admin/groupe/insert/', methods=("POST",))
@login_required
def insertGroupe():
    verifier_admin()
    insertedGroupe = None
    unForm = FormGroupe()
    if unForm.validate_on_submit():
        arrivee = unForm.date_heure_arrivee.data
        depart = unForm.date_heure_depart.data
        #le groupe ne peut pas repartir avant d'être arrivé
        if arrivee is not None and depart is not None and depart < arrivee:
            unForm.date_heure_depart.errors.append("Le départ doit être après l'arrivée.")
            return render_template("groupe_create.html", title="Ajouter un groupe", createForm=unForm)
        insertedGroupe = Groupe(nom_groupe=unForm.nom_groupe.data, description=unForm.description.data,
                                liens_photos=unForm.liens_photos.data,
                                liens_reseaux_sociaux=unForm.liens_reseaux_sociaux.data,
                                liens_videos=unForm.liens_videos.data,
                                date_heure_arrivee=arrivee, date_heure_depart=depart)
        db.session.add(insertedGroupe)
        db.session.commit()
        #le style est enregistré dans AVOIR_STYLE, une fois que le groupe a son identifiant
        if unForm.style.data is not None:
            db.session.add(AvoirStyle(id_groupe=insertedGroupe.id_groupe, id_style=unForm.style.data.id_style))
            db.session.commit()
        flash("Le groupe " + insertedGroupe.nom_groupe + " a été ajouté.", "succes")
        return redirect(url_for('admin.getGroupes'))
    return render_template("groupe_create.html", title="Ajouter un groupe", createForm=unForm)


@admin_bp.route('/admin/groupes/<int:idG>/delete/')
@login_required
def deleteGroupe(idG):
    verifier_admin()
    unGroupe = db.session.get(Groupe, idG)
    if unGroupe is None:
        abort(404)
    unForm = FormGroupe(id_groupe=unGroupe.id_groupe, nom_groupe=unGroupe.nom_groupe)
    return render_template("groupe_delete.html", title="Supprimer un groupe", selectedGroupe=unGroupe,
                           deleteForm=unForm)


@admin_bp.route('/admin/groupe/erase/', methods=("POST",))
@login_required
def eraseGroupe():
    verifier_admin()
    deletedGroupe = None
    unForm = FormGroupe()
    #recherche du groupe à supprimer
    idG = int(unForm.id_groupe.data)
    deletedGroupe = db.session.get(Groupe, idG)
    if deletedGroupe is None:
        abort(404)
    #on supprime d'abord les lignes des autres tables qui font référence au groupe
    for uneTable in [Composer, AvoirStyle, Participer, Loger, MettreEnFavori]:
        uneTable.query.filter_by(id_groupe=idG).delete()
    EstSimilaire.query.filter_by(id_groupe=idG).delete()
    EstSimilaire.query.filter_by(id_groupe_similaire=idG).delete()
    #suppression
    db.session.delete(deletedGroupe)
    db.session.commit()
    flash("Le groupe " + deletedGroupe.nom_groupe + " a été supprimé.", "succes")
    return redirect(url_for('admin.getGroupes'))


@admin_bp.route('/admin/hebergements/')
@login_required
def getHebergements():
    verifier_admin()
    lesHebergements = Hebergement.query.order_by(Hebergement.nom_hebergement).all()
    return render_template("hebergements_list.html", title="Liste des hébergements", hebergements=lesHebergements)


@admin_bp.route('/admin/hebergement/')
@login_required
def createHebergement():
    verifier_admin()
    unForm = FormHebergement()
    return render_template("hebergement_create.html", title="Ajouter un hébergement", createForm=unForm)


@admin_bp.route('/admin/hebergement/insert/', methods=("POST",))
@login_required
def insertHebergement():
    verifier_admin()
    unForm = FormHebergement()
    if unForm.validate_on_submit():
        insertedHebergement = Hebergement(
            nom_hebergement=unForm.nom_hebergement.data,
            adresse=unForm.adresse.data,
            capacite_places_par_jour=unForm.capacite_places_par_jour.data,
        )
        db.session.add(insertedHebergement)
        db.session.commit()
        flash("L'hébergement " + insertedHebergement.nom_hebergement + " a été ajouté.", "succes")
        return redirect(url_for('admin.getHebergements'))
    return render_template("hebergement_create.html", title="Ajouter un hébergement", createForm=unForm)


@admin_bp.route('/admin/hebergements/<int:idH>/delete/')
@login_required
def deleteHebergement(idH):
    verifier_admin()
    unHebergement = db.session.get(Hebergement, idH)
    if unHebergement is None:
        abort(404)
    unForm = FormHebergement(id_hebergement=unHebergement.id_hebergement,
                             nom_hebergement=unHebergement.nom_hebergement)
    return render_template("hebergement_delete.html", title="Supprimer un hébergement",
                           selectedHebergement=unHebergement, deleteForm=unForm)


@admin_bp.route('/admin/hebergement/erase/', methods=("POST",))
@login_required
def eraseHebergement():
    verifier_admin()
    unForm = FormHebergement()
    idH = int(unForm.id_hebergement.data)
    deletedHebergement = db.session.get(Hebergement, idH)
    if deletedHebergement is None:
        abort(404)
    Loger.query.filter_by(id_hebergement=idH).delete()
    db.session.delete(deletedHebergement)
    db.session.commit()
    flash("L'hébergement " + deletedHebergement.nom_hebergement + " a été supprimé.", "succes")
    return redirect(url_for('admin.getHebergements'))
