"""
booleen_etendu.py - Modèle booléen étendu (p-norm, p=2)
"""
import math
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from indexation.preprocesseur import pretraiter
from modeles.booleen_classique import parse_requete_booleenne


def rechercher_booleen_etendu(indexeur, requete_str, p=2):
    """
    Modèle booléen étendu avec p-norme.
    Score ET  = 1 - (1/n * sum((1 - w_i)^p))^(1/p)
    Score OU  = (1/n * sum(w_i^p))^(1/p)
    """
    parsed = parse_requete_booleenne(requete_str)
    termes = parsed['termes']
    operateur = parsed['operateur']
    exclure = parsed['exclure']

    if not termes:
        return []

    resultats = {}

    for doc_id in indexeur.documents:
        # Récupérer les poids TF-IDF normalisés pour chaque terme
        norme = indexeur.documents[doc_id].get('norme_vecteur', 1.0)
        poids = []
        for terme in termes:
            tfidf = indexeur.get_tfidf(doc_id, terme)
            # Normaliser entre 0 et 1
            w = min(tfidf / (norme + 1e-10), 1.0) if norme > 0 else 0.0
            poids.append(w)

        if not poids:
            continue

        n = len(poids)

        if operateur == 'ET':
            # Score ET (p-norme)
            somme = sum((1 - w) ** p for w in poids)
            score = 1 - (somme / n) ** (1.0 / p)
        else:
            # Score OU (p-norme)
            somme = sum(w ** p for w in poids)
            score = (somme / n) ** (1.0 / p)

        # Pénaliser les termes exclus
        for terme_exclu in exclure:
            w_exclu = indexeur.get_tfidf(doc_id, terme_exclu)
            if w_exclu > 0:
                score *= (1 - min(w_exclu / (norme + 1e-10), 1.0))

        if score > 0.001:
            resultats[doc_id] = score

    resultats_liste = sorted(resultats.items(), key=lambda x: -x[1])
    return resultats_liste


def get_termes_requete(requete_str):
    parsed = parse_requete_booleenne(requete_str)
    return parsed['termes']
