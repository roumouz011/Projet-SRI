"""
main.py - Point d'entrée du Système de Recherche d'Information (SRI)
Usage :
    python main.py                 # Lance l'interface graphique Tkinter
    python main.py --cli "requete" # Mode ligne de commande
    python main.py --index         # Ré-indexer uniquement
"""
import sys
import os
import time

# Ajouter le répertoire racine au path Python
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

COLLECTION_DIR = os.path.join(BASE_DIR, 'collections')


def lancer_gui():
    """Lance l'interface graphique Tkinter."""
    try:
        import tkinter
    except ImportError:
        print("❌ Tkinter n'est pas disponible.")
        print("   Installez-le avec : sudo apt-get install python3-tk")
        sys.exit(1)

    from interface.app import lancer
    print("✅ Lancement de l'interface graphique SRI...")
    lancer()


def lancer_cli(requete, modele='cos'):
    """Mode ligne de commande pour tester les modèles."""
    from indexation.indexeur import Indexeur
    from modeles.booleen_classique import rechercher_booleen_classique
    from modeles.booleen_etendu import rechercher_booleen_etendu
    from modeles.booleen_flou import rechercher_lukasiewicz, rechercher_kraft
    from modeles.vectoriel import rechercher_vectoriel_cosinus

    print(f"\n{'='*60}")
    print(f" SRI — Requête : '{requete}'  |  Modèle : {modele}")
    print(f"{'='*60}")

    # Indexation
    print("\nIndexation de la collection...")
    t0 = time.time()
    idx = Indexeur()
    idx.indexer_collection(COLLECTION_DIR)
    print(f"Index construit en {time.time()-t0:.2f}s ({idx.nb_docs} docs)\n")

    # Recherche
    t1 = time.time()
    if modele == 'bc':
        resultats = rechercher_booleen_classique(idx, requete)
    elif modele == 'be':
        resultats = rechercher_booleen_etendu(idx, requete)
    elif modele == 'luka':
        resultats = rechercher_lukasiewicz(idx, requete)
    elif modele == 'kraft':
        resultats = rechercher_kraft(idx, requete)
    else:
        resultats = rechercher_vectoriel_cosinus(idx, requete)

    duree = time.time() - t1
    print(f"{len(resultats)} résultat(s) en {duree:.3f}s\n")

    for rang, (doc_id, score) in enumerate(resultats[:10], 1):
        doc = idx.documents[doc_id]
        print(f"  #{rang:02d}  [{doc['type']}]  {doc['nom']}")
        print(f"       Score : {score:.4f}")
        extrait = idx.get_extrait(doc_id, requete.split(), nb_lignes=1)
        if extrait:
            print(f"       Extrait : {extrait[:120]}...")
        print()


def indexer_seulement():
    """Lance uniquement l'indexation et affiche les statistiques."""
    from indexation.indexeur import Indexeur
    print("Indexation de la collection...")
    t0 = time.time()
    idx = Indexeur()
    idx.indexer_collection(COLLECTION_DIR)
    print(f"\n✅ Indexation terminée en {time.time()-t0:.2f}s")
    print(f"   Documents : {idx.nb_docs}")
    print(f"   Termes uniques : {len(idx.index_inverse)}")
    print("\nTop 20 termes (par IDF) :")
    top_idf = sorted(idx.idf.items(), key=lambda x: -x[1])[:20]
    for terme, idf in top_idf:
        print(f"   {terme:<20} IDF={idf:.3f}")


# ─── Point d'entrée ───────────────────────────────────────────────────────────
if __name__ == "__main__":
    args = sys.argv[1:]

    if '--index' in args:
        indexer_seulement()

    elif '--cli' in args:
        idx = args.index('--cli')
        if idx + 1 < len(args):
            requete = args[idx + 1]
            modele = args[idx + 2] if idx + 2 < len(args) else 'cos'
            lancer_cli(requete, modele)
        else:
            print("Usage : python main.py --cli \"ma requête\" [bc|be|luka|kraft|cos]")

    else:
        lancer_gui()
