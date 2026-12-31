#!/usr/bin/env python3
"""Usage : python3 _memory_engine/bin/test_sessions.py — vérifie, sur une mémoire temporaire, le blocage au lancement (`sessions.py gate`) :
bloqué si l'area du projet a atteint son plafond de projets actifs, aucune contrainte entre areas, tous les projets en cours listés,
rien d'écrit, passage par annulation d'un actif de l'area ; noms proches, plafond de 2, phases mal écrites, annulation essayée avant d'être écrite ;
l'état d'une area (`gate "<Area>/"`) ; puis, sur une autre mémoire, la régénération de SESSIONS.md : activités, projet autonome, closing à finir, tableaux des Readme, liens."""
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
    (root / "areas").mkdir()
    shutil.copy(SCRIPT, root / "_memory_engine" / "bin")

    def note(area, name, phase, weight, extra=""):
        f = root / "areas" / area / "projects" / f"{name}.md"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(f"---\ntype: project\nphase: {phase}\nweight: {weight}\nupdated: 2026-01-01\n{extra}---\n# {name}\n", encoding="utf-8")
        return f

    def gate(*args):
        r = subprocess.run([sys.executable, "-B", str(root / "_memory_engine" / "bin" / "sessions.py"), "gate", *args], capture_output=True, text=True)
        return r.returncode, r.stdout

    def state():
        return {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}

    check("aucun projet en cours : un nouveau passe", gate("Jardin/01-Semis")[0] == 1)  # area inconnue : à préciser
    (root / "areas" / "Jardin").mkdir()
    check("aucun projet en cours, area connue : passe", gate("Jardin/01-Semis")[0] == 0)
    note("Travail", "01-Profil", "running", 10)
    note("Voyage", "01-Nord", "running", 60, "waiting_for: agence — billets\nwaiting_since: 2026-01-01\n")
    note("Logis", "02-Été", "brainstorming", 500)
    note("Logis", "03-Toit", "organizing", 550)
    note("Tennis", "01-Bilan", "closing", 700)
    note("Tennis", "02-Vieux", "monitoring", 5)
    note("Tennis", "03-Arrêté", "cancelled", 1)
    note("Jardin", "02-Mort", "cancelled", 1)
    before = state()

    check("autre area, même avec des projets prioritaires ailleurs : passe", gate("Jardin/01-Semis")[0] == 0)
    code, out = gate("Travail/09-Nouveau")
    check("area au plafond : bloqué, le projet qui bloque est nommé", code == 2 and out.startswith("BLOQUÉ") and "Projet qui bloque : Travail/01-Profil" in out)
    check("tous les projets en cours, une fois chacun, et leur compte", all(out.count(f"· {p} ·") == 1 for p in ["Voyage/01-Nord", "Logis/02-Été", "Logis/03-Toit", "Tennis/01-Bilan", "Travail/01-Profil"]) and "Projets en cours : 5" in out)
    check("ni monitoring ni cancelled dans la liste", "Vieux" not in out and "Arrêté" not in out)
    check("l'attente d'un tiers est dite", "attend agence — billets" in out)
    code, out = gate("Logis/02-Été")
    check("en collecte, area au plafond : bloqué, sans se lister lui-même", code == 2 and "· Logis/02-Été ·" not in out and "Projets en cours : 4" in out)
    check("cancelled dans une area au plafond : bloqué", gate("Tennis/03-Arrêté")[0] == 2)
    check("cancelled dans une area libre : passe", gate("Jardin/02-Mort")[0] == 0)
    check("déjà actif : passe", gate("Voyage/01-Nord")[0] == 0)
    check("monitoring : passe (maintenance)", gate("Tennis/02-Vieux")[0] == 0)
    check("nom approché (casse, accent, sans numéro, sans area)", "Logis/02-Été" in gate("logis/ete")[1] and "Voyage/01-Nord" in gate("nord")[1])
    check("appel vide : refusé sans passer", gate("")[0] == 1 and gate()[0] == 1)
    check("projet sans fiche et sans area : à préciser", gate("Verger")[0] == 1)
    check("gate n'écrit rien", state() == before)

    # Plus de 5 actifs : rappel sans blocage
    for n in range(3):
        note("Atelier", f"0{n + 1}-Banc", "running", 300)
    note("Marché", "01-Menu", "running", 301)
    code, out = gate("Jardin/01-Semis")
    check("plus de 5 actifs sur tout le brain : rappel, pas de blocage", code == 0 and "Rappel" in out and "sans blocage entre areas" in out)

    # Plafond de 2
    (root / "areas" / "Atelier" / "Readme.md").write_text("---\ntype: area\nmax_active_projects: 2\nupdated: 2026-01-01\n---\n# Atelier\n", encoding="utf-8")
    for f in sorted((root / "areas" / "Atelier" / "projects").glob("*.md"))[2:]:
        f.unlink()
    check("plafond de 2 atteint : bloqué", gate("Atelier/09-Autre")[0] == 2)
    f = root / "areas" / "Atelier" / "projects" / "02-Banc.md"
    note("Atelier", "02-Banc", "monitoring", 300)
    check("plafond de 2, un seul actif : passe", gate("Atelier/09-Autre")[0] == 0)
    note("Atelier", "02-Banc", "running", 300)

    # Noms approximatifs
    note("Travail Lean", "01-Atelier", "monitoring", 800)
    check("area écrite autrement (espace, tiret) : un actif n'est pas bloqué par lui-même", gate("tra-vail/Profil")[0] == 0)
    code, out = gate("Travail/Prof")
    check("nom tronqué : le nom proche est cité", code == 2 and "Nom proche : Travail/01-Profil (running)" in out)
    code, out = gate("Inconnue/01-Nord")
    check("area inconnue : à préciser, nom proche cité", code == 1 and "Nom proche : Voyage/01-Nord" in out)
    check("nom sans rapport : aucun nom proche", "Nom proche" not in gate("Jardin/09-Verger")[1])
    note("Logis", "01-Profil", "monitoring", 900)
    code, out = gate("Profil")
    check("même nom dans deux areas : à préciser", code == 1 and "Travail/01-Profil" in out and "Logis/01-Profil" in out)

    # Sorties proposées
    out = gate("Travail/09-Nouveau")[1]
    check("sans fiche : trois sorties, dont l'idée", all(s in out for s in ("1. Reprendre et finir Travail/01-Profil", "2. Noter Travail/09-Nouveau en idée", "3. Annuler Travail/01-Profil")))
    check("déjà en collecte : la sortie 2 sort la fiche du cycle", "2. Sortir Logis/02-Été du cycle" in gate("Logis/02-Été")[1])
    check("déjà annulé : la sortie 2 le laisse annulé", "2. Laisser Tennis/03-Arrêté annulé" in gate("Tennis/03-Arrêté")[1])

    # Annulation essayée avant d'écrire
    before = state()
    code, out = gate("Travail/09-Nouveau", "--cancel", "Travail/01-Profil")
    check("annuler l'actif de l'area, à blanc : passe", code == 0 and "prend sa place dans Travail" in out)
    code, out = gate("Travail/09-Nouveau", "--cancel", "Voyage/01-Nord")
    check("annuler un projet d'une autre area : refusé, sans effet", code == 2 and "n'est pas un projet actif de Travail" in out)
    check("l'essai n'écrit rien", state() == before)
    note("Travail", "02-Second", "running", 20)
    code, out = gate("Travail/09-Nouveau", "--cancel", "Travail/01-Profil")
    check("encore un actif au plafond après l'annulation : l'essai le dit", code == 2 and "Ne rien annuler" in out)

    # Phases mal écrites
    note("Travail", "02-Second", "cancelled", 20)
    note("Travail", "02-Faute", "runing", 5)
    code, out = gate("Travail/09-Nouveau")
    check("phase mal écrite : le projet compte et se voit", code == 2 and "· Travail/02-Faute · phase inconnue (`runing`)" in out)
    check("projet demandé à la phase mal écrite : à préciser", gate("Travail/02-Faute")[0] == 1)

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "_memory_engine" / "bin").mkdir(parents=True)
    shutil.copy(SCRIPT, root / "_memory_engine" / "bin")

    def write(path, text):
        f = root / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")

    def project(area, name, phase, weight, extra="", session="https://claude.ai/code/session_x"):
        write(f"areas/{area}/projects/{name}.md", f"---\ntype: project\nphase: {phase}\nweight: {weight}\nsession: {session}\nupdated: 2026-01-01\n{extra}---\n# {name}\n")

    def readme(area, *rows):
        table = "\n".join(f"| [[{n}]] | {p} | — | 2026-01-01 |" for n, p in rows)
        write(f"areas/{area}/Readme.md", f"---\ntype: area\nupdated: 2026-01-01\n---\n# {area}\n\n**Projets**\n\n| Projet | Phase | Prochaine action | Maj |\n|---|---|---|---|\n{table}\n\n**Next** : rien.\n")

    def run():
        r = subprocess.run([sys.executable, "-B", str(root / "_memory_engine" / "bin" / "sessions.py")], capture_output=True, text=True)
        return r.returncode, r.stdout, (root / "SESSIONS.md").read_text(encoding="utf-8")

    for n in range(1, 6):
        project(f"Area{n}", "01-Projet", "running", n, session="https://claude.ai/code/project/chan_x" if n == 1 else "https://claude.ai/code/session_x")
        readme(f"Area{n}", ("01-Projet", "running"))
    project("MyMemoryEngine", "01-Seul", "running", 9, "autonomous: true\n")
    readme("MyMemoryEngine", ("01-Seul", "running"))
    write("areas/Area1/docs/Lecture.md", "---\ntype: activity\nupdated: 2026-01-01\n---\n# Lecture\n\n## Prochaine action\nLire le chapitre 2.\n")
    code, out, page = run()
    check("5 projets, 1 autonome, 1 activité : aucun signal", code == 0 and "Alerte" not in out)
    check("l'activité est affichée avec sa prochaine action", "## Activités au long cours" in page and "Lire le chapitre 2." in page)
    check("le projet autonome est marqué", "running (autonome)" in page)
    check("le lien dit s'il mène au fil ou au projet Claude", "[projet Claude](https://claude.ai/code/project/chan_x)" in page and "[fil](https://claude.ai/code/session_x)" in page)

    project("Area6", "01-Projet", "closing", 6)
    code, out, _ = run()
    check("sixième projet : alerte sans blocage", code == 0 and "6 projets actifs" in out)
    check("closing : signalé", "closing à finir : Area6/01-Projet" in out)
    check("projet ouvert absent du Readme (vide ou manquant) : signalé seulement s'il y a un Readme", "Area6/01-Projet (closing) manque" not in out)
    readme("Area6", ("01-Projet", "running"), ("02-Parti", "brainstorming"))
    project("Area6", "03-Oublié", "brainstorming", 7)
    out = run()[1]
    check("tableau du Readme : phase fausse, fiche absente, projet oublié", all(x in out for x in ("Readme dit `running`, la fiche `closing`", "Area6/02-Parti est dans le Readme, sans fiche", "Area6/03-Oublié (brainstorming) manque")))

    project("Area6", "01-Projet", "running", 6, "autonomous: true\n")
    code, out, _ = run()
    check("autonome hors de MyMemoryEngine, et deux autonomes : refusé", code == 1 and "projet autonome hors de MyMemoryEngine" in out and "2 projets autonomes actifs" in out)
    write("areas/Area1/docs/Lecture.md", "---\ntype: activity\nphase: running\nupdated: 2026-01-01\n---\n# Lecture\n")
    check("activité avec une phase : refusée", "une activité n'a ni `phase` ni `weight`" in run()[1])

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "_memory_engine" / "bin").mkdir(parents=True)
    shutil.copy(SCRIPT, root / "_memory_engine" / "bin")
    area = root / "areas" / "Potager"
    (area / "projects").mkdir(parents=True)
    WHY, BAR = "« Manger ce que je plante » (dit le 2026-01-02)", "« Une récolte par semaine en été » (dit le 2026-01-02)"
    RULE = "- **Planter utile** : « Je ne plante que ce que je mange » (dit le 2026-01-02) ; écart : planter pour planter."
    DONE, NEXT = "**Déjà fait** : « Un premier carré de tomates en 2025 » (dit le 2026-01-02)", "**Idées** (difficulté)\n\n| Idée | Difficulté |\n|---|---|\n| Un composteur | Faible |"
    FULL = (f"### Principes\n{RULE}", f"**Raison d'être** : {WHY}", f"**Standard à tenir** : {BAR}", DONE, NEXT)

    def ready(*lines, main=""):
        (root / "MAIN.md").write_text(main, encoding="utf-8")
        (area / "Readme.md").write_text("---\ntype: area\n---\n# Potager\n\n" + "\n\n".join(lines) + "\n", encoding="utf-8")
        before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
        r = subprocess.run([sys.executable, "-B", str(root / "_memory_engine" / "bin" / "sessions.py"), "gate", "potager/"], capture_output=True, text=True)
        check("  (rien écrit)", before == {p: p.read_bytes() for p in root.rglob("*") if p.is_file()})
        return r.returncode, r.stdout

    code, out = ready("**Raison d'être** :", "**Situation** : contenu importé.")
    check("raison d'être vide : à préciser, pas de page, une seule question", code == 2 and out.startswith("À PRÉCISER") and "Pas de page" in out and out.count("Question à poser") == 1 and out.count("?") == 1)
    code, out = ready("**Raison d'être** : à préciser (question posée le 2026-01-03 : « je ne sais pas encore »)")
    check("question déjà posée : pas reposée", code == 2 and "déjà posée le 2026-01-03" in out and "Question à poser" not in out)
    code, out = ready("**Raison d'être** : manger ce qu'on plante.", f"**Standard à tenir** : {BAR}")
    check("raison sans les mots datés de l'utilisateur : pas prête", code == 2 and "sans les mots datés" in out)
    check("« je ne sais pas encore » n'est pas une raison", ready("**Raison d'être** : « Je ne sais pas encore » (dit le 2026-01-02)", f"**Standard à tenir** : {BAR}")[0] == 2)
    check("raison écrite : on demande si elle suffit", out.count("Question à poser") == 1 and "Est-ce suffisant" in out)
    OK = "**Raison d'être** : manger ce qu'on plante. (jugé suffisant le 2026-01-05)"
    code, out = ready(OK)
    check("raison écrite et jugée suffisante : prête, le reste à affiner, sans question", code == 0 and out.startswith("PRÊTE") and out.count("À affiner, sans bloquer") == 4 and "?" not in out)
    check("« à préciser » jugé suffisant n'est pas une raison", ready("**Raison d'être** : à préciser (jugé suffisant le 2026-01-05)")[0] == 2)
    check("accord sans texte, ou à une date fausse : pas prête", ready("**Raison d'être** : (jugé suffisant le 2026-01-05)")[0] == 2 and ready("**Raison d'être** : manger. (jugé suffisant le 2026-13-45)")[0] == 2)
    code, out = ready(f"**Raison d'être** : {WHY}", DONE)
    check("standard manquant : prête quand même, signalé sans question", code == 0 and "À affiner, sans bloquer : Standard à tenir" in out and "?" not in out)
    for words in ("Oui", "ok, c'est bien ça", "Oui, je valide"):
        check(f"« {words} » seul, sans phrase écrite, n'est pas une raison", ready(f"### Principes\n{RULE}", f"**Raison d'être** : « {words} » (dit le 2026-01-02)", *FULL[2:])[0] == 2)
    check("« Oui, » suivi d'une vraie raison compte", ready(f"### Principes\n{RULE}", "**Raison d'être** : « Oui, manger mes légumes » (dit le 2026-01-02)", *FULL[2:])[0] == 0)
    code, out = ready(*FULL[1:])
    check("sans principes : prête, un seul point à affiner", code == 0 and out.count("À affiner") == 1 and "Principes (à préciser)" in out and "?" not in out)
    code, out = ready("### Principes\n- **Planter utile** : écart : planter pour planter.", *FULL[1:])
    check("principes rédigés sans les mots de l'utilisateur : prête, signalé", code == 0 and "écrits, aucun avec les mots datés" in out)
    check("principes : la ligne « aucun pour l'instant » n'en est pas un", "Principes (à préciser)" in ready("### Principes\n%% « Exemple » (dit le 2026-01-02) %%\n- *(aucun pour l'instant)*", *FULL[1:])[1])
    code, out = ready("### Principes\n- à préciser (question posée le 2026-01-04 : « je ne sais pas encore »)", *FULL[1:])
    check("principes demandés sans réponse : prête, aucune question", code == 0 and "Question" not in out)
    code, out = ready(*FULL[:4], "**Idées** (difficulté)\n\n| Idée | Difficulté |\n|---|---|\n| — | — |")
    check("aucune idée pour la suite : prête, un seul point à affiner", code == 0 and out.count("À affiner") == 1 and "Idées" in out)
    check("idée en puce sous un titre : comptée", ready(*FULL[:4], "### Idées\n- **Un composteur** (faible)")[0] == 0)
    code, out = ready(*FULL[:3], NEXT)
    check("rien de déjà fait : prête, un seul point à affiner", code == 0 and out.count("À affiner") == 1 and "Déjà fait" in out)
    (area / "projects" / "00-Essai.md").write_text("---\ntype: project\nphase: cancelled\nupdated: 2026-01-09\n---\n# 00-Essai\n\n## Journal\n- 2026-01-05 — Début.\n- 2026-01-09 — Arrêt.\n", encoding="utf-8")
    code, out = ready(*FULL[:3], NEXT)
    check("projet clos : la suite des projets faits est calculée depuis les fiches", code == 0 and "- 2026-01-05 → 2026-01-09 · 00-Essai · arrêté" in out)
    (area / "projects" / "00-Essai.md").unlink()
    ready("**Raison d'être** : manger ce qu'on plante.")
    r = subprocess.run([sys.executable, "-B", str(root / "_memory_engine" / "bin" / "sessions.py"), "areas"], capture_output=True, text=True)
    check("areas : liste l'état et les manques, sans question", r.returncode == 0 and "À préciser : 1\n- Potager : raison d'être écrite, à juger suffisante" in r.stdout and "?" not in r.stdout)
    code, out = ready(*FULL)
    check("tout est écrit : prête, aucune question", code == 0 and out.startswith("PRÊTE") and "?" not in out)
    check("champs en titres : prête aussi", ready(f"### Principes\n{RULE}", f"### Raison d'être\n{WHY}", f"### Standard à tenir\n{BAR}", f"### Déjà fait\n{DONE.split(' : ', 1)[1]}", NEXT)[0] == 0)
    asleep = "**Areas en sommeil** : [Potager](areas/Potager/Readme.md)\n"
    code, out = ready(*FULL, main=asleep)
    check("en sommeil dans MAIN.md : en veille, sans question", code == 2 and out.startswith("EN VEILLE") and "Question" not in out)
    check("en sommeil et jamais préparée : à préciser, pas en veille", ready("**Raison d'être** : à préciser.", main=asleep)[1].startswith("À PRÉCISER"))
    (area / "projects" / "01-Semis.md").write_text("---\ntype: project\nphase: running\nweight: 1\n---\n# 01-Semis\n", encoding="utf-8")
    check("prête avec un projet en cours : active", ready(*FULL, main=asleep)[1].startswith("ACTIVE"))
    check("un projet en cours ne rend pas prête une area sans raison", ready("**Raison d'être** : à préciser.")[0] == 2)
    r = subprocess.run([sys.executable, "-B", str(root / "_memory_engine" / "bin" / "sessions.py"), "gate", "Verger/"], capture_output=True, text=True)
    check("area sans Readme : idée", r.returncode == 2 and r.stdout.startswith("IDÉE"))

print("Tout passe" if not failed else f"{failed} contrôle(s) en échec")
sys.exit(1 if failed else 0)
