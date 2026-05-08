"""
booleen_classique.py - Modèle booléen classique (ET, OU, NON)
"""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from indexation.preprocesseur import pretraiter


def parse_requete_booleenne(requete):
    """
    Parse une requête booléenne.
    Exemples: "intelligence ET artificielle", "python OU java", "reseaux NON securite"
    Retourne une structure (opérateur, termes/sous-requêtes)
    """
    requete = requete.strip()
    
    # Chercher les opérateurs (priorité : NON > ET > OU)
    # Gérer les parenthèses (simplifié)
    tokens_req = requete.split()
    
    termes = []
    operateur = 'OU'  # par défaut
    exclure = []
    
    i = 0
    while i < len(tokens_req):
        tok = tokens_req[i].upper()
        if tok == 'ET':
            operateur = 'ET'
        elif tok == 'OU':
            operateur = 'OU'
        elif tok == 'NON' and i + 1 < len(tokens_req):
            terme_exclu = pretraiter(tokens_req[i+1])
            exclure.extend(terme_exclu)
            i += 1
        else:
            termes_prepro = pretraiter(tokens_req[i])
            termes.extend(termes_prepro)
        i += 1
    
    return {
        'termes': termes,
        'operateur': operateur,
        'exclure': exclure
    }


def rechercher_booleen_classique(indexeur, requete_str):
    """
    Effectue une recherche booléenne classique.
    Retourne liste de (doc_id, score=1.0) triée.
    """
    parsed = parse_requete_booleenne(requete_str)
    termes = parsed['termes']
    operateur = parsed['operateur']
    exclure = parsed['exclure']
    
    if not termes:
        return []
    
    # Obtenir les docs pour chaque terme
    ensembles_docs = []
    for terme in termes:
        docs = indexeur.get_docs_contenant(terme)
        if docs:
            ensembles_docs.append(docs)
    
    if not ensembles_docs:
        return []
    
    # Appliquer l'opérateur
    if operateur == 'ET':
        resultat = ensembles_docs[0]
        for e in ensembles_docs[1:]:
            resultat = resultat & e
    else:  # OU par défaut
        resultat = set()
        for e in ensembles_docs:
            resultat = resultat | e
    
    # Appliquer NON
    for terme_exclu in exclure:
        docs_exclus = indexeur.get_docs_contenant(terme_exclu)
        resultat = resultat - docs_exclus
    
    # Retourner avec score 1.0 pour tous (booléen pur : pertinent ou pas)
    resultats = [(doc_id, 1.0) for doc_id in resultat]
    
    # Trier par somme TF-IDF pour un classement secondaire
    def score_secondaire(item):
        doc_id = item[0]
        return sum(indexeur.get_tfidf(doc_id, t) for t in termes)
    
    resultats.sort(key=score_secondaire, reverse=True)
    return resultats


def get_termes_requete(requete_str):
    """Extrait les termes de recherche pour l'affichage."""
    parsed = parse_requete_booleenne(requete_str)
    return parsed['termes']
