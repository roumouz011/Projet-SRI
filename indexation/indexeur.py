"""
indexeur.py - Construction de l'index inversé et calcul TF-IDF
"""
import os
import math
import glob
import json
import sys

# Ajouter le répertoire parent au path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from indexation.extracteur import extraire_texte, get_type_document
from indexation.preprocesseur import pretraiter, tokeniser, normaliser_texte


class Indexeur:
    """
    Construit et maintient l'index inversé d'une collection de documents.
    Calcule les poids TF-IDF pour chaque terme dans chaque document.
    """

    def __init__(self):
        # index_inverse[terme] = {doc_id: tf_idf, ...}
        self.index_inverse = {}
        # documents[doc_id] = {chemin, nom, type, texte_brut, tokens, taille_vecteur}
        self.documents = {}
        # tf[doc_id][terme] = fréquence normalisée
        self.tf = {}
        # idf[terme] = log(N / df)
        self.idf = {}
        # tfidf[doc_id][terme] = tf * idf
        self.tfidf = {}
        self.nb_docs = 0

    def indexer_collection(self, dossier_collection):
        """Indexe tous les documents d'un dossier."""
        extensions = ['**/*.txt', '**/*.html', '**/*.htm', '**/*.pdf', '**/*.docx']
        chemins = []
        for pattern in extensions:
            chemins.extend(glob.glob(os.path.join(dossier_collection, pattern), recursive=True))

        print(f"Indexation de {len(chemins)} documents...")
        self.documents = {}
        self.tf = {}

        for i, chemin in enumerate(chemins):
            doc_id = i
            texte_brut = extraire_texte(chemin)
            tokens = pretraiter(texte_brut, stemming=True)
            tokens_bruts = tokeniser(texte_brut.lower())  # pour l'extrait

            self.documents[doc_id] = {
                'chemin': chemin,
                'nom': os.path.basename(chemin),
                'type': get_type_document(chemin),
                'texte_brut': texte_brut,
                'tokens_bruts': tokens_bruts,
                'tokens': tokens,
            }

            # Calcul TF (fréquence normalisée)
            freq = {}
            for token in tokens:
                freq[token] = freq.get(token, 0) + 1
            max_freq = max(freq.values()) if freq else 1
            self.tf[doc_id] = {terme: count / max_freq for terme, count in freq.items()}

        self.nb_docs = len(self.documents)

        # Calcul IDF
        df = {}  # document frequency
        for doc_id, tf_doc in self.tf.items():
            for terme in tf_doc:
                df[terme] = df.get(terme, 0) + 1

        self.idf = {}
        for terme, freq_doc in df.items():
            self.idf[terme] = math.log((self.nb_docs + 1) / (freq_doc + 1)) + 1  # lissage

        # Calcul TF-IDF et construction de l'index inversé
        self.tfidf = {}
        self.index_inverse = {}
        for doc_id, tf_doc in self.tf.items():
            self.tfidf[doc_id] = {}
            for terme, tf_val in tf_doc.items():
                idf_val = self.idf.get(terme, 0)
                score = tf_val * idf_val
                self.tfidf[doc_id][terme] = score
                if terme not in self.index_inverse:
                    self.index_inverse[terme] = {}
                self.index_inverse[terme][doc_id] = score

        # Calcul de la norme des vecteurs TF-IDF pour la similarité cosinus
        for doc_id in self.documents:
            norme = math.sqrt(sum(v ** 2 for v in self.tfidf[doc_id].values()))
            self.documents[doc_id]['norme_vecteur'] = norme if norme > 0 else 1.0

        print(f"Indexation terminée. {self.nb_docs} documents, {len(self.index_inverse)} termes uniques.")
        return self

    def get_docs_contenant(self, terme):
        """Retourne l'ensemble des doc_ids contenant ce terme."""
        return set(self.index_inverse.get(terme, {}).keys())

    def get_tfidf(self, doc_id, terme):
        """Retourne le score TF-IDF d'un terme dans un document."""
        return self.tfidf.get(doc_id, {}).get(terme, 0.0)

    def get_vecteur_tfidf(self, doc_id):
        """Retourne le vecteur TF-IDF complet d'un document."""
        return self.tfidf.get(doc_id, {})

    def get_tous_termes(self):
        """Retourne l'ensemble de tous les termes de l'index."""
        return set(self.index_inverse.keys())

    def get_extrait(self, doc_id, termes_requete, nb_lignes=2):
        """
        Extrait deux lignes du texte brut contenant les termes de la requête.
        """
        texte = self.documents[doc_id].get('texte_brut', '')
        if not texte:
            return ""

        import re as _re
        phrases = _re.split(r'[.!?\n]+', texte)
        phrases = [p.strip() for p in phrases if len(p.strip()) > 20]

        # Chercher les phrases contenant des termes de la requête
        from indexation.preprocesseur import normaliser_texte
        termes_norm = set(normaliser_texte(' '.join(termes_requete)).split())

        meilleures = []
        for phrase in phrases:
            phrase_norm = normaliser_texte(phrase)
            score = sum(1 for t in termes_norm if t in phrase_norm)
            if score > 0:
                meilleures.append((score, phrase))

        meilleures.sort(key=lambda x: -x[0])
        extraits = [p for _, p in meilleures[:nb_lignes]]

        if not extraits and phrases:
            extraits = phrases[:nb_lignes]

        return ' ... '.join(extraits[:nb_lignes])

    def sauvegarder(self, chemin_index):
        """Sauvegarde l'index en JSON."""
        data = {
            'nb_docs': self.nb_docs,
            'idf': self.idf,
            'tfidf': {str(k): v for k, v in self.tfidf.items()},
            'documents': {
                str(k): {
                    'chemin': v['chemin'],
                    'nom': v['nom'],
                    'type': v['type'],
                    'texte_brut': v['texte_brut'][:500],
                    'norme_vecteur': v['norme_vecteur']
                }
                for k, v in self.documents.items()
            }
        }
        with open(chemin_index, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"Index sauvegardé dans {chemin_index}")


if __name__ == "__main__":
    import sys
    dossier = sys.argv[1] if len(sys.argv) > 1 else "./collections"
    idx = Indexeur()
    idx.indexer_collection(dossier)
    print("\nExemple - termes contenant 'intellig':")
    termes = [t for t in idx.get_tous_termes() if 'intellig' in t][:5]
    print(termes)
