"""Modèles de la base de données."""
from flask_login import UserMixin
from .app import db, login_manager


class Membre(db.Model):
    """Modèle Membre de la base de données."""
    id_membre = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    prenom = db.Column(db.String(100), nullable=False)

    def __init__(self, nom=None, prenom=None):
        """Initialise un objet Membre."""
        self.nom = nom
        self.prenom = prenom

    def getIdMembre(self):
        """Renvoie l'attribut id_membre."""
        return self.id_membre

    def setIdMembre(self, id_membre):
        """Modifie l'attribut id_membre."""
        self.id_membre = id_membre

    def getNom(self):
        """Renvoie l'attribut nom."""
        return self.nom

    def setNom(self, nom):
        """Modifie l'attribut nom."""
        self.nom = nom

    def getPrenom(self):
        """Renvoie l'attribut prenom."""
        return self.prenom

    def setPrenom(self, prenom):
        """Modifie l'attribut prenom."""
        self.prenom = prenom

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<Membre (%s) %s>" % (self.id_membre, self.nom)


class Instrument(db.Model):
    """Modèle Instrument de la base de données."""
    id_instrument = db.Column(db.Integer, primary_key=True)
    libelle_instrument = db.Column(db.String(100), nullable=False)

    def __init__(self, libelle_instrument=None):
        """Initialise un objet Instrument."""
        self.libelle_instrument = libelle_instrument

    def getIdInstrument(self):
        """Renvoie l'attribut id_instrument."""
        return self.id_instrument

    def setIdInstrument(self, id_instrument):
        """Modifie l'attribut id_instrument."""
        self.id_instrument = id_instrument

    def getLibelleInstrument(self):
        """Renvoie l'attribut libelle_instrument."""
        return self.libelle_instrument

    def setLibelleInstrument(self, libelle_instrument):
        """Modifie l'attribut libelle_instrument."""
        self.libelle_instrument = libelle_instrument

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<Instrument (%s) %s>" % (self.id_instrument, self.libelle_instrument)


class Groupe(db.Model):
    """Modèle Groupe de la base de données."""
    id_groupe = db.Column(db.Integer, primary_key=True)
    nom_groupe = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    liens_photos = db.Column(db.Text)
    liens_reseaux_sociaux = db.Column(db.Text)
    liens_videos = db.Column(db.Text)
    date_heure_arrivee = db.Column(db.DateTime)
    date_heure_depart = db.Column(db.DateTime)

    def __init__(self,
                 nom_groupe=None,
                 description=None,
                 liens_photos=None,
                 liens_reseaux_sociaux=None,
                 liens_videos=None,
                 date_heure_arrivee=None,
                 date_heure_depart=None):
        """Initialise un objet Groupe."""
        self.nom_groupe = nom_groupe
        self.description = description
        self.liens_photos = liens_photos
        self.liens_reseaux_sociaux = liens_reseaux_sociaux
        self.liens_videos = liens_videos
        self.date_heure_arrivee = date_heure_arrivee
        self.date_heure_depart = date_heure_depart

    def getIdGroupe(self):
        """Renvoie l'attribut id_groupe."""
        return self.id_groupe

    def setIdGroupe(self, id_groupe):
        """Modifie l'attribut id_groupe."""
        self.id_groupe = id_groupe

    def getNomGroupe(self):
        """Renvoie l'attribut nom_groupe."""
        return self.nom_groupe

    def setNomGroupe(self, nom_groupe):
        """Modifie l'attribut nom_groupe."""
        self.nom_groupe = nom_groupe

    def getDescription(self):
        """Renvoie l'attribut description."""
        return self.description

    def setDescription(self, description):
        """Modifie l'attribut description."""
        self.description = description

    def getLiensPhotos(self):
        """Renvoie l'attribut liens_photos."""
        return self.liens_photos

    def setLiensPhotos(self, liens_photos):
        """Modifie l'attribut liens_photos."""
        self.liens_photos = liens_photos

    def getLiensReseauxSociaux(self):
        """Renvoie l'attribut liens_reseaux_sociaux."""
        return self.liens_reseaux_sociaux

    def setLiensReseauxSociaux(self, liens_reseaux_sociaux):
        """Modifie l'attribut liens_reseaux_sociaux."""
        self.liens_reseaux_sociaux = liens_reseaux_sociaux

    def getLiensVideos(self):
        """Renvoie l'attribut liens_videos."""
        return self.liens_videos

    def setLiensVideos(self, liens_videos):
        """Modifie l'attribut liens_videos."""
        self.liens_videos = liens_videos

    def getDateHeureArrivee(self):
        """Renvoie l'attribut date_heure_arrivee."""
        return self.date_heure_arrivee

    def setDateHeureArrivee(self, date_heure_arrivee):
        """Modifie l'attribut date_heure_arrivee."""
        self.date_heure_arrivee = date_heure_arrivee

    def getDateHeureDepart(self):
        """Renvoie l'attribut date_heure_depart."""
        return self.date_heure_depart

    def setDateHeureDepart(self, date_heure_depart):
        """Modifie l'attribut date_heure_depart."""
        self.date_heure_depart = date_heure_depart

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<Groupe (%s) %s>" % (self.id_groupe, self.nom_groupe)


