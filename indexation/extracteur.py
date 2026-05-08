"""
extracteur.py - Extraction du texte brut depuis PDF, TXT, HTML, DOCX
"""
import os
import re
import zipfile
import struct


def extraire_texte_txt(chemin):
    """Extrait le texte d'un fichier TXT."""
    encodings = ['utf-8', 'latin-1', 'cp1252']
    for enc in encodings:
        try:
            with open(chemin, 'r', encoding=enc) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    return ""


def extraire_texte_html(chemin):
    """Extrait le texte brut d'un fichier HTML."""
    try:
        with open(chemin, 'r', encoding='utf-8', errors='replace') as f:
            contenu = f.read()
        # Suppression des balises HTML
        texte = re.sub(r'<script[^>]*>.*?</script>', ' ', contenu, flags=re.DOTALL | re.IGNORECASE)
        texte = re.sub(r'<style[^>]*>.*?</style>', ' ', texte, flags=re.DOTALL | re.IGNORECASE)
        texte = re.sub(r'<[^>]+>', ' ', texte)
        texte = re.sub(r'&nbsp;', ' ', texte)
        texte = re.sub(r'&amp;', '&', texte)
        texte = re.sub(r'&lt;', '<', texte)
        texte = re.sub(r'&gt;', '>', texte)
        texte = re.sub(r'&[a-zA-Z]+;', ' ', texte)
        texte = re.sub(r'\s+', ' ', texte).strip()
        return texte
    except Exception as e:
        print(f"Erreur HTML {chemin}: {e}")
        return ""


def extraire_texte_pdf(chemin):
    """Extrait le texte d'un fichier PDF (lecture brute des flux de contenu)."""
    try:
        with open(chemin, 'rb') as f:
            contenu = f.read()
        
        # Extraction des chaînes de texte entre parenthèses dans les flux PDF
        texte_brut = contenu.decode('latin-1', errors='replace')
        
        # Extraction des blocs BT...ET (text blocks)
        blocs = re.findall(r'BT(.*?)ET', texte_brut, re.DOTALL)
        mots = []
        for bloc in blocs:
            # Extraire le contenu entre parenthèses (chaînes PDF)
            chaines = re.findall(r'\(([^)]*)\)', bloc)
            for c in chaines:
                c = c.replace('\\(', '(').replace('\\)', ')').replace('\\n', ' ')
                if c.strip():
                    mots.append(c.strip())
        
        texte = ' '.join(mots)
        texte = re.sub(r'\s+', ' ', texte).strip()
        
        if len(texte) < 20:
            # Fallback: extraction directe de chaînes lisibles
            chaînes_lisibles = re.findall(r'[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ\s\-,.:;!?\'"]{10,}', texte_brut)
            texte = ' '.join(chaînes_lisibles[:100])
        
        return texte
    except Exception as e:
        print(f"Erreur PDF {chemin}: {e}")
        return ""


def extraire_texte_docx(chemin):
    """Extrait le texte d'un fichier DOCX (archive ZIP contenant du XML)."""
    try:
        with zipfile.ZipFile(chemin, 'r') as z:
            if 'word/document.xml' in z.namelist():
                with z.open('word/document.xml') as f:
                    xml_content = f.read().decode('utf-8', errors='replace')
                # Extraction du texte depuis les balises w:t
                textes = re.findall(r'<w:t[^>]*>(.*?)</w:t>', xml_content)
                texte = ' '.join(textes)
                texte = re.sub(r'\s+', ' ', texte).strip()
                return texte
    except Exception as e:
        print(f"Erreur DOCX {chemin}: {e}")
    return ""


def extraire_texte(chemin):
    """Extrait le texte d'un document selon son extension."""
    ext = os.path.splitext(chemin)[1].lower()
    if ext == '.txt':
        return extraire_texte_txt(chemin)
    elif ext == '.html' or ext == '.htm':
        return extraire_texte_html(chemin)
    elif ext == '.pdf':
        return extraire_texte_pdf(chemin)
    elif ext == '.docx':
        return extraire_texte_docx(chemin)
    else:
        return ""


def get_type_document(chemin):
    """Retourne le type du document."""
    ext = os.path.splitext(chemin)[1].lower()
    types = {'.txt': 'TXT', '.html': 'HTML', '.htm': 'HTML', '.pdf': 'PDF', '.docx': 'DOCX'}
    return types.get(ext, 'INCONNU')


if __name__ == "__main__":
    # Test rapide
    import sys
    if len(sys.argv) > 1:
        chemin = sys.argv[1]
        texte = extraire_texte(chemin)
        print(f"Type: {get_type_document(chemin)}")
        print(f"Texte ({len(texte)} chars): {texte[:300]}...")
