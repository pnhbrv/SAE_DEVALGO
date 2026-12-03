from datetime import datetime, time, timedelta
from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import func, or_
from . import admin_bp
from monApp.admin.forms import (FormAjoutBillet, FormEvenement, FormGroupe, FormHebergement, FormLogement,
                                FormSupprBillet)
from monApp.app import db
from monApp.models import (Acheter, AvoirStyle, DateAchat, DateNuit, Composer, EstSimilaire, Evenement, Groupe,
                           Hebergement, Journee, Loger, MettreEnFavori, Participer, PreInscrire, Spectateur, TypeBillet)

from monApp.recommandation import cache


def verifier_admin():
    """Arrête la requête avec une erreur 403 (accès interdit) si le visiteur n'est pas organisateur."""
    if not current_user.est_admin:
        abort(403)


@admin_bp.route('/admin/')
@login_required
def tableauDeBord():
    """Affiche le tableau de bord de l'administrateur."""
    verifier_admin()
    nbGroupes = Groupe.query.count()
    nbEvenements = Evenement.query.count()
    nbSpectateurs = Spectateur.query.filter_by(est_admin=False).count()
    nbBillets = Acheter.query.count()
    return render_template("tableau_de_bord.html",
                           title="Espace Administrateur",
                           nbGroupes=nbGroupes,
                           nbEvenements=nbEvenements,
                           nbSpectateurs=nbSpectateurs,
                           nbBillets=nbBillets)


@admin_bp.route('/admin/billets/')
@login_required
def getStatsBillets():
    """Affiche les ventes et les recettes par type de billet."""
    verifier_admin()
    # un type de billet sans vente apparaît quand même, avec 0 vendu (jointure externe)
    lesStats = (db.session.query(TypeBillet, func.count(Acheter.id_spectateur)).outerjoin(
        Acheter, Acheter.id_type_billet == TypeBillet.id_type_billet).group_by(TypeBillet.id_type_billet).order_by(
            TypeBillet.prix).all())
    lesLignes = [(unType, nb, unType.prix * nb) for unType, nb in lesStats]
    totalVendus = sum(nb for _, nb, _ in lesLignes)
    totalRecettes = sum(recette for _, _, recette in lesLignes)
    return render_template("billets_stats.html",
                           title="Statistiques des billets",
                           lignes=lesLignes,
                           totalVendus=totalVendus,
                           totalRecettes=totalRecettes)


@admin_bp.route('/admin/billets/spectateurs/')
@login_required
def rechercherSpectateurs():
    """Cherche des spectateurs par nom, prénom ou email."""
    verifier_admin()
    recherche = request.args.get('recherche', '').strip()
    lesSpectateurs = []
    if recherche:
        motif = '%' + recherche + '%'
        lesSpectateurs = (Spectateur.query.filter_by(est_admin=False).filter(
            or_(Spectateur.nom.ilike(motif), Spectateur.prenom.ilike(motif),
                Spectateur.email.ilike(motif))).order_by(Spectateur.nom, Spectateur.prenom).all())
    return render_template("billets_spectateurs.html",
                           title="Billets par spectateur",
                           recherche=recherche,
                           spectateurs=lesSpectateurs)


def charger_spectateur(idS):
    """Renvoie le spectateur demandé, ou une erreur 404 s'il est absent ou administrateur."""
    unSpectateur = db.session.get(Spectateur, idS)
    if unSpectateur is None or unSpectateur.est_admin:
        abort(404)
    return unSpectateur


@admin_bp.route('/admin/billets/spectateurs/<int:idS>/')
@login_required
def getBilletsSpectateur(idS):
    """Affiche les billets d'un spectateur."""
    verifier_admin()
    unSpectateur = charger_spectateur(idS)
    lesAchats = unSpectateur.achats.order_by(Acheter.date_achat).all()
    return render_template("billets_spectateur.html",
                           title="Billets de " + unSpectateur.prenom,
                           spectateur=unSpectateur,
                           achats=lesAchats,
                           ajoutForm=FormAjoutBillet(),
                           supprForm=FormSupprBillet())