class StyleMusical(db.Model):
    """Modèle StyleMusical de la base de données."""
    __tablename__ = "style_musical"
    id_style = db.Column(db.Integer, primary_key=True)
    libelle_style = db.Column(db.String(100), nullable=False)
    id_style_parent = db.Column(db.Integer, db.ForeignKey("style_musical.id_style"))

    def __init__(self, libelle_style=None, id_style_parent=None):
        """Initialise un objet StyleMusical."""
        self.libelle_style = libelle_style
        self.id_style_parent = id_style_parent

    def getIdStyle(self):
        """Renvoie l'attribut id_style."""
        return self.id_style

    def setIdStyle(self, id_style):
        """Modifie l'attribut id_style."""
        self.id_style = id_style

    def getLibelleStyle(self):
        """Renvoie l'attribut libelle_style."""
        return self.libelle_style

    def setLibelleStyle(self, libelle_style):
        """Modifie l'attribut libelle_style."""
        self.libelle_style = libelle_style

    def getIdStyleParent(self):
        """Renvoie l'attribut id_style_parent."""
        return self.id_style_parent

    def setIdStyleParent(self, id_style_parent):
        """Modifie l'attribut id_style_parent."""
        self.id_style_parent = id_style_parent

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<StyleMusical (%s) %s>" % (self.id_style, self.libelle_style)


# Nombre de jours d'accès des pass dont le premier jour se choisit à l'achat.
# Les autres pass (festival entier) n'y figurent pas : pas de jour à choisir.
JOURS_PAR_PASS = {"Pass 1 jour": 1, "Pass 2 jours": 2, "Pass étudiant": 1}


class TypeBillet(db.Model):
    """Modèle TypeBillet de la base de données."""
    __tablename__ = "type_billet"
    id_type_billet = db.Column(db.Integer, primary_key=True)
    libelle = db.Column(db.String(100), nullable=False)
    prix = db.Column(db.Numeric(10, 2), nullable=False)

    def __init__(self, libelle=None, prix=None):
        """Initialise un objet TypeBillet."""
        self.libelle = libelle
        self.prix = prix

    def getIdTypeBillet(self):
        """Renvoie l'attribut id_type_billet."""
        return self.id_type_billet

    def setIdTypeBillet(self, id_type_billet):
        """Modifie l'attribut id_type_billet."""
        self.id_type_billet = id_type_billet

    def getLibelle(self):
        """Renvoie l'attribut libelle."""
        return self.libelle

    def setLibelle(self, libelle):
        """Modifie l'attribut libelle."""
        self.libelle = libelle

    def getPrix(self):
        """Renvoie l'attribut prix."""
        return self.prix

    def setPrix(self, prix):
        """Modifie l'attribut prix."""
        self.prix = prix

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<TypeBillet (%s) %s>" % (self.id_type_billet, self.libelle)


