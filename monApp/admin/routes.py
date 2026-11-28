from flask import abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from . import admin_bp
from monApp.admin.forms import FormGroupe
from monApp.app import db
from monApp.models import (Acheter, AvoirStyle, Composer, EstSimilaire, Evenement, Groupe, Loger, MettreEnFavori,
                           Participer, Spectateur)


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
