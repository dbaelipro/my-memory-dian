#!/usr/bin/env python3
"""Construit la page d'une area à partir de ses données (JSON écrit par Claude d'après les notes).
Usage : python3 construire.py donnees.json sortie.html
        python3 construire.py --compter <Area>     (recompte des sources, sans rien écrire)
        python3 construire.py --compter            (total de toutes les areas)
        python3 construire.py --revu <Area>.json   (note la page relue sans changement : elle ne sera plus listée)
        python3 construire.py --a-revoir areas     (areas dont les notes ont changé depuis leur page, sans rien écrire)
Données et page vivent dans leur area : areas/<Area>/docs/artefact-area/<Area>.json et .html.
Trois garde-fous, calculés ici et jamais saisis à la main :
1. `sessions.py gate "<Area>/"` : si l'area n'est pas prête, aucune page n'est écrite (code 2).
2. Le compte des sources gardées et de celles qui sont reprises, dans l'area et ailleurs,
   et parmi elles celles qui servent dans une note de travail ou une fiche (hors inventaires).
3. Une page ne s'écrit que dans le dossier de son area : ailleurs, rien n'est écrit (code 2)."""
import functools, json, pathlib, re, subprocess, sys

ICI = pathlib.Path(__file__).resolve().parent
RACINE = ICI.parents[1]                      # _memory_engine/artefact-area -> racine du dépôt
HORS = ("/docs/resources/", "/archives/", "/artefact-area/")
CHEZ_ELLE = "docs/artefact-area"             # dans areas/<Area>/ : données et page de l'area, nulle part ailleurs
INVENTAIRE = 5                               # une note qui nomme au moins 5 sources est un inventaire

def _cles(f):
    tete = f.read_text(errors="ignore")[:1500]
    cles = [f.stem] + re.findall(r'^(?:url|id|title):\s*"?([^"\n]+?)"?\s*$', tete, re.M)
    return [c.strip() for c in cles if len(c.strip()) > 12]

@functools.lru_cache(maxsize=1)
def _citations():
    """Lu une seule fois par lancement : toutes les sources, les notes qui les nomment, et combien chacune en nomme."""
    notes = [(p, p.read_text(errors="ignore")) for p in RACINE.glob("areas/**/*.md")
             if not any(h in p.as_posix() for h in HORS)]
    toutes = [f for f in RACINE.glob("areas/*/docs/resources/**/*") if f.is_file()]
    cite = {f: {p for p, t in notes if any(c in t for c in _cles(f))} for f in toutes}
    poids = {}
    for f, ps in cite.items():
        for p in ps: poids[p] = poids.get(p, 0) + 1
    return toutes, cite, poids

def compter_sources(area):
    """Rangées = fichiers de docs/resources/ de l'area. Reprise = nom de fichier, titre, url ou id (plus de 12 caractères)
    présent dans une autre note du dépôt, hors dossiers de sources, archives et essais.
    Servie = reprise dans au moins une note de travail ou fiche de projet : ni un Readme d'area,
    ni un inventaire (un inventaire
    est une note qui nomme au moins INVENTAIRE sources du dépôt : catalogue, correspondance, liste)."""
    toutes, cite, poids = _citations()
    dossier = RACINE / "areas" / area / "docs" / "resources"
    fichiers = sorted(f for f in toutes if dossier in f.parents)
    dedans = ailleurs = reprises = servies = 0
    for f in fichiers:
        ou = {("in" if f"/areas/{area}/" in p.as_posix() else "out") for p in cite[f]}
        dedans += "in" in ou
        ailleurs += "out" in ou
        reprises += bool(ou)
        servies += any(poids[p] < INVENTAIRE and p.name != "Readme.md" for p in cite[f])
    return len(fichiers), dedans, ailleurs, reprises, servies

def _git(*args):
    return subprocess.run(["git", "-c", "core.quotepath=false", *args], capture_output=True, text=True, cwd=RACINE, check=True).stdout.strip()