class Journee(db.Model):
    """Modèle Journee de la base de données."""
    date_jour = db.Column(db.Date, primary_key=True)
    heure_debut_officielle = db.Column(db.Time, nullable=False)
    heure_fin_officielle = db.Column(db.Time, nullable=False)

    def __init__(self, date_jour=None, heure_debut_officielle=None, heure_fin_officielle=None):
        """Initialise un objet Journee."""
        self.date_jour = date_jour
        self.heure_debut_officielle = heure_debut_officielle
        self.heure_fin_officielle = heure_fin_officielle

    def getDateJour(self):
        """Renvoie l'attribut date_jour."""
        return self.date_jour

    def setDateJour(self, date_jour):
        """Modifie l'attribut date_jour."""
        self.date_jour = date_jour

    def getHeureDebutOfficielle(self):
        """Renvoie l'attribut heure_debut_officielle."""
        return self.heure_debut_officielle

    def setHeureDebutOfficielle(self, heure_debut_officielle):
        """Modifie l'attribut heure_debut_officielle."""
        self.heure_debut_officielle = heure_debut_officielle

    def getHeureFinOfficielle(self):
        """Renvoie l'attribut heure_fin_officielle."""
        return self.heure_fin_officielle

    def setHeureFinOfficielle(self, heure_fin_officielle):
        """Modifie l'attribut heure_fin_officielle."""
        self.heure_fin_officielle = heure_fin_officielle

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<Journee (%s) %s>" % (self.date_jour, self.heure_debut_officielle)


class Lieu(db.Model):
    """Modèle Lieu de la base de données."""
    id_lieu = db.Column(db.Integer, primary_key=True)
    nom_lieu = db.Column(db.String(150), nullable=False)
    adresse = db.Column(db.String(255), nullable=False)
    jauge_max = db.Column(db.Integer, nullable=False)

    def __init__(self, nom_lieu=None, adresse=None, jauge_max=None):
        """Initialise un objet Lieu."""
        self.nom_lieu = nom_lieu
        self.adresse = adresse
        self.jauge_max = jauge_max

    def getIdLieu(self):
        """Renvoie l'attribut id_lieu."""
        return self.id_lieu

    def setIdLieu(self, id_lieu):
        """Modifie l'attribut id_lieu."""
        self.id_lieu = id_lieu

    def getNomLieu(self):
        """Renvoie l'attribut nom_lieu."""
        return self.nom_lieu

    def setNomLieu(self, nom_lieu):
        """Modifie l'attribut nom_lieu."""
        self.nom_lieu = nom_lieu

    def getAdresse(self):
        """Renvoie l'attribut adresse."""
        return self.adresse

    def setAdresse(self, adresse):
        """Modifie l'attribut adresse."""
        self.adresse = adresse

    def getJaugeMax(self):
        """Renvoie l'attribut jauge_max."""
        return self.jauge_max

    def setJaugeMax(self, jauge_max):
        """Modifie l'attribut jauge_max."""
        self.jauge_max = jauge_max

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<Lieu (%s) %s>" % (self.id_lieu, self.nom_lieu)


class Hebergement(db.Model):
    """Modèle Hebergement de la base de données."""
    id_hebergement = db.Column(db.Integer, primary_key=True)
    nom_hebergement = db.Column(db.String(150), nullable=False)
    adresse = db.Column(db.String(255), nullable=False)
    capacite_places_par_jour = db.Column(db.Integer, nullable=False)

    def __init__(self, nom_hebergement=None, adresse=None, capacite_places_par_jour=None):
        """Initialise un objet Hebergement."""
        self.nom_hebergement = nom_hebergement
        self.adresse = adresse
        self.capacite_places_par_jour = capacite_places_par_jour

    def getIdHebergement(self):
        """Renvoie l'attribut id_hebergement."""
        return self.id_hebergement

    def setIdHebergement(self, id_hebergement):
        """Modifie l'attribut id_hebergement."""
        self.id_hebergement = id_hebergement

    def getNomHebergement(self):
        """Renvoie l'attribut nom_hebergement."""
        return self.nom_hebergement

    def setNomHebergement(self, nom_hebergement):
        """Modifie l'attribut nom_hebergement."""
        self.nom_hebergement = nom_hebergement

    def getAdresse(self):
        """Renvoie l'attribut adresse."""
        return self.adresse

    def setAdresse(self, adresse):
        """Modifie l'attribut adresse."""
        self.adresse = adresse

    def getCapacitePlacesParJour(self):
        """Renvoie l'attribut capacite_places_par_jour."""
        return self.capacite_places_par_jour

    def setCapacitePlacesParJour(self, capacite_places_par_jour):
        """Modifie l'attribut capacite_places_par_jour."""
        self.capacite_places_par_jour = capacite_places_par_jour

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<Hebergement (%s) %s>" % (self.id_hebergement, self.nom_hebergement)


