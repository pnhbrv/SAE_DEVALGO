def login(client, username, password, next_path):
    """Envoie le formulaire de connexion."""
    return client.post("/connexion/",
                       data={
                           "Login": username,
                           "Password": password,
                           "next": next_path
                       },
                       follow_redirects=True)
