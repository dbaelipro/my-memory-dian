#!/usr/bin/env python3
"""Régénère SESSIONS.md (racine) et vérifie la mémoire.

Usage, depuis n'importe où :  python3 _memory_engine/bin/sessions.py

- SESSIONS.md : tableau principal des projets actifs (organizing, running, closing), triés par `weight` (0 = le plus important,
  jusqu'à 1000), avec leur phase, leur état (première ligne de la section « État » de la fiche) et le lien de leur session Claude ;
  puis, dans « En brainstorming », les projets en brainstorming, sans état ;
  puis, dans « En maintenance », les projets en monitoring qui ont un lien de session ;
  puis, dans « Home des areas », le lien `home` (projet Claude) du Readme de chaque area qui en a un.
  Le fichier n'est réécrit (et `updated` changé) que si son contenu change.
- Vérifications (code retour 1 si l'une échoue) :
  - aucune ligne de tableau ne contient un lien à alias `[[chemin|texte]]`
    (la barre verticale coupe la colonne) ;
  - un seul projet actif (organizing, running, closing) par area, sauf plafond déclaré par
    `max_active_projects: N` dans le frontmatter du Readme de l'area ;
  - chaque projet listé a un lien `session` et un `weight` entier de 0 à 1000 ;
  - chaque agent de `_memory_engine/agents/` est déployé à l'identique dans `.claude/agents/` ;
  - `waiting_for` (qui, quoi) exige `waiting_since` ; SESSIONS.md l'affiche dans la colonne « En attente » ;
  - chaque skill porte sa propre version (ligne « Version du skill ») et elle est celle que Conventions.md attend (« Versions des skills ») ;
  - le `type` du frontmatter est de la liste TYPES et la `phase` d'une fiche de la liste PHASES ;
  - alerte, sans bloquer : un nom de projet qui n'est pas de la forme `NN-MotsAccolés`.
- Alerte, sans bloquer : plus de MAX_ACTIVE_ALERT projets actifs sur tout le brain.
Le dossier `sources/linkedin/` n'est jamais lu.
"""
import re
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
SESSIONS = ROOT / "SESSIONS.md"
LISTED = ["brainstorming", "organizing", "running", "closing"]
MAINTENANCE = "monitoring"
ACTIVE = {"organizing", "running", "closing"}
MAX_ACTIVE_ALERT = 5
PHASES = {"brainstorming", "organizing", "running", "closing", "monitoring", "cancelled"}
TYPES = {"area", "project", "doc", "standard", "source", "linkedin-post", "linkedin-registry", "system", "root"}
PROJECT_NAME = re.compile(r"^\d{2}-[A-Za-zÀ-ÿ0-9\-]+$")
NO_WEIGHT = 10_000
PIPED_LINK = re.compile(r"\[\[[^\]\n]*(?<!\\)\|[^\]\n]*\]\]")


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    pairs = re.findall(r"^(\w+):[ \t]*(.*)$", m.group(1), re.M) if m else []
    return {k: v.strip().strip("\"'") for k, v in pairs}


def cell(text):
    """Texte sûr pour une cellule : pas de lien wiki, pas de barre verticale nue."""
    text = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", text)
    return text.replace("\\|", "|").replace("|", "\\|").strip() or "—"


def link(label, path):
    return f"[{label}]({quote(path.relative_to(ROOT).as_posix())})"


def open_projects(phases=LISTED):
    """Projets des phases données, par area : (area, fiche, frontmatter)."""
    out = []
    for area in sorted((ROOT / "areas").iterdir(), key=lambda p: p.name.lower()):
        if not (area / "projects").is_dir():
            continue
        for f in sorted(area.glob("projects/*.md"), key=lambda p: p.name.lower()):
            meta = frontmatter(f.read_text(encoding="utf-8"))
            if meta.get("phase") in phases:
                out.append((area.name, f, meta))
    out.sort(key=lambda p: (weight(p[2]), p[0].lower(), p[1].name.lower()))
    return out


def weight(meta):
    """`weight` du projet (0 = le plus important) ; absent ou invalide : en fin de liste."""
    value = meta.get("weight", "")
    return int(value) if value.isdigit() and int(value) <= 1000 else NO_WEIGHT