class DateAchat(db.Model):
    """Modèle DateAchat de la base de données."""
    __tablename__ = "date_achat"
    date_achat = db.Column(db.DateTime, primary_key=True)

    def __init__(self, date_achat=None):
        """Initialise un objet DateAchat."""
        self.date_achat = date_achat

    def getDateAchat(self):
        """Renvoie l'attribut date_achat."""
        return self.date_achat

    def setDateAchat(self, date_achat):
        """Modifie l'attribut date_achat."""
        self.date_achat = date_achat

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<DateAchat (%s) %s>" % (self.date_achat, self.date_achat)


class DateNuit(db.Model):
    """Modèle DateNuit de la base de données."""
    __tablename__ = "date_nuit"
    date_nuit = db.Column(db.Date, primary_key=True)

    def __init__(self, date_nuit=None):
        """Initialise un objet DateNuit."""
        self.date_nuit = date_nuit

    def getDateNuit(self):
        """Renvoie l'attribut date_nuit."""
        return self.date_nuit

    def setDateNuit(self, date_nuit):
        """Modifie l'attribut date_nuit."""
        self.date_nuit = date_nuit

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<DateNuit (%s) %s>" % (self.date_nuit, self.date_nuit)


class Evenement(db.Model):
    """Modèle Evenement de la base de données."""
    id_evenement = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(150), nullable=False)
    type_evenement = db.Column(db.String(100), nullable=False)
    date_heure_debut = db.Column(db.DateTime, nullable=False)
    duree = db.Column(db.Integer, nullable=False)
    temps_montage = db.Column(db.Integer)
    temps_demontage = db.Column(db.Integer)
    est_gratuit = db.Column(db.Boolean, default=False)
    est_public = db.Column(db.Boolean, default=True)
    date_jour = db.Column(db.Date, db.ForeignKey("journee.date_jour"), nullable=False)
    id_lieu = db.Column(db.Integer, db.ForeignKey("lieu.id_lieu"), nullable=False)
    journee = db.relationship("Journee", backref=db.backref("evenements", lazy="dynamic"))
    lieu = db.relationship("Lieu", backref=db.backref("evenements", lazy="dynamic"))

    def __init__(self,
                 titre=None,
                 type_evenement=None,
                 date_heure_debut=None,
                 duree=None,
                 temps_montage=None,
                 temps_demontage=None,
                 est_gratuit=None,
                 est_public=None,
                 date_jour=None,
                 id_lieu=None):
        """Initialise un objet Evenement."""
        self.titre = titre
        self.type_evenement = type_evenement
        self.date_heure_debut = date_heure_debut
        self.duree = duree
        self.temps_montage = temps_montage
        self.temps_demontage = temps_demontage
        self.est_gratuit = est_gratuit
        self.est_public = est_public
        self.date_jour = date_jour
        self.id_lieu = id_lieu

    def getIdEvenement(self):
        """Renvoie l'attribut id_evenement."""
        return self.id_evenement

    def setIdEvenement(self, id_evenement):
        """Modifie l'attribut id_evenement."""
        self.id_evenement = id_evenement

    def getTitre(self):
        """Renvoie l'attribut titre."""
        return self.titre

    def setTitre(self, titre):
        """Modifie l'attribut titre."""
        self.titre = titre

    def getTypeEvenement(self):
        """Renvoie l'attribut type_evenement."""
        return self.type_evenement

    def setTypeEvenement(self, type_evenement):
        """Modifie l'attribut type_evenement."""
        self.type_evenement = type_evenement

    def getDateHeureDebut(self):
        """Renvoie l'attribut date_heure_debut."""
        return self.date_heure_debut

    def setDateHeureDebut(self, date_heure_debut):
        """Modifie l'attribut date_heure_debut."""
        self.date_heure_debut = date_heure_debut

    def getDuree(self):
        """Renvoie l'attribut duree."""
        return self.duree

    def setDuree(self, duree):
        """Modifie l'attribut duree."""
        self.duree = duree

    def getTempsMontage(self):
        """Renvoie l'attribut temps_montage."""
        return self.temps_montage

    def setTempsMontage(self, temps_montage):
        """Modifie l'attribut temps_montage."""
        self.temps_montage = temps_montage

    def getTempsDemontage(self):
        """Renvoie l'attribut temps_demontage."""
        return self.temps_demontage

    def setTempsDemontage(self, temps_demontage):
        """Modifie l'attribut temps_demontage."""
        self.temps_demontage = temps_demontage

    def getEstGratuit(self):
        """Renvoie l'attribut est_gratuit."""
        return self.est_gratuit

    def setEstGratuit(self, est_gratuit):
        """Modifie l'attribut est_gratuit."""
        self.est_gratuit = est_gratuit

    def getEstPublic(self):
        """Renvoie l'attribut est_public."""
        return self.est_public

    def setEstPublic(self, est_public):
        """Modifie l'attribut est_public."""
        self.est_public = est_public

    def getDateJour(self):
        """Renvoie l'attribut date_jour."""
        return self.date_jour

    def setDateJour(self, date_jour):
        """Modifie l'attribut date_jour."""
        self.date_jour = date_jour

    def getIdLieu(self):
        """Renvoie l'attribut id_lieu."""
        return self.id_lieu

    def setIdLieu(self, id_lieu):
        """Modifie l'attribut id_lieu."""
        self.id_lieu = id_lieu

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<Evenement (%s) %s>" % (self.id_evenement, self.titre)


