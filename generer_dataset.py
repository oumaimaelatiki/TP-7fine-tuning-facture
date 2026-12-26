"""Génère un dataset synthétique de factures (images JPG + étiquettes JSON).

    python generer_dataset.py

Produit la structure attendue par le notebook :
    factures/images/facture_00001.jpg ...
    factures/train.jsonl (240), validation.jsonl (30), test.jsonl (30)
    nouvelles_factures/ : 3 factures jamais vues, avec leurs réponses attendues

Toutes les entreprises sont fictives. Un dossier factures/ déjà présent
(par exemple celui du professeur) n'est jamais écrasé.
"""
import json
import random
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import matplotlib
from PIL import Image, ImageDraw, ImageFont

SEED = 42
TAILLES = {"train": 240, "validation": 30, "test": 30}

# Polices livrées avec matplotlib : même rendu sous Windows, macOS et Linux.
POLICES = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
VERT, CLAIR, GRIS, NOIR = "#2b6a5e", "#e9f3f1", "#f4f6f8", "#1f2933"

MARQUES = ["Tamrix", "Zelmora", "Oranix", "Sahelis", "Nurvia", "Atlasor",
           "Belkora", "Ifrana", "Rimalis", "Kasbix", "Dounia", "Merzia"]
ACTIVITES = ["Distribution", "Conseil", "Design", "Digital", "Services", "Équipement"]
VOIES = ["rue des Orangers", "boulevard des Arts", "avenue des Cèdres",
         "rue des Jardins", "avenue de l'Océan", "boulevard des Écoles"]
VILLES = ["Casablanca", "Rabat", "Fès", "Marrakech", "Tanger", "Agadir",
          "Oujda", "Safi", "Meknès", "Tétouan", "Kénitra", "Mohammedia"]
PAIEMENTS = ["Virement", "Chèque", "Espèces", "Carte bancaire"]
ARTICLES = {
    "Multiprise 6 prises": 110, "Cartouche de toner": 480, "Imprimante laser": 2200,
    "Souris optique": 95, "Disque SSD 1 To": 740, "Adaptateur USB-C": 185,
    "Écran 24 pouces": 1400, "Routeur Wi-Fi": 520, "Clavier mécanique": 650,
    "Casque audio": 390, "Câble HDMI 2 m": 75, "Webcam Full HD": 430,
    "Chaise de bureau": 1250, "Ramette papier A4": 48, "Onduleur 850 VA": 980,
}


def centimes(x):
    return Decimal(x).quantize(Decimal("0.01"), ROUND_HALF_UP)


def creer_etiquette(rng, numero):
    jour = date(2025, 1, 1) + timedelta(days=rng.randrange(700))
    echeance = jour + timedelta(days=rng.choice([15, 30, 45, 60]))
    nom_f, nom_c = rng.sample(MARQUES, 2)

    def entreprise(marque):
        return {"nom": f"{marque} {rng.choice(ACTIVITES)} SARL",
                "adresse": f"{rng.randint(1, 250)}, {rng.choice(VOIES)}",
                "ville": rng.choice(VILLES)}

    lignes, total = [], Decimal(0)
    for designation in rng.sample(list(ARTICLES), rng.randint(1, 6)):
        quantite = rng.randint(1, 12)
        prix = centimes(Decimal(ARTICLES[designation]) * rng.randint(85, 115) / 100)
        montant = quantite * prix
        total += montant
        lignes.append({"designation": designation, "quantite": quantite,
                       "prix_unitaire_ht": float(prix), "montant_ht": float(montant)})
    taux = rng.choice([20, 20, 20, 10])
    tva = centimes(total * taux / 100)
    return {
        "numero": f"FAC-{jour.year}-{numero:05d}",
        "date": jour.isoformat(), "date_echeance": echeance.isoformat(),
        "mode_paiement": rng.choice(PAIEMENTS), "devise": "MAD",
        "fournisseur": entreprise(nom_f), "client": entreprise(nom_c),
        "lignes": lignes, "total_ht": float(total), "taux_tva": taux,
        "montant_tva": float(tva), "total_ttc": float(total + tva),
    }


