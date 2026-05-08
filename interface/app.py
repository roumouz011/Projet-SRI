"""
app.py - Interface graphique Tkinter pour le SRI
"""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import os
import sys
import subprocess
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from indexation.indexeur import Indexeur
from modeles.booleen_classique import rechercher_booleen_classique, get_termes_requete as termes_bc
from modeles.booleen_etendu import rechercher_booleen_etendu, get_termes_requete as termes_be
from modeles.booleen_flou import rechercher_lukasiewicz, rechercher_kraft, get_termes_requete as termes_flou
from modeles.vectoriel import rechercher_vectoriel_cosinus, get_termes_requete as termes_vec


# ─── Palette de couleurs ───────────────────────────────────────────────────────
COULEURS = {
    'bg_principal':   '#0f1117',
    'bg_carte':       '#1a1d27',
    'bg_input':       '#242736',
    'accent':         '#6c63ff',
    'accent2':        '#ff6584',
    'texte':          '#e8e8f0',
    'texte_dim':      '#8888aa',
    'succes':         '#43d98f',
    'warning':        '#ffcc44',
    'bordure':        '#2e3147',
    'selection':      '#2d2f45',
    'hover':          '#252840',
}

MODELES = {
    'Booléen Classique': 'bc',
    'Booléen Étendu':    'be',
    'Flou (Lukasiewicz)':'luka',
    'Flou (Kraft)':      'kraft',
    'Vectoriel Cosinus': 'cos',
}


class SRIApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SRI — Système de Recherche d'Information")
        self.geometry("1100x750")
        self.configure(bg=COULEURS['bg_principal'])
        self.resizable(True, True)

        self.indexeur = None
        self.resultats_actuels = []
        self._dossier_collection = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'collections'
        )

        self._build_ui()
        self._indexer_en_arriere_plan()

    # ──────────────────────────────────────────────────────────────────────────
    # Construction de l'interface
    # ──────────────────────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Barre latérale gauche ──
        self.sidebar = tk.Frame(self, bg=COULEURS['bg_carte'], width=260)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 0))
        self.sidebar.pack_propagate(False)

        self._build_sidebar()

        # ── Zone principale droite ──
        self.main_frame = tk.Frame(self, bg=COULEURS['bg_principal'])
        self.main_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._build_main()

    def _build_sidebar(self):
        # Logo / titre
        logo_frame = tk.Frame(self.sidebar, bg=COULEURS['bg_carte'])
        logo_frame.pack(fill=tk.X, pady=(24, 8), padx=16)

        tk.Label(logo_frame, text="SRI", font=('Courier', 28, 'bold'),
                 fg=COULEURS['accent'], bg=COULEURS['bg_carte']).pack(side=tk.LEFT)
        tk.Label(logo_frame, text="  Recherche", font=('Helvetica', 14),
                 fg=COULEURS['texte'], bg=COULEURS['bg_carte']).pack(side=tk.LEFT, pady=6)

        tk.Frame(self.sidebar, bg=COULEURS['bordure'], height=1).pack(fill=tk.X, padx=16, pady=8)

        # Modèle de recherche
        tk.Label(self.sidebar, text="MODÈLE DE RECHERCHE",
                 font=('Helvetica', 9, 'bold'), fg=COULEURS['texte_dim'],
                 bg=COULEURS['bg_carte']).pack(anchor='w', padx=16, pady=(12, 6))

        self.modele_var = tk.StringVar(value='Vectoriel Cosinus')
        for label in MODELES:
            rb = tk.Radiobutton(
                self.sidebar, text=label,
                variable=self.modele_var, value=label,
                font=('Helvetica', 11), fg=COULEURS['texte'],
                bg=COULEURS['bg_carte'], selectcolor=COULEURS['accent'],
                activebackground=COULEURS['hover'], activeforeground=COULEURS['texte'],
                bd=0, highlightthickness=0, cursor='hand2',
                command=self._on_modele_change
            )
            rb.pack(anchor='w', padx=20, pady=3)

        tk.Frame(self.sidebar, bg=COULEURS['bordure'], height=1).pack(fill=tk.X, padx=16, pady=12)

        # Aide syntaxe
        tk.Label(self.sidebar, text="SYNTAXE DES REQUÊTES",
                 font=('Helvetica', 9, 'bold'), fg=COULEURS['texte_dim'],
                 bg=COULEURS['bg_carte']).pack(anchor='w', padx=16, pady=(0, 6))

        aide_txt = (
            "Exemples :\n"
            "  python\n"
            "  intelligence ET machine\n"
            "  reseaux OU securite\n"
            "  algorithme NON tri\n\n"
            "Opérateurs :\n"
            "  ET  OU  NON\n"
            "(Booléen/Flou/Étendu)"
        )
        tk.Label(self.sidebar, text=aide_txt,
                 font=('Courier', 9), fg=COULEURS['texte_dim'],
                 bg=COULEURS['bg_carte'], justify=tk.LEFT).pack(anchor='w', padx=20)

        tk.Frame(self.sidebar, bg=COULEURS['bordure'], height=1).pack(fill=tk.X, padx=16, pady=12)

        # Statut de l'index
        self.lbl_statut_index = tk.Label(
            self.sidebar, text="⏳ Indexation en cours...",
            font=('Helvetica', 9), fg=COULEURS['warning'],
            bg=COULEURS['bg_carte'], wraplength=230, justify=tk.LEFT
        )
        self.lbl_statut_index.pack(anchor='w', padx=16, pady=4)

        # Bouton re-indexer
        self.btn_reindex = tk.Button(
            self.sidebar, text="↺  Ré-indexer",
            font=('Helvetica', 10), fg=COULEURS['accent'],
            bg=COULEURS['bg_input'], activebackground=COULEURS['selection'],
            activeforeground=COULEURS['accent'], relief=tk.FLAT,
            cursor='hand2', bd=0, padx=10, pady=6,
            command=self._indexer_en_arriere_plan
        )
        self.btn_reindex.pack(padx=16, pady=6, fill=tk.X)

    def _build_main(self):
        # ── En-tête ──
        header = tk.Frame(self.main_frame, bg=COULEURS['bg_principal'])
        header.pack(fill=tk.X, padx=24, pady=(20, 10))

        # Barre de recherche
        search_frame = tk.Frame(header, bg=COULEURS['bg_input'],
                                highlightbackground=COULEURS['accent'],
                                highlightthickness=1)
        search_frame.pack(fill=tk.X)

        self.entry_requete = tk.Entry(
            search_frame, font=('Helvetica', 14),
            fg=COULEURS['texte'], bg=COULEURS['bg_input'],
            insertbackground=COULEURS['accent'],
            relief=tk.FLAT, bd=10
        )
        self.entry_requete.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8)
        self.entry_requete.insert(0, "Entrez votre requête...")
        self.entry_requete.config(fg=COULEURS['texte_dim'])
        self.entry_requete.bind("<FocusIn>", self._clear_placeholder)
        self.entry_requete.bind("<FocusOut>", self._restore_placeholder)
        self.entry_requete.bind("<Return>", lambda e: self._lancer_recherche())

        self.btn_search = tk.Button(
            search_frame, text="🔍",
            font=('Helvetica', 14), fg='white',
            bg=COULEURS['accent'], activebackground=COULEURS['accent2'],
            relief=tk.FLAT, bd=0, padx=14, pady=8,
            cursor='hand2', command=self._lancer_recherche
        )
        self.btn_search.pack(side=tk.RIGHT)

        # ── Barre d'info résultats ──
        self.lbl_info = tk.Label(
            self.main_frame, text="Prêt à rechercher.",
            font=('Helvetica', 10), fg=COULEURS['texte_dim'],
            bg=COULEURS['bg_principal']
        )
        self.lbl_info.pack(anchor='w', padx=24, pady=(4, 0))

        # ── Zone de résultats (scrollable) ──
        container = tk.Frame(self.main_frame, bg=COULEURS['bg_principal'])
        container.pack(fill=tk.BOTH, expand=True, padx=24, pady=8)

        canvas = tk.Canvas(container, bg=COULEURS['bg_principal'],
                           highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient=tk.VERTICAL,
                                  command=canvas.yview)
        self.resultats_frame = tk.Frame(canvas, bg=COULEURS['bg_principal'])

        self.resultats_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=self.resultats_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Bind mousewheel
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(
            int(-1 * (e.delta / 120)), "units"))

        self._afficher_accueil()

    # ──────────────────────────────────────────────────────────────────────────
    # Logique de recherche
    # ──────────────────────────────────────────────────────────────────────────

    def _indexer_en_arriere_plan(self):
        self.lbl_statut_index.config(
            text="⏳ Indexation en cours...", fg=COULEURS['warning']
        )
        self.btn_search.config(state=tk.DISABLED)

        def _indexer():
            idx = Indexeur()
            idx.indexer_collection(self._dossier_collection)
            self.indexeur = idx
            self.after(0, self._on_index_pret)

        threading.Thread(target=_indexer, daemon=True).start()

    def _on_index_pret(self):
        nb = self.indexeur.nb_docs
        nb_termes = len(self.indexeur.index_inverse)
        self.lbl_statut_index.config(
            text=f"✅ Index prêt\n{nb} docs · {nb_termes} termes",
            fg=COULEURS['succes']
        )
        self.btn_search.config(state=tk.NORMAL)
        self.lbl_info.config(text=f"Index chargé : {nb} documents indexés.")

    def _lancer_recherche(self):
        if not self.indexeur:
            messagebox.showwarning("Indexation", "L'index est en cours de construction, veuillez patienter.")
            return

        requete = self.entry_requete.get().strip()
        if not requete or requete == "Entrez votre requête...":
            messagebox.showwarning("Requête vide", "Veuillez saisir une requête.")
            return

        modele_label = self.modele_var.get()
        modele_code = MODELES[modele_label]

        t0 = time.time()
        try:
            if modele_code == 'bc':
                resultats = rechercher_booleen_classique(self.indexeur, requete)
                termes = termes_bc(requete)
            elif modele_code == 'be':
                resultats = rechercher_booleen_etendu(self.indexeur, requete)
                termes = termes_be(requete)
            elif modele_code == 'luka':
                resultats = rechercher_lukasiewicz(self.indexeur, requete)
                termes = termes_flou(requete)
            elif modele_code == 'kraft':
                resultats = rechercher_kraft(self.indexeur, requete)
                termes = termes_flou(requete)
            else:  # cos
                resultats = rechercher_vectoriel_cosinus(self.indexeur, requete)
                termes = termes_vec(requete)
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la recherche :\n{e}")
            return

        duree = time.time() - t0
        self.resultats_actuels = resultats

        nb_res = len(resultats)
        self.lbl_info.config(
            text=f"{nb_res} résultat(s) ({duree:.3f}s) — Modèle : {modele_label}"
        )
        self._afficher_resultats(resultats, termes, modele_label)

    def _on_modele_change(self):
        pass

    # ──────────────────────────────────────────────────────────────────────────
    # Affichage des résultats
    # ──────────────────────────────────────────────────────────────────────────

    def _vider_resultats(self):
        for widget in self.resultats_frame.winfo_children():
            widget.destroy()

    def _afficher_accueil(self):
        self._vider_resultats()
        msg_frame = tk.Frame(self.resultats_frame, bg=COULEURS['bg_principal'])
        msg_frame.pack(pady=60)

        tk.Label(msg_frame, text="🔍", font=('Helvetica', 48),
                 fg=COULEURS['accent'], bg=COULEURS['bg_principal']).pack()
        tk.Label(msg_frame, text="Saisissez une requête pour commencer",
                 font=('Helvetica', 16), fg=COULEURS['texte_dim'],
                 bg=COULEURS['bg_principal']).pack(pady=12)
        tk.Label(msg_frame,
                 text="Choisissez un modèle dans le panneau gauche,\npuis appuyez sur Entrée ou cliquez 🔍",
                 font=('Helvetica', 11), fg=COULEURS['texte_dim'],
                 bg=COULEURS['bg_principal']).pack()

    def _afficher_resultats(self, resultats, termes, modele_label):
        self._vider_resultats()

        if not resultats:
            tk.Label(self.resultats_frame,
                     text="Aucun document trouvé pour cette requête.",
                     font=('Helvetica', 13), fg=COULEURS['warning'],
                     bg=COULEURS['bg_principal']).pack(pady=40)
            return

        for rang, (doc_id, score) in enumerate(resultats[:30]):
            self._creer_carte_resultat(rang + 1, doc_id, score, termes)

    def _creer_carte_resultat(self, rang, doc_id, score, termes):
        doc = self.indexeur.documents[doc_id]
        nom = doc['nom']
        type_doc = doc['type']
        chemin = doc['chemin']

        # Extrait pertinent
        extrait = self.indexeur.get_extrait(doc_id, termes, nb_lignes=2)
        extrait = extrait[:200] + "..." if len(extrait) > 200 else extrait
        extrait = self._surligner_termes(extrait, termes)

        # Couleur selon type
        couleurs_type = {
            'PDF':  ('#ff6b6b', '📄'),
            'HTML': ('#4ecdc4', '🌐'),
            'TXT':  ('#ffe66d', '📝'),
            'DOCX': ('#a8dadc', '📃'),
        }
        couleur_type, icone_type = couleurs_type.get(type_doc, ('#aaaaaa', '📁'))

        # Carte
        carte = tk.Frame(
            self.resultats_frame, bg=COULEURS['bg_carte'],
            highlightbackground=COULEURS['bordure'], highlightthickness=1,
            cursor='hand2'
        )
        carte.pack(fill=tk.X, pady=5, padx=2, ipady=4)

        # Effet hover
        def _hover_on(e, c=carte):
            c.config(highlightbackground=COULEURS['accent'])
        def _hover_off(e, c=carte):
            c.config(highlightbackground=COULEURS['bordure'])
        carte.bind("<Enter>", _hover_on)
        carte.bind("<Leave>", _hover_off)
        carte.bind("<Button-1>", lambda e, ch=chemin: self._ouvrir_document(ch))

        # ── En-tête de la carte ──
        header = tk.Frame(carte, bg=COULEURS['bg_carte'])
        header.pack(fill=tk.X, padx=12, pady=(8, 2))

        # Numéro de rang
        tk.Label(header, text=f"#{rang:02d}",
                 font=('Courier', 10, 'bold'), fg=COULEURS['texte_dim'],
                 bg=COULEURS['bg_carte']).pack(side=tk.LEFT, padx=(0, 8))

        # Badge type
        tk.Label(header, text=f"{icone_type} {type_doc}",
                 font=('Helvetica', 9, 'bold'), fg=couleur_type,
                 bg=COULEURS['bg_carte']).pack(side=tk.LEFT)

        # Nom du fichier
        tk.Label(header, text=f"  {nom}",
                 font=('Helvetica', 11), fg=COULEURS['texte'],
                 bg=COULEURS['bg_carte']).pack(side=tk.LEFT)

        # Score
        score_pct = f"{score * 100:.1f}%" if score <= 1.0 else f"{score:.4f}"
        couleur_score = COULEURS['succes'] if score > 0.5 else (
            COULEURS['warning'] if score > 0.2 else COULEURS['accent2']
        )
        score_label = tk.Label(header, text=f"Score : {score_pct}",
                 font=('Helvetica', 10, 'bold'), fg=couleur_score,
                 bg=COULEURS['bg_carte'])
        score_label.pack(side=tk.RIGHT, padx=4)

        # Barre de score
        barre_frame = tk.Frame(carte, bg=COULEURS['bg_carte'])
        barre_frame.pack(fill=tk.X, padx=12, pady=2)

        barre_bg = tk.Frame(barre_frame, bg=COULEURS['bg_input'], height=4)
        barre_bg.pack(fill=tk.X)
        pct = min(score, 1.0) if score <= 1.0 else min(score / 10, 1.0)
        if pct > 0:
            barre_bg.update_idletasks()
            barre_bg.bind("<Configure>", lambda e, s=pct, c=couleur_score, bf=barre_bg:
                self._dessiner_barre(bf, s, c))

        # Extrait
        tk.Label(carte, text=extrait,
                 font=('Helvetica', 10), fg=COULEURS['texte_dim'],
                 bg=COULEURS['bg_carte'], wraplength=750, justify=tk.LEFT,
                 anchor='w').pack(fill=tk.X, padx=12, pady=(2, 4))

        # Chemin (cliquable)
        tk.Label(carte,
                 text=f"📂 {chemin}  •  Cliquer pour ouvrir",
                 font=('Helvetica', 8), fg=COULEURS['accent'],
                 bg=COULEURS['bg_carte']).pack(anchor='w', padx=12, pady=(0, 6))

        # Propager le clic aux enfants
        for child in carte.winfo_children():
            child.bind("<Button-1>", lambda e, ch=chemin: self._ouvrir_document(ch))
            child.bind("<Enter>", _hover_on)
            child.bind("<Leave>", _hover_off)

    def _dessiner_barre(self, frame, pct, couleur):
        for w in frame.winfo_children():
            w.destroy()
        width = int(frame.winfo_width() * pct)
        if width > 0:
            tk.Frame(frame, bg=couleur, height=4, width=width).place(x=0, y=0)

    def _surligner_termes(self, texte, termes):
        """Ajoute des marqueurs visuels autour des termes trouvés."""
        if not termes:
            return texte
        import re
        for terme in termes:
            pattern = re.compile(re.escape(terme[:4]), re.IGNORECASE)
            texte = pattern.sub(lambda m: f"[{m.group()}]", texte, count=3)
        return texte

    def _ouvrir_document(self, chemin):
        """Ouvre le document avec l'application par défaut du système."""
        try:
            if sys.platform.startswith('linux'):
                subprocess.Popen(['xdg-open', chemin])
            elif sys.platform == 'darwin':
                subprocess.Popen(['open', chemin])
            elif sys.platform == 'win32':
                os.startfile(chemin)
        except Exception as e:
            messagebox.showerror("Ouverture impossible", f"Impossible d'ouvrir le fichier :\n{e}")

    # ──────────────────────────────────────────────────────────────────────────
    # Utilitaires
    # ──────────────────────────────────────────────────────────────────────────

    def _clear_placeholder(self, event):
        if self.entry_requete.get() == "Entrez votre requête...":
            self.entry_requete.delete(0, tk.END)
            self.entry_requete.config(fg=COULEURS['texte'])

    def _restore_placeholder(self, event):
        if not self.entry_requete.get():
            self.entry_requete.insert(0, "Entrez votre requête...")
            self.entry_requete.config(fg=COULEURS['texte_dim'])


def lancer():
    app = SRIApp()
    app.mainloop()


if __name__ == "__main__":
    lancer()
