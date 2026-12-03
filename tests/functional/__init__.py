"""Outils communs aux tests fonctionnels."""


def login(client, username, password, nextPath):
    """Envoie le formulaire de connexion."""
    return client.post("/connexion/",
                       data={
                           "Login": username,
                           "Password": password,
                           "next": nextPath
                       },
                       follow_redirects=True)