class Spectateur(db.Model, UserMixin):
    """Modèle Spectateur de la base de données."""
    id_spectateur = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    prenom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), nullable=False, unique=True)
    mot_de_passe = db.Column(db.String(255), nullable=False)
    # un organisateur du festival : il a accès à l'espace administrateur
    est_admin = db.Column(db.Boolean, nullable=False, default=False)

    def __init__(self, nom=None, prenom=None, email=None, mot_de_passe=None, est_admin=False):
        """Initialise un objet Spectateur."""
        self.nom = nom
        self.prenom = prenom
        self.email = email
        self.mot_de_passe = mot_de_passe
        self.est_admin = est_admin

    def getIdSpectateur(self):
        """Renvoie l'attribut id_spectateur."""
        return self.id_spectateur

    def setIdSpectateur(self, id_spectateur):
        """Modifie l'attribut id_spectateur."""
        self.id_spectateur = id_spectateur

    def getNom(self):
        """Renvoie l'attribut nom."""
        return self.nom

    def setNom(self, nom):
        """Modifie l'attribut nom."""
        self.nom = nom

    def getPrenom(self):
        """Renvoie l'attribut prenom."""
        return self.prenom

    def setPrenom(self, prenom):
        """Modifie l'attribut prenom."""
        self.prenom = prenom

    def getEmail(self):
        """Renvoie l'attribut email."""
        return self.email

    def setEmail(self, email):
        """Modifie l'attribut email."""
        self.email = email

    def getMotDePasse(self):
        """Renvoie l'attribut mot_de_passe."""
        return self.mot_de_passe

    def setMotDePasse(self, mot_de_passe):
        """Modifie l'attribut mot_de_passe."""
        self.mot_de_passe = mot_de_passe

    def getEstAdmin(self):
        """Renvoie l'attribut est_admin."""
        return self.est_admin

    def setEstAdmin(self, est_admin):
        """Modifie l'attribut est_admin."""
        self.est_admin = est_admin

    def get_id(self):
        """Renvoie l'email, utilisé par Flask-Login comme identifiant."""
        return self.email

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<Spectateur (%s) %s %s>" % (self.id_spectateur, self.prenom, self.nom)


class Jouer(db.Model):
    """Modèle Jouer de la base de données."""
    __tablename__ = "jouer"
    id_membre = db.Column(db.Integer, db.ForeignKey("membre.id_membre"), primary_key=True)
    id_instrument = db.Column(db.Integer, db.ForeignKey("instrument.id_instrument"), primary_key=True)
    membre = db.relationship("Membre", backref=db.backref("jouers", lazy="dynamic"))
    instrument = db.relationship("Instrument", backref=db.backref("jouers", lazy="dynamic"))

    def __init__(self, id_membre=None, id_instrument=None):
        """Initialise un objet Jouer."""
        self.id_membre = id_membre
        self.id_instrument = id_instrument

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<Jouer %s>" % ([self.id_membre, self.id_instrument], )


class Composer(db.Model):
    """Modèle Composer de la base de données."""
    __tablename__ = "composer"
    id_membre = db.Column(db.Integer, db.ForeignKey("membre.id_membre"), primary_key=True)
    id_groupe = db.Column(db.Integer, db.ForeignKey("groupe.id_groupe"), primary_key=True)
    membre = db.relationship("Membre", backref=db.backref("compositions", lazy="dynamic"))
    groupe = db.relationship("Groupe", backref=db.backref("compositions", lazy="dynamic"))

    def __init__(self, id_membre=None, id_groupe=None):
        """Initialise un objet Composer."""
        self.id_membre = id_membre
        self.id_groupe = id_groupe

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<Composer %s>" % ([self.id_membre, self.id_groupe], )


