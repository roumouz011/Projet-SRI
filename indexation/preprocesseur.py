"""
preprocesseur.py - Prétraitement du texte : stopwords, stemming, normalisation
"""
import re
import string

# Stopwords français étendus
STOPWORDS_FR = {
    'le', 'la', 'les', 'un', 'une', 'des', 'de', 'du', 'au', 'aux',
    'et', 'ou', 'mais', 'donc', 'car', 'ni', 'or', 'que', 'qui', 'quoi',
    'dont', 'où', 'ce', 'cet', 'cette', 'ces', 'mon', 'ma', 'mes',
    'ton', 'ta', 'tes', 'son', 'sa', 'ses', 'notre', 'nos', 'votre',
    'vos', 'leur', 'leurs', 'je', 'tu', 'il', 'elle', 'nous', 'vous',
    'ils', 'elles', 'me', 'te', 'se', 'lui', 'y', 'en', 'ne', 'pas',
    'plus', 'par', 'sur', 'sous', 'dans', 'avec', 'sans', 'entre',
    'vers', 'pour', 'contre', 'chez', 'depuis', 'avant', 'après',
    'est', 'sont', 'être', 'avoir', 'été', 'fait', 'faire',
    'peut', 'peuvent', 'comme', 'si', 'même', 'aussi', 'bien',
    'très', 'plus', 'moins', 'tout', 'tous', 'toute', 'toutes',
    'chaque', 'autre', 'autres', 'quel', 'quelle', 'quels', 'quelles',
    'ils', 'elles', 'on', 'se', 'lui', 'leur', 'ici', 'là',
    'ceci', 'cela', 'ça', 'ainsi', 'alors', 'donc', 'puis',
    'lors', 'quand', 'lorsque', 'selon', 'afin', 'afin',
    'the', 'a', 'an', 'of', 'in', 'is', 'are', 'was', 'were',
    'has', 'have', 'had', 'be', 'been', 'do', 'does', 'did',
    'will', 'would', 'could', 'should', 'may', 'might',
    'to', 'from', 'at', 'by', 'for', 'with', 'about',
    'that', 'this', 'these', 'those', 'it', 'its',
}

# Suffixes pour stemming simplifié français
SUFFIXES_FR = [
    'ations', 'ation', 'ements', 'ement', 'iques', 'ique',
    'eurs', 'eur', 'euses', 'euse', 'ants', 'ant', 'antes', 'ante',
    'ments', 'ment', 'ités', 'ité', 'istes', 'iste',
    'iser', 'iser', 'isation', 'isations',
    'ers', 'er', 'ées', 'ée', 'és', 'é',
    'elles', 'elle', 'els', 'el',
    'aux', 'al',
]


def stemmer_mot(mot):
    """Stemming simplifié pour le français."""
    if len(mot) <= 4:
        return mot
    for suffixe in SUFFIXES_FR:
        if mot.endswith(suffixe) and len(mot) - len(suffixe) >= 3:
            return mot[:-len(suffixe)]
    return mot


def normaliser_texte(texte):
    """Met en minuscules et supprime les caractères spéciaux."""
    texte = texte.lower()
    # Remplace les accents par leurs équivalents ASCII pour la normalisation partielle
    remplacements = {
        'é': 'e', 'è': 'e', 'ê': 'e', 'ë': 'e',
        'à': 'a', 'â': 'a', 'ä': 'a',
        'î': 'i', 'ï': 'i',
        'ô': 'o', 'ö': 'o',
        'ù': 'u', 'û': 'u', 'ü': 'u',
        'ç': 'c', 'ñ': 'n',
    }
    for accent, sans_accent in remplacements.items():
        texte = texte.replace(accent, sans_accent)
    # Supprime la ponctuation et les chiffres seuls
    texte = re.sub(r'[^\w\s]', ' ', texte)
    texte = re.sub(r'\b\d+\b', ' ', texte)
    texte = re.sub(r'\s+', ' ', texte).strip()
    return texte


def tokeniser(texte):
    """Découpe le texte en tokens (mots)."""
    texte = normaliser_texte(texte)
    tokens = texte.split()
    # Filtrer les tokens trop courts
    tokens = [t for t in tokens if len(t) >= 2]
    return tokens


def supprimer_stopwords(tokens):
    """Supprime les mots vides de la liste de tokens."""
    return [t for t in tokens if t not in STOPWORDS_FR]


def appliquer_stemming(tokens):
    """Applique le stemming à chaque token."""
    return [stemmer_mot(t) for t in tokens]


def pretraiter(texte, stemming=True):
    """
    Pipeline complet de prétraitement :
    1. Tokenisation
    2. Suppression des stopwords
    3. Stemming (optionnel)
    Retourne la liste des tokens prétraités.
    """
    tokens = tokeniser(texte)
    tokens = supprimer_stopwords(tokens)
    if stemming:
        tokens = appliquer_stemming(tokens)
    return tokens


def pretraiter_requete(requete, stemming=True):
    """Prétraite une requête utilisateur (même pipeline)."""
    return pretraiter(requete, stemming=stemming)


if __name__ == "__main__":
    test = "L'intelligence artificielle est un domaine de l'informatique qui vise à créer des machines."
    print("Texte original:", test)
    print("Tokens prétraités:", pretraiter(test))
    print("Sans stemming:", pretraiter(test, stemming=False))