def dessiner(f, chemin):
    img = Image.new("RGB", (1000, 1414), "white")
    d = ImageDraw.Draw(img)

    def texte(x, y, s, taille=20, gras=False, couleur=NOIR, ancre="la"):
        nom = "DejaVuSans-Bold.ttf" if gras else "DejaVuSans.ttf"
        d.text((x, y), s, font=ImageFont.truetype(str(POLICES / nom), taille),
               fill=couleur, anchor=ancre)

    def montant(x):
        return f"{x:,.2f}".replace(",", " ").replace(".", ",")

    def jour(s):
        return date.fromisoformat(s).strftime("%d/%m/%Y")

    texte(60, 55, "FACTURE", 48, True, VERT)
    texte(940, 68, f["numero"], 28, True, VERT, "ra")

    d.rectangle((60, 170, 940, 270), fill=CLAIR)
    for x, titre, valeur in [(85, "DATE DE FACTURE", jour(f["date"])),
                             (385, "ÉCHÉANCE", jour(f["date_echeance"])),
                             (685, "RÈGLEMENT", f["mode_paiement"])]:
        texte(x, 192, titre, 15, True, VERT)
        texte(x, 222, valeur, 21, True)

    for x, titre, e in [(60, "FOURNISSEUR", f["fournisseur"]), (520, "CLIENT", f["client"])]:
        texte(x, 325, titre, 15, True, VERT)
        texte(x, 355, e["nom"], 21, True)
        texte(x, 392, e["adresse"], 19)
        texte(x, 422, e["ville"], 19)

    y = 510
    d.rectangle((60, y, 940, y + 52), fill=VERT)
    for x, titre, ancre in [(80, "Désignation", "lm"), (540, "Qté", "rm"),
                            (740, "Prix unitaire HT", "rm"), (920, "Montant HT", "rm")]:
        texte(x, y + 26, titre, 17, True, "white", ancre)
    y += 52
    for i, ligne in enumerate(f["lignes"]):
        if i % 2:
            d.rectangle((60, y, 940, y + 58), fill=GRIS)
        texte(80, y + 29, ligne["designation"], 19, ancre="lm")
        texte(540, y + 29, str(ligne["quantite"]), 19, ancre="rm")
        texte(740, y + 29, montant(ligne["prix_unitaire_ht"]), 19, ancre="rm")
        texte(920, y + 29, montant(ligne["montant_ht"]), 19, ancre="rm")
        y += 58
    d.line((60, y + 8, 940, y + 8), fill=VERT, width=3)

    y += 60
    texte(60, y, f"Devise : {f['devise']}", 18, True, VERT)
    texte(520, y, "Total HT", 19)
    texte(920, y, montant(f["total_ht"]), 19, ancre="ra")
    texte(520, y + 50, f"TVA ({f['taux_tva']} %)", 19)
    texte(920, y + 50, montant(f["montant_tva"]), 19, ancre="ra")
    d.rectangle((500, y + 95, 940, y + 155), fill=VERT)
    texte(520, y + 125, "Total TTC", 22, True, "white", "lm")
    texte(920, y + 125, montant(f["total_ttc"]), 22, True, "white", "rm")

    chemin.parent.mkdir(parents=True, exist_ok=True)
    img.save(chemin, quality=90)


def ecrire_jsonl(chemin, lignes):
    with chemin.open("w", encoding="utf-8") as f:
        for ligne in lignes:
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")


def generer(racine=Path("factures"), nouvelles=Path("nouvelles_factures")):
    racine, nouvelles = Path(racine), Path(nouvelles)
    if (racine / "train.jsonl").exists():
        print(f"{racine}/ existe déjà : conservé tel quel.")
    else:
        rng = random.Random(SEED)
        exemples = []
        for n in range(1, sum(TAILLES.values()) + 1):
            etiquette = creer_etiquette(rng, n)
            image = f"images/facture_{n:05d}.jpg"
            dessiner(etiquette, racine / image)
            exemples.append({"image": image, "label": etiquette})
        rng.shuffle(exemples)
        debut = 0
        for split, taille in TAILLES.items():
            ecrire_jsonl(racine / f"{split}.jsonl", exemples[debut:debut + taille])
            debut += taille
        print(f"{len(exemples)} factures générées dans {racine}/")

    if not (nouvelles / "attendu.jsonl").exists():
        rng = random.Random(SEED + 1)
        exemples = []
        for n in range(9001, 9004):
            etiquette = creer_etiquette(rng, n)
            image = f"facture_{n:05d}.jpg"
            dessiner(etiquette, nouvelles / image)
            exemples.append({"image": image, "label": etiquette})
        ecrire_jsonl(nouvelles / "attendu.jsonl", exemples)
        print(f"{len(exemples)} nouvelles factures générées dans {nouvelles}/")


if __name__ == "__main__":
    generer()