def max_active(area):
    """Plafond de projets actifs de l'area : `max_active_projects` de son Readme, 1 par défaut."""
    readme = ROOT / "areas" / area / "Readme.md"
    value = frontmatter(readme.read_text(encoding="utf-8")).get("max_active_projects", "1") if readme.is_file() else "1"
    return int(value) if value.isdigit() and int(value) > 0 else 1


def has_session(meta):
    return meta.get("session", "").startswith("https://")


def homes():
    """Home des areas (leur projet Claude) : (area, Readme, lien), d'après le champ `home` du Readme."""
    out = []
    for readme in sorted((ROOT / "areas").glob("*/Readme.md"), key=lambda p: p.parent.name.lower()):
        url = frontmatter(readme.read_text(encoding="utf-8")).get("home", "")
        if url.startswith("https://"):
            out.append((readme.parent.name, readme, url))
    return out


def state_of(f, limit=140):
    """Première ligne de la section « État » de la fiche, raccourcie ; « — » si elle manque."""
    m = re.search(r"(?ms)^## État\s*\n(.*?)(?=^## |\Z)", f.read_text(encoding="utf-8"))
    line = next((l.strip() for l in m.group(1).splitlines() if l.strip()), "") if m else ""
    line = re.sub(r"\s+", " ", line)
    return cell(line if len(line) <= limit else line[:limit].rsplit(" ", 1)[0] + "…")


def render(maj, projects, maintained):
    active = [p for p in projects if p[2]["phase"] != "brainstorming"]
    brainstorming = [p for p in projects if p[2]["phase"] == "brainstorming"]

    def row(area, f, meta, with_state):
        session = f"[rouvrir]({meta['session']})" if has_session(meta) else "—"
        waiting = f"{cell(meta['waiting_for'])} (depuis {meta.get('waiting_since', '?')})" if meta.get("waiting_for") else "—"
        state = f" {state_of(f)} |" if with_state else ""
        return (f"| {meta.get('weight') or '—'} | {area} | {link(cell(f.stem), f)} | {meta['phase']} |{state} {waiting} | "
                f"{session} | {meta.get('updated', '—')} |")

    table = ["| Poids | Area | Projet | Phase | État | En attente | Session Claude | Maj |", "|---|---|---|---|---|---|---|---|"]
    table += [row(*p, True) for p in active]
    if not active:
        table.append("| — | — | Aucun projet en cours | — | — | — | — | — |")
    if brainstorming:
        table += ["", "## En brainstorming", "", "| Poids | Area | Projet | Phase | En attente | Session Claude | Maj |", "|---|---|---|---|---|---|---|"]
        table += [row(*p, False) for p in brainstorming]
    if maintained:
        table += ["", "## En maintenance", "", "| Area | Projet | Session Claude | Maj |", "|---|---|---|---|"]
        for area, f, meta in maintained:
            table.append(f"| {area} | {link(cell(f.stem), f)} | [rouvrir]({meta['session']}) | {meta.get('updated', '—')} |")
    home_rows = homes()
    if home_rows:
        table += ["", "## Home des areas", "", "| Area | Projet Claude |", "|---|---|"]
        for area, readme, url in home_rows:
            table.append(f"| {link(area, readme)} | [rouvrir]({url}) |")
    return "\n".join([
        "---", "type: root", f"updated: {maj}", "---", "# Sessions", "",
        "<!-- Généré par _memory_engine/bin/sessions.py (ouverture, grande étape, fermeture) : "
        "ne pas modifier à la main. Tableau principal : projets actifs triés par poids (0 = le plus important), avec phase, état et lien de session Claude ; "
        "les projets en brainstorming dans un tableau en dessous ; "
        "les projets en maintenance à part. -->",
        "", *table, ""])


