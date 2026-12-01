from datetime import time, timedelta
from flask import abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from . import admin_bp
from monApp.admin.forms import FormEvenement, FormGroupe, FormHebergement
from monApp.app import db
from monApp.models import (Acheter, AvoirStyle, Composer, EstSimilaire, Evenement, Groupe, Hebergement, Journee,
                           Loger, MettreEnFavori, Participer, PreInscrire, Spectateur)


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


@admin_bp.route('/admin/groupes/<int:idG>/update/')
@login_required
def updateGroupe(idG):
    verifier_admin()
    unGroupe = db.session.get(Groupe, idG)
    if unGroupe is None:
        abort(404)
    unForm = FormGroupe(id_groupe=unGroupe.id_groupe, nom_groupe=unGroupe.nom_groupe,
                        description=unGroupe.description, liens_photos=unGroupe.liens_photos,
                        liens_reseaux_sociaux=unGroupe.liens_reseaux_sociaux, liens_videos=unGroupe.liens_videos,
                        date_heure_arrivee=unGroupe.date_heure_arrivee, date_heure_depart=unGroupe.date_heure_depart)
    return render_template("groupe_update.html", title="Modifier un groupe", selectedGroupe=unGroupe,
                           updateForm=unForm)


@admin_bp.route('/admin/groupe/save/', methods=("POST",))
@login_required
def saveGroupe():
    verifier_admin()
    updatedGroupe = None
    unForm = FormGroupe()
    #recherche du groupe à modifier
    idG = int(unForm.id_groupe.data)
    updatedGroupe = db.session.get(Groupe, idG)
    if updatedGroupe is None:
        abort(404)
    if unForm.validate_on_submit():
        arrivee = unForm.date_heure_arrivee.data
        depart = unForm.date_heure_depart.data
        #le groupe ne peut pas repartir avant d'être arrivé
        if arrivee is not None and depart is not None and depart < arrivee:
            unForm.date_heure_depart.errors.append("Le départ doit être après l'arrivée.")
            return render_template("groupe_update.html", title="Modifier un groupe", selectedGroupe=updatedGroupe,
                                   updateForm=unForm)
        updatedGroupe.nom_groupe = unForm.nom_groupe.data
        updatedGroupe.description = unForm.description.data
        updatedGroupe.liens_photos = unForm.liens_photos.data
        updatedGroupe.liens_reseaux_sociaux = unForm.liens_reseaux_sociaux.data
        updatedGroupe.liens_videos = unForm.liens_videos.data
        updatedGroupe.date_heure_arrivee = arrivee
        updatedGroupe.date_heure_depart = depart
        #si un style est choisi, il remplace les anciens ; sinon on garde les styles actuels
        if unForm.style.data is not None:
            AvoirStyle.query.filter_by(id_groupe=idG).delete()
            db.session.add(AvoirStyle(id_groupe=idG, id_style=unForm.style.data.id_style))
        db.session.commit()
        flash("Le groupe " + updatedGroupe.nom_groupe + " a été modifié.", "succes")
        return redirect(url_for('admin.getGroupes'))
    return render_template("groupe_update.html", title="Modifier un groupe", selectedGroupe=updatedGroupe,
                           updateForm=unForm)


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


def journee_de(debut):
    """Renvoie la journée du festival d'un événement, et la crée si elle n'existe pas encore."""
    date_jour = debut.date()
    #une journée va de 14h à 4h : un concert à 1h du matin appartient à la journée de la veille
    if debut.time() < time(4, 0):
        date_jour = date_jour - timedelta(days=1)
    if db.session.get(Journee, date_jour) is None:
        db.session.add(Journee(date_jour=date_jour, heure_debut_officielle=time(14, 0),
                               heure_fin_officielle=time(4, 0)))
        db.session.commit()
    return date_jour


@admin_bp.route('/admin/evenements/')
@login_required
def getEvenements():
    verifier_admin()
    lesEvenements = Evenement.query.order_by(Evenement.date_heure_debut).all()
    return render_template("admin_evenements_list.html", title="Liste des événements", evenements=lesEvenements)


@admin_bp.route('/admin/evenement/')
@login_required
def createEvenement():
    verifier_admin()
    unForm = FormEvenement()
    return render_template("evenement_create.html", title="Ajouter un événement", createForm=unForm)


@admin_bp.route('/admin/evenement/insert/', methods=("POST",))
@login_required
def insertEvenement():
    verifier_admin()
    unForm = FormEvenement()
    if unForm.validate_on_submit():
        debut = unForm.date_heure_debut.data
        date_jour = journee_de(debut)

        insertedEvenement = Evenement(
            titre=unForm.titre.data,
            type_evenement=unForm.type_evenement.data,
            date_heure_debut=debut,
            duree=unForm.duree.data,
            temps_montage=unForm.temps_montage.data,
            temps_demontage=unForm.temps_demontage.data,
            est_gratuit=(unForm.est_gratuit.data == '1'),
            est_public=(unForm.est_public.data == '1'),
            date_jour=date_jour,
            id_lieu=unForm.lieu.data.id_lieu,
        )
        db.session.add(insertedEvenement)
        db.session.commit()

        if unForm.groupe.data is not None:
            db.session.add(Participer(id_groupe=unForm.groupe.data.id_groupe,
                                      id_evenement=insertedEvenement.id_evenement))
            db.session.commit()

        flash("L'événement " + insertedEvenement.titre + " a été ajouté.", "succes")
        return redirect(url_for('admin.getEvenements'))
    return render_template("evenement_create.html", title="Ajouter un événement", createForm=unForm)


