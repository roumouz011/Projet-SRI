"""
booleen_flou.py - Modèle booléen flou (Lukasiewicz et Kraft/min-max)
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from indexation.preprocesseur import pretraiter
from modeles.booleen_classique import parse_requete_booleenne


# ─── Opérateurs de Lukasiewicz ────────────────────────────────────────────────
def luka_et(a, b):
    return max(0.0, a + b - 1.0)

def luka_ou(a, b):
    return min(1.0, a + b)

def luka_non(a):
    return 1.0 - a


# ─── Opérateurs de Kraft (min/max) ────────────────────────────────────────────
def kraft_et(a, b):
    return min(a, b)

def kraft_ou(a, b):
    return max(a, b)

def kraft_non(a):
    return 1.0 - a


def _score_flou(poids, operateur, exclure_poids, methode='lukasiewicz'):
    """Calcule le score flou selon la méthode choisie."""
    if not poids:
        return 0.0

    if methode == 'lukasiewicz':
        op_et = luka_et
        op_ou = luka_ou
        op_non = luka_non
    else:  # kraft
        op_et = kraft_et
        op_ou = kraft_ou
        op_non = kraft_non

    # Combiner les poids des termes
    score = poids[0]
    for w in poids[1:]:
        if operateur == 'ET':
            score = op_et(score, w)
        else:
            score = op_ou(score, w)

    # Appliquer NON pour les termes exclus
    for w_exclu in exclure_poids:
        score = op_et(score, op_non(w_exclu))

    return score


def rechercher_flou(indexeur, requete_str, methode='lukasiewicz'):
    """
    Recherche floue avec la méthode spécifiée ('lukasiewicz' ou 'kraft').
    Retourne liste de (doc_id, score) triée par score décroissant.
    """
    parsed = parse_requete_booleenne(requete_str)
    termes = parsed['termes']
    operateur = parsed['operateur']
    exclure = parsed['exclure']

    if not termes:
        return []

    resultats = {}

    for doc_id in indexeur.documents:
        norme = indexeur.documents[doc_id].get('norme_vecteur', 1.0)

        # Poids TF-IDF normalisés pour les termes de la requête
        poids = []
        for terme in termes:
            tfidf = indexeur.get_tfidf(doc_id, terme)
            w = min(tfidf / (norme + 1e-10), 1.0) if norme > 0 else 0.0
            poids.append(w)

        # Poids pour les termes exclus
        exclure_poids = []
        for terme_exclu in exclure:
            tfidf = indexeur.get_tfidf(doc_id, terme_exclu)
            w = min(tfidf / (norme + 1e-10), 1.0) if norme > 0 else 0.0
            exclure_poids.append(w)

        score = _score_flou(poids, operateur, exclure_poids, methode=methode)

        if score > 0.001:
            resultats[doc_id] = score

    return sorted(resultats.items(), key=lambda x: -x[1])


def rechercher_lukasiewicz(indexeur, requete_str):
    return rechercher_flou(indexeur, requete_str, methode='lukasiewicz')


def rechercher_kraft(indexeur, requete_str):
    return rechercher_flou(indexeur, requete_str, methode='kraft')


def get_termes_requete(requete_str):
    parsed = parse_requete_booleenne(requete_str)
    return parsed['termes']