def a_revoir(dossier):
    """Compare chaque <Area>.json du dossier aux notes de son area : ce qui a été enregistré après lui.
    Les sources gardées (docs/resources/), les archives et les données des pages ne comptent pas."""
    if _git("rev-parse", "--is-shallow-repository") == "true":
        print("Historique incomplet : lance `git fetch --unshallow`, puis recommence."); sys.exit(2)
    d = pathlib.Path(dossier).resolve()
    pages = sorted(d.glob("*.json")) or sorted(d.glob(f"*/{CHEZ_ELLE}/*.json"))
    if not pages:
        print(f"Aucune donnée de page dans {dossier}."); sys.exit(2)
    a_jour = []
    for p in pages:
        area = json.loads(p.read_text())["area"]
        ref = _git("log", "-1", "--format=%h", "--", str(p))
        if not ref:
            print(f"- {area} : données jamais enregistrées, à relire en entier."); continue
        zone = [f"areas/{area}"] + [f":(exclude,glob)areas/{area}/**{h}**" for h in HORS]
        fichiers = _git("diff", "--name-only", ref, "HEAD", "--", *zone).splitlines()
        ecart = comptes_perimes(p, area)
        if ecart: print(f"- {area} : {ecart}.")
        if not fichiers:
            if not ecart: a_jour.append(area)
            continue
        noms = ", ".join(f.removeprefix(f"areas/{area}/") for f in fichiers[:6]) + (f" et {len(fichiers) - 6} autres" if len(fichiers) > 6 else "")
        print(f"- {area} : {len(fichiers)} note(s) changée(s) depuis le {_git('log', '-1', '--format=%cs', ref)} : {noms}\n"
              f"  git diff {ref} HEAD -- areas/{area}")
    print("Sans changement : " + (", ".join(a_jour) or "aucune") + ".")

def comptes_perimes(p, area):
    """Les sources comptées sur la page construite ne sont plus celles des notes (une autre area peut en être la cause)."""
    page = p.with_suffix(".html")
    if not page.exists(): return ""
    t = page.read_text()
    sur_page = tuple(int(m.group(1)) if (m := re.search(rf'"{c}": (\d+)', t)) else 0 for c in ("rangees", "citees", "ailleurs", "reprises", "servies"))
    reel = compter_sources(area)
    return "" if sur_page == reel else f"sources {sur_page} sur la page, {reel} dans les notes (gardées, ici, ailleurs, en tout, servies)"

def noter_revu(fichier):
    p = pathlib.Path(fichier); t = p.read_text(); marque = _git("rev-parse", "--short", "HEAD")
    if '"revu":' in t: t = re.sub(r'"revu": "[^"]*"', f'"revu": "{marque}"', t, count=1)
    else: t = t.replace("{", '{\n  "revu": "' + marque + '",', 1)
    json.loads(t); p.write_text(t)
    print(f"{p.stem} : page relue face aux notes de {marque}. Enregistre ce fichier.")

def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--revu":
        return noter_revu(sys.argv[2])
    if sys.argv[1:] == ["--compter"]:
        c = [compter_sources(a.name) for a in sorted((RACINE / "areas").iterdir()) if a.is_dir()]
        n, dedans, ailleurs, reprises, servies = map(sum, zip(*c))
        print(f"Toutes les areas : {n} gardées, {reprises} reprises en tout, dont {servies} qui servent hors inventaire.")
        return
    if len(sys.argv) == 3 and sys.argv[1] == "--a-revoir":
        return a_revoir(sys.argv[2])
    if len(sys.argv) == 3 and sys.argv[1] == "--compter":          # recompte seul, sans écrire de page
        n, dedans, ailleurs, reprises, servies = compter_sources(sys.argv[2])
        print(f"{sys.argv[2]} : {n} gardées, {dedans} reprises dans l'area, {ailleurs} dans une autre area, "
              f"{reprises} reprises en tout, dont {servies} qui servent hors inventaire.")
        return
    d = json.loads(pathlib.Path(sys.argv[1]).read_text())
    g = subprocess.run([sys.executable, str(RACINE / "_memory_engine/bin/sessions.py"), "gate", d["area"] + "/"],
                       capture_output=True, text=True, cwd=RACINE)
    if g.returncode != 0:
        print(g.stdout.strip()); print("Aucune page écrite : l'area n'est pas prête."); sys.exit(2)
    chez = (RACINE / "areas" / d["area"] / CHEZ_ELLE).resolve()
    for f in sys.argv[1:3]:
        if pathlib.Path(f).resolve().parent != chez:
            print(f"Aucune page écrite : données et page de {d['area']} vivent dans areas/{d['area']}/{CHEZ_ELLE}/, pas dans {pathlib.Path(f).parent}.")
            sys.exit(2)
    n, dedans, ailleurs, reprises, servies = compter_sources(d["area"])
    d["sources"].update(rangees=n, citees=dedans, ailleurs=ailleurs, reprises=reprises, servies=servies)
    h = (ICI / "modele.html").read_text().replace("/*DATA*/null", json.dumps(d, ensure_ascii=False)).replace("__TITRE__", d["area"])
    pathlib.Path(sys.argv[2]).write_text(h)
    print(f"{d['area']} : {n} sources gardées, {dedans} reprises dans l'area, {ailleurs} reprises ailleurs, {reprises} reprises en tout, dont {servies} qui servent hors inventaire.")

if __name__ == "__main__":
    main()