@admin_bp.route('/admin/billets/spectateurs/<int:idS>/ajouter/', methods=("POST", ))
@login_required
def ajouterBillet(idS):
    """Ajoute un billet à un spectateur."""
    verifier_admin()
    charger_spectateur(idS)
    unForm = FormAjoutBillet()
    if unForm.validate_on_submit():
        # même principe qu'au paiement : la date d'achat fait partie de la clé,
        # on décale d'une seconde si elle existe déjà
        dateAchat = datetime.now().replace(microsecond=0)
        while db.session.get(DateAchat, dateAchat) is not None:
            dateAchat += timedelta(seconds=1)
        db.session.add(DateAchat(date_achat=dateAchat))
        db.session.add(
            Acheter(id_spectateur=idS, id_type_billet=unForm.type_billet.data.id_type_billet, date_achat=dateAchat))
        db.session.commit()
        flash("Le billet " + unForm.type_billet.data.libelle + " a été ajouté.", "succes")
    else:
        flash("Choisissez un type de billet.", "danger")
    return redirect(url_for('admin.getBilletsSpectateur', idS=idS))


@admin_bp.route('/admin/billets/spectateurs/<int:idS>/supprimer/', methods=("POST", ))
@login_required
def supprimerBillet(idS):
    """Supprime un billet d'un spectateur."""
    verifier_admin()
    charger_spectateur(idS)
    unForm = FormSupprBillet()
    try:
        dateAchat = datetime.fromisoformat(unForm.date_achat.data)
        idType = int(unForm.id_type_billet.data)
    except (TypeError, ValueError):
        abort(400)
    unAchat = db.session.get(Acheter, (idS, idType, dateAchat))
    if unAchat is None:
        abort(404)
    db.session.delete(unAchat)
    db.session.commit()
    flash("Le billet a été supprimé.", "succes")
    return redirect(url_for('admin.getBilletsSpectateur', idS=idS))


@admin_bp.route('/admin/groupes/')
@login_required
def getGroupes():
    """Affiche la liste des groupes."""
    verifier_admin()
    lesGroupes = Groupe.query.order_by(Groupe.nom_groupe).all()
    return render_template("groupes_list.html", title="Liste des artistes", groupes=lesGroupes)


@admin_bp.route('/admin/groupe/')
@login_required
def createGroupe():
    """Affiche le formulaire d'ajout d'un groupe."""
    verifier_admin()
    unForm = FormGroupe()
    return render_template("groupe_create.html", title="Ajouter un groupe", createForm=unForm)


@admin_bp.route('/admin/groupe/insert/', methods=("POST", ))
@login_required
def insertGroupe():
    """Enregistre un nouveau groupe."""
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
        insertedGroupe = Groupe(nom_groupe=unForm.nom_groupe.data,
                                description=unForm.description.data,
                                liens_photos=unForm.liens_photos.data,
                                liens_reseaux_sociaux=unForm.liens_reseaux_sociaux.data,
                                liens_videos=unForm.liens_videos.data,
                                date_heure_arrivee=arrivee,
                                date_heure_depart=depart)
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
    """Affiche le formulaire de modification d'un groupe."""
    verifier_admin()
    unGroupe = db.session.get(Groupe, idG)
    if unGroupe is None:
        abort(404)
    unForm = FormGroupe(id_groupe=unGroupe.id_groupe,
                        nom_groupe=unGroupe.nom_groupe,
                        description=unGroupe.description,
                        liens_photos=unGroupe.liens_photos,
                        liens_reseaux_sociaux=unGroupe.liens_reseaux_sociaux,
                        liens_videos=unGroupe.liens_videos,
                        date_heure_arrivee=unGroupe.date_heure_arrivee,
                        date_heure_depart=unGroupe.date_heure_depart)
    return render_template("groupe_update.html", title="Modifier un groupe", selectedGroupe=unGroupe, updateForm=unForm)


