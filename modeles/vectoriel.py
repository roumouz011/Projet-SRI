"""
vectoriel.py - Modèle vectoriel avec similarité Cosinus
"""
import math
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from indexation.preprocesseur import pretraiter


def _vecteur_requete(indexeur, termes):
    """
    Construit le vecteur TF-IDF de la requête.
    TF = fréquence dans la requête / nb termes requête
    IDF = idf de l'index
    """
    if not termes:
        return {}
    freq = {}
    for t in termes:
        freq[t] = freq.get(t, 0) + 1
    n = len(termes)
    vecteur = {}
    for terme, count in freq.items():
        tf = count / n
        idf = indexeur.idf.get(terme, 0)
        vecteur[terme] = tf * idf
    return vecteur


def similarite_cosinus(vecteur_doc, vecteur_requete, norme_doc):
    """
    Calcule la similarité cosinus entre un document et une requête.
    cos(d, q) = (d · q) / (|d| * |q|)
    """
    # Produit scalaire
    dot_product = sum(
        vecteur_doc.get(terme, 0.0) * poids_q
        for terme, poids_q in vecteur_requete.items()
    )
    if dot_product == 0:
        return 0.0

    # Norme de la requête
    norme_requete = math.sqrt(sum(v ** 2 for v in vecteur_requete.values()))
    if norme_requete == 0 or norme_doc == 0:
        return 0.0

    return dot_product / (norme_doc * norme_requete)


def rechercher_vectoriel_cosinus(indexeur, requete_str):
    """
    Recherche vectorielle avec similarité cosinus.
    Retourne liste de (doc_id, score) triée par score décroissant.
    """
    termes = pretraiter(requete_str)
    if not termes:
        return []

    vecteur_req = _vecteur_requete(indexeur, termes)
    if not vecteur_req:
        return []

    resultats = {}

    # Optimisation : ne traiter que les documents contenant au moins un terme
    docs_candidats = set()
    for terme in termes:
        docs_candidats |= indexeur.get_docs_contenant(terme)

    for doc_id in docs_candidats:
        norme_doc = indexeur.documents[doc_id].get('norme_vecteur', 1.0)
        vecteur_doc = indexeur.get_vecteur_tfidf(doc_id)
        score = similarite_cosinus(vecteur_doc, vecteur_req, norme_doc)
        if score > 0.001:
            resultats[doc_id] = score

    return sorted(resultats.items(), key=lambda x: -x[1])


def get_termes_requete(requete_str):
    return pretraiter(requete_str)
