"""Point d'entrée de l'application."""
from monApp import create_app

app = create_app("config.ProductionConfig")
if __name__ == "__main__":
    app.run(debug=True)