class EstSimilaire(db.Model):
    """Modèle EstSimilaire de la base de données."""
    __tablename__ = "est_similaire"
    id_groupe = db.Column(db.Integer, db.ForeignKey("groupe.id_groupe"), primary_key=True)
    id_groupe_similaire = db.Column(db.Integer, db.ForeignKey("groupe.id_groupe"), primary_key=True)

    def __init__(self, id_groupe=None, id_groupe_similaire=None):
        """Initialise un objet EstSimilaire."""
        self.id_groupe = id_groupe
        self.id_groupe_similaire = id_groupe_similaire

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<EstSimilaire %s>" % ([self.id_groupe, self.id_groupe_similaire], )


class AvoirStyle(db.Model):
    """Modèle AvoirStyle de la base de données."""
    __tablename__ = "avoir_style"
    id_groupe = db.Column(db.Integer, db.ForeignKey("groupe.id_groupe"), primary_key=True)
    id_style = db.Column(db.Integer, db.ForeignKey("style_musical.id_style"), primary_key=True)
    groupe = db.relationship("Groupe", backref=db.backref("styles", lazy="dynamic"))
    style = db.relationship("StyleMusical", backref=db.backref("groupes", lazy="dynamic"))

    def __init__(self, id_groupe=None, id_style=None):
        """Initialise un objet AvoirStyle."""
        self.id_groupe = id_groupe
        self.id_style = id_style

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<AvoirStyle %s>" % ([self.id_groupe, self.id_style], )


class MettreEnFavori(db.Model):
    """Modèle MettreEnFavori de la base de données."""
    __tablename__ = "mettre_en_favori"
    id_spectateur = db.Column(db.Integer, db.ForeignKey("spectateur.id_spectateur"), primary_key=True)
    id_groupe = db.Column(db.Integer, db.ForeignKey("groupe.id_groupe"), primary_key=True)
    spectateur = db.relationship("Spectateur", backref=db.backref("favoris", lazy="dynamic"))
    groupe = db.relationship("Groupe", backref=db.backref("fans", lazy="dynamic"))

    def __init__(self, id_spectateur=None, id_groupe=None):
        """Initialise un objet MettreEnFavori."""
        self.id_spectateur = id_spectateur
        self.id_groupe = id_groupe

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<MettreEnFavori %s>" % ([self.id_spectateur, self.id_groupe], )


class Acheter(db.Model):
    """Modèle Acheter de la base de données."""
    __tablename__ = "acheter"
    id_spectateur = db.Column(db.Integer, db.ForeignKey("spectateur.id_spectateur"), primary_key=True)
    id_type_billet = db.Column(db.Integer, db.ForeignKey("type_billet.id_type_billet"), primary_key=True)
    date_achat = db.Column(db.DateTime, db.ForeignKey("date_achat.date_achat"), primary_key=True)
    # premier jour d'accès choisi à l'achat ; vide pour le pass du festival entier (et les anciens achats)
    date_jour_choisi = db.Column(db.Date, db.ForeignKey("journee.date_jour"))
    spectateur = db.relationship("Spectateur", backref=db.backref("achats", lazy="dynamic"))
    type_billet = db.relationship("TypeBillet", backref=db.backref("achats", lazy="dynamic"))

    def __init__(self, id_spectateur=None, id_type_billet=None, date_achat=None, date_jour_choisi=None):
        """Initialise un objet Acheter."""
        self.id_spectateur = id_spectateur
        self.id_type_billet = id_type_billet
        self.date_achat = date_achat
        self.date_jour_choisi = date_jour_choisi

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<Acheter %s>" % ([self.id_spectateur, self.id_type_billet, self.date_achat], )


class DonnerAcces(db.Model):
    """Modèle DonnerAcces de la base de données."""
    __tablename__ = "donner_acces"
    id_type_billet = db.Column(db.Integer, db.ForeignKey("type_billet.id_type_billet"), primary_key=True)
    date_jour = db.Column(db.Date, db.ForeignKey("journee.date_jour"), primary_key=True)
    type_billet = db.relationship("TypeBillet", backref=db.backref("acces", lazy="dynamic"))
    journee = db.relationship("Journee", backref=db.backref("acces", lazy="dynamic"))

    def __init__(self, id_type_billet=None, date_jour=None):
        """Initialise un objet DonnerAcces."""
        self.id_type_billet = id_type_billet
        self.date_jour = date_jour

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<DonnerAcces %s>" % ([self.id_type_billet, self.date_jour], )


