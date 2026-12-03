"""Application Flask du festival."""
from flask import Flask
from flask_wtf.csrf import CSRFProtect
from .app import db, login_manager


def create_app(configClass="config.ProductionConfig"):
    """Crée et configure l'application Flask."""
    app = Flask(__name__)

    app.config.from_object(configClass)

    db.init_app(app)
    login_manager.init_app(app)
    #vérifie le jeton CSRF de tous les formulaires envoyés en POST
    CSRFProtect(app)

    from . import models  # pylint: disable=unused-import  # déclare les tables

    from monApp.menu import menu_bp
    from monApp.auth import auth_bp
    from monApp.artiste import artiste_bp
    from monApp.evenement import evenement_bp
    from monApp.preference import preference_bp
    from monApp.billeterie import billeterie_bp
    from monApp.paiement import paiement_bp
    from monApp.admin import admin_bp
    from monApp.programmation import programmation_bp
    app.register_blueprint(menu_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(artiste_bp)
    app.register_blueprint(evenement_bp)
    app.register_blueprint(preference_bp)
    app.register_blueprint(billeterie_bp)
    app.register_blueprint(paiement_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(programmation_bp)

    from .commands import registerCommands
    registerCommands(app)

    from flask_bootstrap5 import Bootstrap
    Bootstrap(app)

    return app