@admin_bp.route('/admin/groupe/save/', methods=("POST", ))
@login_required
def saveGroupe():
    """Enregistre les modifications d'un groupe."""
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
            return render_template("groupe_update.html",
                                   title="Modifier un groupe",
                                   selectedGroupe=updatedGroupe,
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
        #le style du groupe compte dans le score de ses concerts : les recommandations ne sont plus à jour
        cache.invalider()
        flash("Le groupe " + updatedGroupe.nom_groupe + " a été modifié.", "succes")
        return redirect(url_for('admin.getGroupes'))
    return render_template("groupe_update.html",
                           title="Modifier un groupe",
                           selectedGroupe=updatedGroupe,
                           updateForm=unForm)


@admin_bp.route('/admin/groupes/<int:idG>/delete/')
@login_required
def deleteGroupe(idG):
    """Affiche la confirmation de suppression d'un groupe."""
    verifier_admin()
    unGroupe = db.session.get(Groupe, idG)
    if unGroupe is None:
        abort(404)
    unForm = FormGroupe(id_groupe=unGroupe.id_groupe, nom_groupe=unGroupe.nom_groupe)
    return render_template("groupe_delete.html",
                           title="Supprimer un groupe",
                           selectedGroupe=unGroupe,
                           deleteForm=unForm)


@admin_bp.route('/admin/groupe/erase/', methods=("POST", ))
@login_required
def eraseGroupe():
    """Supprime un groupe et ses liaisons."""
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
    #les concerts du groupe ont disparu de la programmation : les recommandations ne sont plus à jour
    cache.invalider()
    flash("Le groupe " + deletedGroupe.nom_groupe + " a été supprimé.", "succes")
    return redirect(url_for('admin.getGroupes'))


@admin_bp.route('/admin/hebergements/')
@login_required
def getHebergements():
    """Affiche la liste des hébergements."""
    verifier_admin()
    lesHebergements = Hebergement.query.order_by(Hebergement.nom_hebergement).all()
    return render_template("hebergements_list.html", title="Liste des hébergements", hebergements=lesHebergements)


@admin_bp.route('/admin/hebergement/')
@login_required
def createHebergement():
    """Affiche le formulaire d'ajout d'un hébergement."""
    verifier_admin()
    unForm = FormHebergement()
    return render_template("hebergement_create.html", title="Ajouter un hébergement", createForm=unForm)


@admin_bp.route('/admin/hebergement/insert/', methods=("POST", ))
@login_required
def insertHebergement():
    """Enregistre un nouvel hébergement."""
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
    """Affiche la confirmation de suppression d'un hébergement."""
    verifier_admin()
    unHebergement = db.session.get(Hebergement, idH)
    if unHebergement is None:
        abort(404)
    unForm = FormHebergement(id_hebergement=unHebergement.id_hebergement, nom_hebergement=unHebergement.nom_hebergement)
    return render_template("hebergement_delete.html",
                           title="Supprimer un hébergement",
                           selectedHebergement=unHebergement,
                           deleteForm=unForm)


@admin_bp.route('/admin/hebergement/erase/', methods=("POST", ))
@login_required
def eraseHebergement():
    """Supprime un hébergement et ses logements."""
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


def places_occupees(idH, date_nuit):
    """Nombre de places déjà attribuées dans un hébergement pour une nuit."""
    total = 0
    for unLogement in Loger.query.filter_by(id_hebergement=idH, date_nuit=date_nuit).all():
        total = total + unLogement.nb_places_necessaires
    return total


def remplissage(idH):
    """Pour chaque nuit du festival : la date et le nombre de places déjà prises dans l'hébergement."""
    lesNuits = []
    for uneNuit in DateNuit.query.order_by(DateNuit.date_nuit).all():
        lesNuits.append([uneNuit.date_nuit, places_occupees(idH, uneNuit.date_nuit)])
    return lesNuits


@admin_bp.route('/admin/hebergements/<int:idH>/logement/')
@login_required
def createLogement(idH):
    """Affiche le formulaire d'attribution d'un hébergement."""
    verifier_admin()
    unHebergement = db.session.get(Hebergement, idH)
    if unHebergement is None:
        abort(404)
    unForm = FormLogement(id_hebergement=unHebergement.id_hebergement)
    return render_template("logement_create.html",
                           title="Attribuer un hébergement",
                           selectedHebergement=unHebergement,
                           createForm=unForm,
                           nuits=remplissage(idH))


@admin_bp.route('/admin/logement/insert/', methods=("POST", ))
@login_required
def insertLogement():
    """Enregistre le logement d'un groupe pour une nuit."""
    verifier_admin()
    insertedLogement = None
    unForm = FormLogement()
    #recherche de l'hébergement choisi
    idH = int(unForm.id_hebergement.data)
    unHebergement = db.session.get(Hebergement, idH)
    if unHebergement is None:
        abort(404)
    if unForm.validate_on_submit():
        unGroupe = unForm.groupe.data
        nuit = unForm.date_nuit.data
        places = unForm.nb_places_necessaires.data
        #le groupe ne peut pas être logé deux fois au même endroit la même nuit
        if db.session.get(Loger, (unGroupe.id_groupe, idH, nuit)) is not None:
            unForm.groupe.errors.append("Ce groupe est déjà logé ici cette nuit-là.")
            return render_template("logement_create.html",
                                   title="Attribuer un hébergement",
                                   selectedHebergement=unHebergement,
                                   createForm=unForm,
                                   nuits=remplissage(idH))
        #on ne dépasse pas le nombre de places de l'hébergement pour cette nuit
        placesLibres = unHebergement.capacite_places_par_jour - places_occupees(idH, nuit)
        if places > placesLibres:
            unForm.nb_places_necessaires.errors.append("Il ne reste que " + str(placesLibres) +
                                                       " place(s) libre(s) cette nuit-là.")
            return render_template("logement_create.html",
                                   title="Attribuer un hébergement",
                                   selectedHebergement=unHebergement,
                                   createForm=unForm,
                                   nuits=remplissage(idH))
        #la nuit doit exister dans DATE_NUIT pour respecter la clé étrangère
        if db.session.get(DateNuit, nuit) is None:
            db.session.add(DateNuit(date_nuit=nuit))
        insertedLogement = Loger(id_groupe=unGroupe.id_groupe,
                                 id_hebergement=idH,
                                 date_nuit=nuit,
                                 nb_places_necessaires=places)
        db.session.add(insertedLogement)
        db.session.commit()
        flash(
            "Le groupe " + unGroupe.nom_groupe + " est logé à " + unHebergement.nom_hebergement + " la nuit du " +
            nuit.strftime('%d/%m/%Y') + ".", "succes")
        return redirect(url_for('admin.getHebergements'))
    return render_template("logement_create.html",
                           title="Attribuer un hébergement",
                           selectedHebergement=unHebergement,
                           createForm=unForm,
                           nuits=remplissage(idH))


def journee_de(debut):
    """Renvoie la journée du festival d'un événement, et la crée si elle n'existe pas encore."""
    date_jour = debut.date()
    #une journée va de 14h à 4h : un concert à 1h du matin appartient à la journée de la veille
    if debut.time() < time(4, 0):
        date_jour = date_jour - timedelta(days=1)
    if db.session.get(Journee, date_jour) is None:
        db.session.add(Journee(date_jour=date_jour, heure_debut_officielle=time(14, 0), heure_fin_officielle=time(4,
                                                                                                                  0)))
        db.session.commit()
    return date_jour


@admin_bp.route('/admin/evenements/')
@login_required
def getEvenements():
    """Affiche la liste des événements."""
    verifier_admin()
    lesEvenements = Evenement.query.order_by(Evenement.date_heure_debut).all()
    return render_template("admin_evenements_list.html", title="Liste des événements", evenements=lesEvenements)


@admin_bp.route('/admin/evenement/')
@login_required
def createEvenement():
    """Affiche le formulaire d'ajout d'un événement."""
    verifier_admin()
    unForm = FormEvenement()
    return render_template("evenement_create.html", title="Ajouter un événement", createForm=unForm)


def verifier_programmation_evenement(unForm, idE=None, groupes_existants=None):
    """Vérifie les contraintes de programmation (lieu, arrivée/départ et temps entre deux concerts d'un groupe)."""
    debut = unForm.date_heure_debut.data
    duree = unForm.duree.data
    montage = unForm.temps_montage.data or 0
    demontage = unForm.temps_demontage.data or 0
    id_lieu = unForm.lieu.data.id_lieu
    valide = True

    # 1. Pas deux événements en même temps dans un même lieu (montage et démontage compris)
    debut_occ = debut - timedelta(minutes=montage)
    fin_occ = debut + timedelta(minutes=duree + demontage)
    for unExistant in Evenement.query.filter_by(id_lieu=id_lieu).all():
        if idE is not None and unExistant.id_evenement == idE:
            continue
        existant_debut = unExistant.date_heure_debut - timedelta(minutes=unExistant.temps_montage or 0)
        existant_fin = unExistant.date_heure_debut + timedelta(minutes=unExistant.duree +
                                                               (unExistant.temps_demontage or 0))
        if debut_occ < existant_fin and fin_occ > existant_debut:
            unForm.lieu.errors.append("Un autre événement occupe déjà ce lieu sur ce créneau.")
            valide = False
            break

    # Groupes concernés : le groupe choisi dans le formulaire, ou ceux déjà liés en modification
    les_groupes = [unForm.groupe.data] if unForm.groupe.data is not None else (groupes_existants or [])
    fin_concert = debut + timedelta(minutes=duree)
    for unGroupe in les_groupes:
        # 2. Le groupe doit être arrivé avant le début et repartir après la fin
        if unGroupe.date_heure_arrivee is not None and unGroupe.date_heure_arrivee > debut:
            unForm.date_heure_debut.errors.append(
                f"Le groupe {unGroupe.nom_groupe} n'est pas encore arrivé à cette heure.")
            valide = False
        if unGroupe.date_heure_depart is not None and unGroupe.date_heure_depart < fin_concert:
            unForm.date_heure_debut.errors.append(
                f"Le groupe {unGroupe.nom_groupe} repart avant la fin de l'événement.")
            valide = False

        # 3. Assez de temps entre deux concerts d'un même groupe (démontage + montage compris)
        for unePart in unGroupe.participations.all():
            if idE is not None and unePart.id_evenement == idE:
                continue
            existant = unePart.evenement
            if existant.date_heure_debut <= debut:
                fin_repos = existant.date_heure_debut + timedelta(minutes=existant.duree +
                                                                  (existant.temps_demontage or 0) + montage)
                conflit = fin_repos > debut
            else:
                fin_repos = debut + timedelta(minutes=duree + demontage + (existant.temps_montage or 0))
                conflit = fin_repos > existant.date_heure_debut
            if conflit:
                unForm.date_heure_debut.errors.append(
                    f"Le groupe {unGroupe.nom_groupe} n'a pas assez de temps entre deux événements.")
                valide = False
                break

    return valide


@admin_bp.route('/admin/evenement/insert/', methods=("POST", ))
@login_required
def insertEvenement():
    """Enregistre un nouvel événement."""
    verifier_admin()
    unForm = FormEvenement()
    if unForm.validate_on_submit():
        if not verifier_programmation_evenement(unForm):
            return render_template("evenement_create.html", title="Ajouter un événement", createForm=unForm)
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
            db.session.add(
                Participer(id_groupe=unForm.groupe.data.id_groupe, id_evenement=insertedEvenement.id_evenement))
            db.session.commit()
        #la programmation a changé : les recommandations déjà calculées ne sont plus à jour
        cache.invalider()

        flash("L'événement " + insertedEvenement.titre + " a été ajouté.", "succes")
        return redirect(url_for('admin.getEvenements'))
    return render_template("evenement_create.html", title="Ajouter un événement", createForm=unForm)


@admin_bp.route('/admin/evenements/<int:idE>/update/')
@login_required
def updateEvenement(idE):
    """Affiche le formulaire de modification d'un événement."""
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
    unForm = FormEvenement(id_evenement=unEvenement.id_evenement,
                           titre=unEvenement.titre,
                           type_evenement=unEvenement.type_evenement,
                           date_heure_debut=unEvenement.date_heure_debut,
                           duree=unEvenement.duree,
                           lieu=unEvenement.lieu,
                           est_gratuit=gratuit,
                           est_public=public,
                           temps_montage=unEvenement.temps_montage,
                           temps_demontage=unEvenement.temps_demontage)
    return render_template("evenement_update.html",
                           title="Modifier un événement",
                           selectedEvenement=unEvenement,
                           updateForm=unForm)


@admin_bp.route('/admin/evenement/save/', methods=("POST", ))
@login_required
def saveEvenement():
    """Enregistre les modifications d'un événement."""
    verifier_admin()
    updatedEvenement = None
    unForm = FormEvenement()
    #recherche de l'événement à modifier
    idE = int(unForm.id_evenement.data)
    updatedEvenement = db.session.get(Evenement, idE)
    if updatedEvenement is None:
        abort(404)
    if unForm.validate_on_submit():
        groupes_actuels = [p.groupe for p in updatedEvenement.participations.all()]
        if not verifier_programmation_evenement(unForm, idE=idE, groupes_existants=groupes_actuels):
            return render_template("evenement_update.html",
                                   title="Modifier un événement",
                                   selectedEvenement=updatedEvenement,
                                   updateForm=unForm)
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
        #la programmation a changé : les recommandations déjà calculées ne sont plus à jour
        cache.invalider()
        flash("L'événement " + updatedEvenement.titre + " a été modifié.", "succes")
        return redirect(url_for('admin.getEvenements'))
    return render_template("evenement_update.html",
                           title="Modifier un événement",
                           selectedEvenement=updatedEvenement,
                           updateForm=unForm)


@admin_bp.route('/admin/evenements/<int:idE>/delete/')
@login_required
def deleteEvenement(idE):
    """Affiche la confirmation de suppression d'un événement."""
    verifier_admin()
    unEvenement = db.session.get(Evenement, idE)
    if unEvenement is None:
        abort(404)
    unForm = FormEvenement(id_evenement=unEvenement.id_evenement, titre=unEvenement.titre)
    return render_template("evenement_delete.html",
                           title="Supprimer un événement",
                           selectedEvenement=unEvenement,
                           deleteForm=unForm)


@admin_bp.route('/admin/evenement/erase/', methods=("POST", ))
@login_required
def eraseEvenement():
    """Supprime un événement et ses liaisons."""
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
    #la programmation a changé : les recommandations déjà calculées ne sont plus à jour
    cache.invalider()
    flash("L'événement " + deletedEvenement.titre + " a été supprimé.", "succes")
    return redirect(url_for('admin.getEvenements'))


@admin_bp.route('/admin/preinscriptions/')
@login_required
def getPreinscriptions():
    """Affiche la liste des pré-inscriptions."""
    verifier_admin()
    lesPreinscriptions = (PreInscrire.query.join(Evenement, PreInscrire.id_evenement == Evenement.id_evenement).join(
        Spectateur,
        PreInscrire.id_spectateur == Spectateur.id_spectateur).order_by(Evenement.date_heure_debut, Spectateur.nom,
                                                                        Spectateur.prenom).all())
    return render_template("preinscriptions_list.html",
                           title="Liste des pré-inscrits",
                           preinscriptions=lesPreinscriptions)