@admin_bp.route('/admin/evenements/<int:idE>/update/')
@login_required
def updateEvenement(idE):
    verifier_admin()
    unEvenement = db.session.get(Evenement, idE)
    if unEvenement is None:
        abort(404)
    gratuit = '0'
    if unEvenement.est_gratuit:
        gratuit = '1'
    public = '0'
    if unEvenement.est_public:
        public = '1'
    unForm = FormEvenement(id_evenement=unEvenement.id_evenement, titre=unEvenement.titre,
                           type_evenement=unEvenement.type_evenement, date_heure_debut=unEvenement.date_heure_debut,
                           duree=unEvenement.duree, lieu=unEvenement.lieu, est_gratuit=gratuit, est_public=public,
                           temps_montage=unEvenement.temps_montage, temps_demontage=unEvenement.temps_demontage)
    return render_template("evenement_update.html", title="Modifier un événement", selectedEvenement=unEvenement,
                           updateForm=unForm)


@admin_bp.route('/admin/evenement/save/', methods=("POST",))
@login_required
def saveEvenement():
    verifier_admin()
    updatedEvenement = None
    unForm = FormEvenement()
    #recherche de l'événement à modifier
    idE = int(unForm.id_evenement.data)
    updatedEvenement = db.session.get(Evenement, idE)
    if updatedEvenement is None:
        abort(404)
    if unForm.validate_on_submit():
        updatedEvenement.titre = unForm.titre.data
        updatedEvenement.type_evenement = unForm.type_evenement.data
        updatedEvenement.date_heure_debut = unForm.date_heure_debut.data
        updatedEvenement.date_jour = journee_de(unForm.date_heure_debut.data)
        updatedEvenement.duree = unForm.duree.data
        updatedEvenement.temps_montage = unForm.temps_montage.data
        updatedEvenement.temps_demontage = unForm.temps_demontage.data
        updatedEvenement.est_gratuit = (unForm.est_gratuit.data == '1')
        updatedEvenement.est_public = (unForm.est_public.data == '1')
        updatedEvenement.id_lieu = unForm.lieu.data.id_lieu
        #si un groupe est choisi, il remplace les anciens ; sinon on garde les groupes actuels
        if unForm.groupe.data is not None:
            Participer.query.filter_by(id_evenement=idE).delete()
            db.session.add(Participer(id_groupe=unForm.groupe.data.id_groupe, id_evenement=idE))
        db.session.commit()
        flash("L'événement " + updatedEvenement.titre + " a été modifié.", "succes")
        return redirect(url_for('admin.getEvenements'))
    return render_template("evenement_update.html", title="Modifier un événement", selectedEvenement=updatedEvenement,
                           updateForm=unForm)


@admin_bp.route('/admin/evenements/<int:idE>/delete/')
@login_required
def deleteEvenement(idE):
    verifier_admin()
    unEvenement = db.session.get(Evenement, idE)
    if unEvenement is None:
        abort(404)
    unForm = FormEvenement(id_evenement=unEvenement.id_evenement, titre=unEvenement.titre)
    return render_template("evenement_delete.html", title="Supprimer un événement",
                           selectedEvenement=unEvenement, deleteForm=unForm)


@admin_bp.route('/admin/evenement/erase/', methods=("POST",))
@login_required
def eraseEvenement():
    verifier_admin()
    unForm = FormEvenement()
    idE = int(unForm.id_evenement.data)
    deletedEvenement = db.session.get(Evenement, idE)
    if deletedEvenement is None:
        abort(404)
    for uneTable in [Participer, PreInscrire]:
        uneTable.query.filter_by(id_evenement=idE).delete()
    db.session.delete(deletedEvenement)
    db.session.commit()
    flash("L'événement " + deletedEvenement.titre + " a été supprimé.", "succes")
    return redirect(url_for('admin.getEvenements'))


@admin_bp.route('/admin/preinscriptions/')
@login_required
def getPreinscriptions():
    verifier_admin()
    lesPreinscriptions = (PreInscrire.query
                          .join(Evenement, PreInscrire.id_evenement == Evenement.id_evenement)
                          .join(Spectateur, PreInscrire.id_spectateur == Spectateur.id_spectateur)
                          .order_by(Evenement.date_heure_debut, Spectateur.nom, Spectateur.prenom)
                          .all())
    return render_template("preinscriptions_list.html", title="Liste des pré-inscrits",
                           preinscriptions=lesPreinscriptions)

