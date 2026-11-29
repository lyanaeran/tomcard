"""
Le tableau specs/proposition-ennemis.md doit etre a jour avec specs/proposition-ennemis.json, dont
il est genere (outils/tableau_proposition_ennemis.py).
"""

from outils.tableau_proposition_ennemis import FICHIER_TABLEAU, tableau_markdown


def test_le_tableau_de_la_proposition_d_ennemis_est_a_jour_avec_le_json():
    assert FICHIER_TABLEAU.read_text(encoding="utf-8") == tableau_markdown(), (
        "specs/proposition-ennemis.md n'est plus a jour : lancer `python -m outils.tableau_proposition_ennemis`"
    )