class PreInscrire(db.Model):
    """Modèle PreInscrire de la base de données."""
    __tablename__ = "pre_inscrire"
    id_spectateur = db.Column(db.Integer, db.ForeignKey("spectateur.id_spectateur"), primary_key=True)
    id_evenement = db.Column(db.Integer, db.ForeignKey("evenement.id_evenement"), primary_key=True)
    spectateur = db.relationship("Spectateur", backref=db.backref("pre_inscriptions", lazy="dynamic"))
    evenement = db.relationship("Evenement", backref=db.backref("pre_inscriptions", lazy="dynamic"))

    def __init__(self, id_spectateur=None, id_evenement=None):
        """Initialise un objet PreInscrire."""
        self.id_spectateur = id_spectateur
        self.id_evenement = id_evenement

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<PreInscrire %s>" % ([self.id_spectateur, self.id_evenement], )


class Participer(db.Model):
    """Modèle Participer de la base de données."""
    __tablename__ = "participer"
    id_groupe = db.Column(db.Integer, db.ForeignKey("groupe.id_groupe"), primary_key=True)
    id_evenement = db.Column(db.Integer, db.ForeignKey("evenement.id_evenement"), primary_key=True)
    groupe = db.relationship("Groupe", backref=db.backref("participations", lazy="dynamic"))
    evenement = db.relationship("Evenement", backref=db.backref("participations", lazy="dynamic"))

    def __init__(self, id_groupe=None, id_evenement=None):
        """Initialise un objet Participer."""
        self.id_groupe = id_groupe
        self.id_evenement = id_evenement

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<Participer %s>" % ([self.id_groupe, self.id_evenement], )


class Loger(db.Model):
    """Modèle Loger de la base de données."""
    __tablename__ = "loger"
    id_groupe = db.Column(db.Integer, db.ForeignKey("groupe.id_groupe"), primary_key=True)
    id_hebergement = db.Column(db.Integer, db.ForeignKey("hebergement.id_hebergement"), primary_key=True)
    date_nuit = db.Column(db.Date, db.ForeignKey("date_nuit.date_nuit"), primary_key=True)
    nb_places_necessaires = db.Column(db.Integer, nullable=False)
    groupe = db.relationship("Groupe", backref=db.backref("logements", lazy="dynamic"))
    hebergement = db.relationship("Hebergement", backref=db.backref("logements", lazy="dynamic"))

    def __init__(self, id_groupe=None, id_hebergement=None, date_nuit=None, nb_places_necessaires=None):
        """Initialise un objet Loger."""
        self.id_groupe = id_groupe
        self.id_hebergement = id_hebergement
        self.date_nuit = date_nuit
        self.nb_places_necessaires = nb_places_necessaires

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<Loger %s>" % ([self.id_groupe, self.id_hebergement, self.date_nuit, self.nb_places_necessaires], )


class PreferenceStyle(db.Model):
    """Modèle PreferenceStyle de la base de données."""
    __tablename__ = "preference_style"
    # comme dans Creation.sql : une note de -5 à +5, jamais 0 (pas de ligne = pas de préférence)
    __table_args__ = (db.CheckConstraint("note BETWEEN -5 AND 5 AND note <> 0", name="ck_preference_note"), )
    id_spectateur = db.Column(db.Integer, db.ForeignKey("spectateur.id_spectateur"), primary_key=True)
    id_style = db.Column(db.Integer, db.ForeignKey("style_musical.id_style"), primary_key=True)
    note = db.Column(db.Integer, nullable=False)
    spectateur = db.relationship("Spectateur", backref=db.backref("preferences", lazy="dynamic"))
    style = db.relationship("StyleMusical", backref=db.backref("preferences", lazy="dynamic"))

    def __init__(self, id_spectateur=None, id_style=None, note=None):
        """Initialise un objet PreferenceStyle."""
        self.id_spectateur = id_spectateur
        self.id_style = id_style
        self.note = note

    def __repr__(self):
        """Renvoie la représentation texte de l'objet."""
        return "<PreferenceStyle %s>" % ([self.id_spectateur, self.id_style, self.note], )


@login_manager.user_loader
def loadUser(identifiant):
    """Renvoie le spectateur ayant cet email."""
    return Spectateur.query.filter_by(email=identifiant).first()
