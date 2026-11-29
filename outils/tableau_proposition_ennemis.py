"""
Genere specs/proposition-ennemis.md, tableau lisible de la proposition de refonte des ennemis, a
partir de specs/proposition-ennemis.json (specs/refonte-ennemis.md). Ce JSON a le format de
config/ennemis.json mais peut contenir des mecaniques non codees : il est lu tel quel, sans le
moteur (charger_ennemis les refuserait). Ne jamais modifier le tableau a la main.

    python -m outils.tableau_proposition_ennemis
"""

import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
FICHIER_JSON = RACINE / "specs" / "proposition-ennemis.json"
FICHIER_TABLEAU = RACINE / "specs" / "proposition-ennemis.md"

ENTETE = """# Proposition de refonte des ennemis — tableau généré

> **Fichier généré automatiquement à partir de `specs/proposition-ennemis.json`, ne pas le modifier
> à la main** : modifier le JSON, puis `python -m outils.tableau_proposition_ennemis`.
> Explications et décisions : [refonte-ennemis.md](refonte-ennemis.md). **Rien n'est codé** : le
> jeu utilise toujours `config/ennemis.json`.
>
> Valeurs de base (coefficient ×1), puis augmentation et rythme (« +1 / 3 tours » : +1 aux tours 4,
> 7, 10…). Cycle : une étape par tour ennemi, retour à la première après la dernière. ✱ :
> mécanique qui n'existe pas encore dans le moteur. Les colonnes ×1,5 et ×2 donnent les PV et les
> valeurs du tour 1 avec ce coefficient (arrondi à l'inférieur).

"""

COLONNES = [
    "État", "Nom", "Cases", "Fuit", "PV", "Valeurs", "Cycle d'actions", "Tours 1 à 6", "×1,5 (tour 1)", "×2 (tour 1)",
    "Avant", "Mécanique nouvelle ✱",
]
ETATS = {"modifie": "modifié", "nouveau": "**nouveau**", "inchange": "inchangé"}
NATURES = {
    "ATTAQUE": "Attaque", "BOUCLIER": "Bouclier", "RENVOI": "Renvoi", "INCENDIE": "Incendie ✱",
    "VERROUILLAGE": "Verrouillage ✱", "REPARATION": "Répare ✱",
}
CIBLES = {
    "PROXIMITE": "le plus proche",
    "TOUS_MODULES": "tous les modules",
    "SOI_MEME": "soi-même",
    "ALLIE_AVANT_SINON_ARRIERE": "un allié avant, sinon arrière",
    "PRINCIPAL": "le module principal ✱",
    "ALLIE_LE_PLUS_ABIME": "l'allié le plus abîmé ✱",
}


def _cellule(texte) -> str:
    return str(texte).replace("|", "\\|").replace("\n", " ")


def au_tour(valeur: dict, tour: int, coefficient: float = 1) -> int:
    """Meme calcul que ValeurEnnemi.au_tour (combat.md 13.1.3)."""
    paliers = (tour - 1) // valeur.get("tous_les", 1)
    return int((valeur["base"] + valeur.get("augmentation", 0) * paliers) * coefficient)


def _valeur(nom: str, valeur: dict) -> str:
    if not valeur.get("augmentation"):
        return f"{nom} {valeur['base']}"
    rythme = "tour" if valeur.get("tous_les", 1) == 1 else f"{valeur['tous_les']} tours"
    return f"{nom} {valeur['base']} (+{valeur['augmentation']} / {rythme})"


def _effet(effet: dict) -> str:
    fois = f" ×{effet['repetitions']}" if effet.get("repetitions", 1) > 1 else ""
    return f"{NATURES[effet['nature']]} {{{effet['valeur']}}}{fois}, {CIBLES[effet['cible']]}"


def _etape(numero: int, etape: list) -> str:
    texte = " + ".join(_effet(effet) for effet in etape) if etape else "se prépare (rien) ✱"
    return f"{numero}. {texte}"


def _avec_coefficient(ennemi: dict, coefficient: float) -> str:
    valeurs = ", ".join(f"{nom} {au_tour(v, 1, coefficient)}" for nom, v in ennemi["valeurs"].items())
    return f"{int(ennemi['pv'] * coefficient)} PV, {valeurs}"


def tableau_markdown(fichier_json: Path = FICHIER_JSON) -> str:
    ennemis = json.loads(fichier_json.read_text(encoding="utf-8"))["ennemis"]
    lignes = ["| " + " | ".join(COLONNES) + " |", "|" + "|".join("---" for _ in COLONNES) + "|"]
    for ennemi in ennemis:
        valeurs = [
            ETATS[ennemi["etat"]], ennemi["nom"], ennemi.get("emplacements", 1), "oui" if ennemi.get("fuit") else "—", ennemi["pv"],
            "<br>".join(_valeur(nom, v) for nom, v in ennemi["valeurs"].items()),
            "<br>".join(_etape(n, etape) for n, etape in enumerate(ennemi["actions"], start=1)),
            "<br>".join(
                f"{nom} : " + ", ".join(str(au_tour(v, tour)) for tour in range(1, 7))
                for nom, v in ennemi["valeurs"].items()
            ),
            _avec_coefficient(ennemi, 1.5), _avec_coefficient(ennemi, 2),
            ennemi.get("avant", "—"), ennemi.get("nouveaute", "—"),
        ]
        lignes.append("| " + " | ".join(_cellule(v) for v in valeurs) + " |")
    nouveaux = sum(e["etat"] == "nouveau" for e in ennemis)
    return ENTETE + f"{len(ennemis)} ennemis, dont {nouveaux} nouveaux.\n\n" + "\n".join(lignes) + "\n"


def main() -> None:
    FICHIER_TABLEAU.write_text(tableau_markdown(), encoding="utf-8", newline="\n")
    print(f"{FICHIER_TABLEAU} regenere")


if __name__ == "__main__":
    main()
