"""Les 101 styles de la table STYLE_MUSICAL, copiés de insertion.sql.

Chaque ligne est (id_style, libelle_style, id_style_parent), comme le résultat de
SELECT id_style, libelle_style, id_style_parent FROM STYLE_MUSICAL.
"""

LIGNES = [
    (1, "Rock", None), (6, "Garage rock", 1), (8, "Garage revival", 6),
    (10, "Rock psychédélique", 1), (13, "Stoner rock", 10), (14, "Punk rock", 1),
    (16, "Pop punk", 14), (18, "Rock alternatif", 1), (19, "Grunge", 18),
    (20, "Indie rock", 18), (22, "Pop", None), (23, "Synth-pop", 22),
    (24, "New wave", 23), (26, "Synthwave", 23), (27, "Dream pop", 22),
    (28, "Chillwave", 27), (35, "Électropop", 22), (38, "Dance-pop", 35),
    (39, "Indie pop", 22), (43, "Hip-hop", None), (44, "Trap", 43),
    (48, "Boom bap", 43), (49, "East Coast rap", 48), (52, "Pop-rap", 43),
    (54, "Rap mélodique", 52), (56, "Drill", 43), (57, "UK drill", 56),
    (60, "Rap conscient", 43), (61, "Rap politique", 60), (62, "Hip-hop alternatif", 60),
    (64, "RnB / Soul", None), (65, "RnB contemporain", 64), (66, "RnB alternatif", 65),
    (69, "Néo-soul", 64), (73, "Funk", 64), (75, "Funk rock", 73),
    (77, "Soul classique", 64), (85, "Électro", None), (86, "Techno", 85),
    (87, "Minimal techno", 86), (90, "House", 85), (94, "Drum and bass", 85),
    (98, "Dubstep", 85), (99, "Brostep", 98), (102, "Trance", 85),
    (106, "Metal", None), (107, "Heavy metal", 106), (108, "NWOBHM", 107),
    (109, "Power metal", 107), (111, "Thrash metal", 106), (115, "Death metal", 106),
    (123, "Metalcore", 106), (126, "Metalcore mélodique", 123), (127, "Jazz", None),
    (128, "Bebop", 127), (130, "Post-bop", 128), (131, "Jazz modal", 128),
    (132, "Swing", 127), (136, "Jazz fusion", 127), (144, "Cool jazz", 127),
    (148, "Blues", None), (149, "Delta blues", 148), (152, "Blues acoustique", 149),
    (153, "Chicago blues", 148), (154, "Blues électrique", 153), (157, "Blues rock", 148),
    (169, "Reggae", None), (170, "Roots reggae", 169), (178, "Ska", 169),
    (182, "Dancehall", 169), (186, "Reggae fusion", 169), (190, "Classique", None),
    (191, "Baroque", 190), (199, "Romantique", 190), (203, "Opéra", 190),
    (207, "Musique contemporaine", 190), (208, "Minimalisme", 207), (211, "Country", None),
    (216, "Country pop", 211), (219, "Bro-country", 216), (220, "Outlaw country", 211),
    (224, "Honky-tonk", 211), (227, "Country néo-traditionnelle", 224), (228, "Alt-country", 211),
    (229, "Americana", 228), (232, "Chanson française", None), (233, "Variété", 232),
    (234, "Variété pop", 233), (237, "Chanson à texte", 232), (239, "Chanson poétique", 237),
    (241, "Chanson réaliste", 232), (245, "Nouvelle scène", 232), (246, "Pop française indé", 245),
    (253, "Musiques du monde", None), (254, "Musiques africaines", 253), (255, "Afrobeat", 254),
    (258, "Musiques latines", 253), (259, "Reggaeton", 258), (260, "Salsa", 258),
    (266, "Musiques du Maghreb et du Moyen-Orient", 253), (267, "Raï", 266),
]
