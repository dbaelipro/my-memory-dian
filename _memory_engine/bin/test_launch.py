#!/usr/bin/env python3
"""Usage : python3 _memory_engine/bin/test_launch.py — vérifie, sur un dépôt Git temporaire, que `sessions.py` refuse un passage en
`running` sans trace de validation point par point, et ne dit rien des projets déjà lancés."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "sessions.py"
failed = 0


def check(label, ok):
    global failed
    failed += not ok
    print(f"{'OK' if ok else 'KO'} — {label}")


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "_memory_engine" / "bin").mkdir(parents=True)
    shutil.copy(SCRIPT, root / "_memory_engine" / "bin")

    def git(*args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args], cwd=root, check=True, capture_output=True)

    def fiche(area, phase, body="", extra=""):
        f = root / "areas" / area / "projects" / "01-Essai.md"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(f"---\ntype: project\nphase: {phase}\nweight: 10\nupdated: 2026-01-01\nsession: https://claude.ai/code/session_x\n{extra}---\n# 01-Essai\n\n## Cohérence\n{body}\n\n## Journal\n", encoding="utf-8")

    def refused(area):
        out = subprocess.run([sys.executable, "-B", str(root / "_memory_engine/bin/sessions.py")], capture_output=True, text=True).stdout
        return next((l for l in out.splitlines() if f"areas/{area}/" in l and "passage en `running`" in l), "")

    def trace(*lines):
        return "### Validation au lancement\n" + "\n".join(f"- {l}" for l in lines)

    fiche("Potager", "running")
    check("hors Git : rien à comparer, rien de dit", not refused("Potager"))
    fiche("Potager", "organizing")
    fiche("Verger", "running")
    fiche("Serre", "monitoring")
    git("init", "-q"); git("add", "-A"); git("commit", "-qm", "départ")
    check("projet déjà lancé avant la règle : pas inquiété", not refused("Verger"))
    fiche("Serre", "running")
    check("réouverture d'un projet terminé : pas un lancement", not refused("Serre"))
    check("encore en `organizing` : rien", not refused("Potager"))
    fiche("Potager", "running", "%% validés au lancement le 2026-01-05 (« Ok lançons »). %%")
    check("« ok lançons » en commentaire : refusé, les trois points nommés", "objectif, critères, cohérence" in refused("Potager"))
    ok = "« Ok lançons » (dit le 2026-01-05)"
    fiche("Potager", "running", trace(f"Objectif : {ok}", f"Critères : {ok}", f"Cohérence : {ok}"))
    check("un même accord pour les trois points : refusé", "un seul accord" in refused("Potager"))
    fiche("Potager", "running", trace("Objectif : « Oui, nourrir la maison » (dit le 2026-01-05)", "Critères : à valider"))
    check("critères et cohérence non validés : refusé, l'objectif n'est pas redemandé", "(critères, cohérence)" in refused("Potager"))
    full = trace("Objectif : « Oui, nourrir la maison » (dit le 2026-01-05)", "Critères : « Les deux me vont » (dit le 2026-01-05)", "Cohérence : « D'accord avec la réserve » (dit le 2026-01-05)")
    fiche("Potager", "running", full)
    check("trois points validés avec leurs mots : accepté", not refused("Potager"))
    fiche("Potager", "running", full.replace("01-05", "13-45"))
    check("dates impossibles : refusé", bool(refused("Potager")))
    fiche("Potager", "running", trace("Kickoff : « C'est vraiment bien » (dit le 2026-01-05)"), "autonomous: true\n")
    check("projet autonome : le kickoff suffit", not refused("Potager"))
    fiche("Potager", "running", "", "autonomous: true\n")
    check("projet autonome sans kickoff validé : refusé", "kickoff" in refused("Potager"))
    fiche("Neuf", "running")
    check("fiche neuve ouverte directement en `running` : refusée", bool(refused("Neuf")))

print("Tout passe" if not failed else f"{failed} contrôle(s) en échec")
sys.exit(1 if failed else 0)