def check(projects):
    problems = []
    per_area = {}
    for area, f, meta in projects:
        if meta["phase"] not in PHASES:
            problems.append(f"{f.relative_to(ROOT)} : phase `{meta['phase']}` inconnue")
        if meta.get("waiting_for") and not meta.get("waiting_since"):
            problems.append(f"{f.relative_to(ROOT)} : `waiting_for` sans `waiting_since` (AAAA-MM-JJ)")
        if meta["phase"] in ACTIVE:
            per_area.setdefault(area, []).append(f.stem)
        if not has_session(meta):
            problems.append(f"{f.relative_to(ROOT)} : projet {meta['phase']} sans lien `session`")
        if weight(meta) == NO_WEIGHT:
            problems.append(f"{f.relative_to(ROOT)} : `weight` absent ou invalide (entier de 0 à 1000, 0 = le plus important)")
    for area, names in per_area.items():
        limit = max_active(area)
        if len(names) > limit:
            problems.append(f"areas/{area} : {len(names)} projets actifs ({', '.join(names)}) ; "
                            f"{'un seul attendu' if limit == 1 else f'{limit} au plus'}")
    conv = (ROOT / "_memory_engine" / "Conventions.md").read_text(encoding="utf-8")
    expected = dict(re.findall(r"(?m)^- `([a-z-]+)` : ([0-9]+(?:\.[0-9]+)*)\s*$", conv))
    for sk in sorted((ROOT / "_memory_engine" / "skills").glob("*/SKILL.md")):
        name = sk.parent.name
        m = re.search(r"Version du skill : ([0-9]+(?:\.[0-9]+)*)", sk.read_text(encoding="utf-8"))
        want = expected.get(name)
        if not m or want is None or m.group(1) != want:
            problems.append(f"{sk.relative_to(ROOT)} : version du skill {m.group(1) if m else 'absente'}, Conventions attend {want or 'rien (ajouter le skill à « Versions des skills »)'}")
    for src in sorted((ROOT / "_memory_engine" / "agents").glob("*.md")):
        dst = ROOT / ".claude" / "agents" / src.name
        if not dst.is_file() or dst.read_text(encoding="utf-8") != src.read_text(encoding="utf-8"):
            problems.append(f"{dst.relative_to(ROOT)} : agent non déployé, copier {src.relative_to(ROOT)}")
    files = [ROOT / "README.md", ROOT / "MAIN.md", SESSIONS, *(ROOT / "_memory_engine").rglob("*.md")]
    for pattern in ("*/Readme.md", "*/projects/*.md"):
        files += (ROOT / "areas").glob(pattern)
    docs = [f for area in (ROOT / "areas").iterdir() for f in area.rglob("*.md")]
    for f in {*files, *docs}:
        if not f.is_file():
            continue
        kind = frontmatter(f.read_text(encoding="utf-8")).get("type")
        if kind and kind not in TYPES:
            problems.append(f"{f.relative_to(ROOT)} : type `{kind}` inconnu (types : {', '.join(sorted(TYPES))})")
        meta = frontmatter(f.read_text(encoding="utf-8"))
        if meta.get("status") and meta["status"] not in ("verified-by-human", "inferred", "unverified", "draft"):
            problems.append(f"{f.relative_to(ROOT)} : `status` `{meta['status']}` inconnu (verified-by-human, inferred, unverified, draft)")
        for key in ("valid_to", "verified"):
            if meta.get(key) and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(meta[key])):
                problems.append(f"{f.relative_to(ROOT)} : `{key}` doit être une date AAAA-MM-JJ")
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("|") and PIPED_LINK.search(line):
                problems.append(f"{f.relative_to(ROOT)}:{n} : lien à alias dans une ligne de tableau "
                                "(mettre un lien Markdown standard)")
    return problems


def main():
    today = datetime.now(ZoneInfo("Europe/Paris")).date().isoformat()
    projects = open_projects()
    maintained = [p for p in open_projects([MAINTENANCE]) if has_session(p[2])]
    old = SESSIONS.read_text(encoding="utf-8") if SESSIONS.exists() else ""
    old_maj = frontmatter(old).get("updated", today)
    if render(old_maj, projects, maintained) == old:
        print("SESSIONS.md : inchangé")
    else:
        SESSIONS.write_text(render(today, projects, maintained), encoding="utf-8")
        print("SESSIONS.md : mis à jour")
    active = [f"{d}/{f.stem}" for d, f, meta in projects if meta["phase"] in ACTIVE]
    if len(active) > MAX_ACTIVE_ALERT:
        print(f"Alerte : {len(active)} projets actifs sur tout le brain (plus de {MAX_ACTIVE_ALERT}) : {', '.join(active)}")
    for area, f, meta in open_projects(PHASES):
        if not PROJECT_NAME.match(f.stem):
            print(f"Alerte : nom de projet hors forme NN-MotsAccolés : {area}/{f.stem}")
    problems = check(projects)
    if problems:
        print("À corriger avant le commit :")
        print("\n".join(f"- {p}" for p in problems))
        return 1
    print("Vérifications : projets actifs sous le plafond de chaque area, sessions et poids renseignés, tableaux corrects")
    return 0


if __name__ == "__main__":
    sys.exit(main())
