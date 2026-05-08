# TP5 – Mini-projet SRI
## Système Complet de Recherche d'Information

---

## Structure du projet

```
TP5_SRI/
├── main.py                     # Point d'entrée principal
├── README.md                   # Ce fichier
│
├── indexation/
│   ├── extracteur.py           # Extraction texte (PDF, TXT, HTML, DOCX)
│   ├── preprocesseur.py        # Stopwords, stemming, normalisation
│   └── indexeur.py             # Construction index inversé + TF-IDF
│
├── modeles/
│   ├── booleen_classique.py    # Modèle booléen ET / OU / NON
│   ├── booleen_etendu.py       # Modèle booléen étendu (p-norme, p=2)
│   ├── booleen_flou.py         # Logique floue (Lukasiewicz + Kraft)
│   └── vectoriel.py            # Similarité Cosinus (TF-IDF)
│
├── interface/
│   └── app.py                  # Interface graphique Tkinter
│
└── collections/
    ├── pdf/                    # 10 documents PDF
    ├── txt/                    # 10 documents TXT
    ├── html/                   # 10 documents HTML
    └── docx/                   # 10 documents DOCX
```

---

## Prérequis

- Python 3.8+
- Aucune bibliothèque externe requise (toutes les dépendances font partie de la bibliothèque standard Python)
- Tkinter (inclus avec Python sur la plupart des systèmes)

> **Linux** : `sudo apt-get install python3-tk`
> **Windows/macOS** : Tkinter est inclus par défaut

---

## Lancement

### Interface graphique (recommandé)
```bash
python main.py
```

### Mode ligne de commande
```bash
# Modèle vectoriel cosinus (défaut)
python main.py --cli "intelligence artificielle" cos

# Modèle booléen classique
python main.py --cli "intelligence ET machine" bc

# Modèle booléen étendu
python main.py --cli "reseaux OU securite" be

# Modèle flou Lukasiewicz
python main.py --cli "algorithme NON tri" luka

# Modèle flou Kraft
python main.py --cli "cloud computing" kraft
```

### Ré-indexer uniquement
```bash
python main.py --index
```

---

## Modèles de recherche implémentés

### 1. Booléen Classique (`bc`)
- Utilise les opérateurs **ET**, **OU**, **NON**
- Résultat binaire : un document est pertinent (1) ou non (0)
- Classement secondaire par somme TF-IDF

**Syntaxe** : `intelligence ET artificielle`, `python OU java`, `reseaux NON securite`

### 2. Booléen Étendu (`be`)
- Généralisation du modèle booléen avec la **p-norme** (p=2)
- Scores graduels entre 0 et 1
- **ET** : `score = 1 - (1/n · Σ(1-wᵢ)^p)^(1/p)`
- **OU** : `score = (1/n · Σwᵢ^p)^(1/p)`

### 3. Flou Lukasiewicz (`luka`)
- Opérateurs flous basés sur la logique de Łukasiewicz
- **ET** : `max(0, a + b - 1)`
- **OU** : `min(1, a + b)`
- **NON** : `1 - a`

### 4. Flou Kraft (`kraft`)
- Opérateurs flous min/max (logique de Zadeh)
- **ET** : `min(a, b)`
- **OU** : `max(a, b)`
- **NON** : `1 - a`

### 5. Vectoriel Cosinus (`cos`)
- Représentation vectorielle TF-IDF
- Similarité : `cos(d,q) = (d·q) / (|d|·|q|)`
- Meilleur pour les requêtes en langage naturel

---

## Pipeline de prétraitement

1. **Extraction** du texte brut selon le format (PDF/TXT/HTML/DOCX)
2. **Normalisation** : minuscules, suppression accents, ponctuation
3. **Tokenisation** : découpage en mots
4. **Suppression stopwords** : ~80 mots vides français/anglais
5. **Stemming** : réduction aux racines (suffixes français)
6. **Calcul TF-IDF** : pondération des termes

---

## Analyse comparative des modèles

| Modèle | Type de score | Avantages | Inconvénients |
|--------|--------------|-----------|---------------|
| Booléen classique | Binaire (0/1) | Simple, précis | Tout ou rien, rigide |
| Booléen étendu | Graduel [0,1] | Plus nuancé que classique | Sensible au paramètre p |
| Flou Lukasiewicz | Graduel [0,1] | Gère l'imprécision | Peut saturer à 0 ou 1 |
| Flou Kraft (min/max) | Graduel [0,1] | Robuste, intuitif | Ignorer les petits poids |
| Vectoriel Cosinus | Graduel [0,1] | Meilleure pertinence, scalaire | Plus coûteux |

---

## Collection de documents (40 documents)

| Type | Nombre | Sujets |
|------|--------|--------|
| PDF  | 10 | Algorithmes, réseaux, sécurité, cloud, IA, NLP... |
| TXT  | 10 | IA, Python, bases de données, informatique générale |
| HTML | 10 | Web, réseaux, cloud, développement |
| DOCX | 10 | SRI, modèles de recherche, data science, DevOps... |

---

## Auteur
Projet réalisé dans le cadre du module SRI – Département Informatique
