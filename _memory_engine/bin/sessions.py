#!/usr/bin/env python3
"""Régénère SESSIONS.md (racine) et vérifie la mémoire.

Usage, depuis n'importe où :
  python3 _memory_engine/bin/sessions.py                        régénère et vérifie
  python3 _memory_engine/bin/sessions.py gate "<Area>/<Projet>" ce projet peut-il se lancer ? (n'écrit rien ; area obligatoire pour un projet sans fiche)
  python3 _memory_engine/bin/sessions.py gate "<Area>/<Projet>" --cancel "<Area>/<Priorité 1>"  et si l'on annulait celle-ci ? (n'écrit rien)
  python3 _memory_engine/bin/sessions.py gate "<Area>/"         cette area est-elle prête, peut-elle avoir une page ? (n'écrit rien)
  python3 _memory_engine/bin/sessions.py areas                  état de toutes les areas et ce qui manque à celles « à préciser » (n'écrit rien, ne pose aucune question)

- gate : avant toute collecte, dit si le projet peut s'ouvrir. Règle : dans son area, un projet ne s'ouvre pas tant que le plafond de
  projets actifs (`max_active_projects`, 1 par défaut) est atteint, même pour la collecte ; entre areas, aucune contrainte (le
  `weight` ne bloque plus). Sinon, « BLOQUÉ » (code retour 2), les projets en cours et les trois sorties. Un projet déjà actif
  ou en `monitoring` n'est pas bloqué ; une phase mal écrite compte comme un projet actif. Un rappel signale plus de 5 projets
  actifs sur tout le brain, sans bloquer. Sans fiche exacte, « Nom proche » cite celles qui ressemblent. Code retour 1 : à
  préciser (nom porté par plusieurs fiches, area inconnue, phase inconnue, appel incorrect).
- gate "<Area>/" (barre finale, sans projet) : état de l'area d'après son Readme et ses fiches, règle dans `standard-area-launch`. Prête :
  une raison d'être dite par l'utilisateur, ou déjà écrite et jugée suffisante par lui, à une date. Le reste (standard, principes, déjà fait,
  idées) s'affine au fil du temps : signalé, jamais bloquant.
  Code retour 0 : prête ou active, une page est permise ; 2 : idée, à préciser ou en veille, pas de page. Ne bloque aucun projet.
- gate … --cancel : même contrôle en supposant annulé un projet actif de l'area, avant d'écrire quoi que ce soit.

- SESSIONS.md : tableau principal des projets actifs (organizing, running, closing), triés par `weight` (0 = le plus important,
  jusqu'à 1000), avec leur phase, leur état (première ligne de la section « État » de la fiche) et le lien de leur session Claude ;
  un projet mené en autonomie (`autonomous: true` dans sa fiche) y porte la mention « autonome » ;
  puis, dans « Activités au long cours », les notes `type: activity` de `areas/<Area>/docs/` (ni phase, ni poids, ni plafond),
  avec leur prochaine action ;
  puis, dans « En brainstorming », les projets en brainstorming, sans état ;
  puis, dans « En maintenance », les projets en monitoring qui ont un lien de session ;
  puis, dans « Home des areas », le lien `home` (projet Claude) du Readme de chaque area qui en a un.
  Le lien de session dit où il mène : « fil » (la conversation du projet) ou « projet Claude » (toute l'area, fil à retrouver).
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
  - chaque note est lisible en UTF-8 (une note abîmée est signalée, elle n'arrête pas le script), aucun Readme d'area n'est vide ;
  - `updated`, `waiting_since`, `verified` et `valid_to` sont des dates qui existent, et pas dans le futur (sauf `valid_to`) ;
  - le `type` du frontmatter est de la liste TYPES et la `phase` d'une fiche de la liste PHASES ;
  - un projet autonome actif est dans AUTONOMOUS_AREA, et il n'y en a pas plus de MAX_AUTONOMOUS ;
  - une activité (`type: activity`) n'a ni `phase` ni `weight`, et vit dans le `docs/` d'une area.
- Alertes, sans bloquer : plus de MAX_ACTIVE_ALERT projets actifs sur tout le brain (sans les autonomes ni les activités) ; un projet
  en `closing`, à finir ; un nom de projet qui n'est pas de la forme `NN-MotsAccolés` ; un tableau « Projets » de Readme qui ne dit pas
  la même phase que la fiche, cite une fiche absente ou oublie un projet ouvert.
Le dossier `sources/linkedin/` n'est jamais lu.
"""
import re
import subprocess
import sys
import unicodedata
from datetime import date, datetime
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
SESSIONS = ROOT / "SESSIONS.md"
LISTED = ["brainstorming", "organizing", "running", "closing"]
MAINTENANCE = "monitoring"
ACTIVE = {"organizing", "running", "closing"}
MAX_ACTIVE_ALERT = 5
MAX_AUTONOMOUS = 1
AUTONOMOUS_AREA = "MyMemoryEngine"
PHASES = {"brainstorming", "organizing", "running", "closing", "monitoring", "cancelled"}
TYPES = {"area", "project", "activity", "doc", "standard", "source", "linkedin-post", "linkedin-registry", "system", "root"}
CLOSED = {"monitoring", "cancelled"}
USAGE = 'Usage : sessions.py [areas | gate "<Area>/" | gate "<Area>/<Projet>" [--cancel "<Area>/<Projet actif de l area>"]]'
PROJECT_NAME = re.compile(r"^\d{2}-[A-Za-zÀ-ÿ0-9\-]+$")
NO_WEIGHT = 10_000
OWN_WORDS = re.compile(r"«\s*(.+?)\s*»\s*\(dit le (\d{4}-\d{2}-\d{2})\)")
ENOUGH = re.compile(r"\w.*\(jugée? suffisante? le (\d{4}-\d{2}-\d{2})\)")
ASKED = re.compile(r"question posée le (\d{4}-\d{2}-\d{2})")
PIPED_LINK = re.compile(r"\[\[[^\]\n]*(?<!\\)\|[^\]\n]*\]\]")


def read(f):
    """Texte d'une note ; une note abîmée n'arrête rien. Sans aucun accent lisible en UTF-8, elle est lue en Windows-1252 (ancien Latin-1) ;
    sinon, chaque octet illisible devient « \ufffd ». Un fichier inaccessible donne un texte vide."""
    try:
        text = f.read_text(encoding="utf-8-sig", errors="replace")
        if "\ufffd" in text and text.replace("\ufffd", "").isascii():
            text = f.read_text(encoding="cp1252", errors="replace")
        return text
    except OSError:
        return ""


def damaged(f):
    """Vrai si la note n'est pas de l'UTF-8 ou ne peut pas être lue."""
    try:
        f.read_bytes().decode("utf-8")
        return False
    except (OSError, UnicodeDecodeError):
        return True


def today():
    return datetime.now(ZoneInfo("Europe/Paris")).date().isoformat()


def date_problem(value, future=False):
    """Ce qui ne va pas dans une date AAAA-MM-JJ : « impossible », « dans le futur » (sauf `future`), ou rien."""
    try:
        ok = re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) and date.fromisoformat(value)
    except ValueError:
        ok = False
    return "impossible" if not ok else "dans le futur" if not future and value > today() else ""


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
    """Projets des phases données (None : toutes, même inconnues), par poids : (area, fiche, frontmatter)."""
    out = []
    for area in sorted((ROOT / "areas").iterdir(), key=lambda p: p.name.lower()):
        if not (area / "projects").is_dir():
            continue
        for f in sorted(area.glob("projects/*.md"), key=lambda p: p.name.lower()):
            meta = frontmatter(read(f))
            if phases is None or meta.get("phase") in phases:
                out.append((area.name, f, meta))
    out.sort(key=lambda p: (weight(p[2]), p[0].lower(), p[1].name.lower()))
    return out


def label_of(project):
    return f"{project[0]}/{project[1].stem}"


def weight(meta):
    """`weight` du projet (0 = le plus important) ; absent ou invalide : en fin de liste."""
    value = meta.get("weight", "")
    return int(value) if value.isdigit() and int(value) <= 1000 else NO_WEIGHT


def max_active(area):
    """Plafond de projets actifs de l'area : `max_active_projects` de son Readme, 1 par défaut."""
    readme = ROOT / "areas" / area / "Readme.md"
    value = frontmatter(read(readme)).get("max_active_projects", "1") if readme.is_file() else "1"
    return int(value) if value.isdigit() and int(value) > 0 else 1


def has_session(meta):
    return meta.get("session", "").startswith("https://")


def is_autonomous(meta):
    """Projet mené seul par Claude : `autonomous: true` dans sa fiche. Il a son propre plafond, hors de l'alerte générale."""
    return meta.get("autonomous", "").lower() == "true"


def counted(projects):
    """Projets actifs qui comptent dans l'alerte générale : sans les autonomes."""
    return [p for p in projects if p[2].get("phase") in ACTIVE and not is_autonomous(p[2])]


def session_link(url):
    """Lien de session, nommé d'après l'endroit où il mène : le fil du projet, ou le projet Claude entier."""
    return f"[{'fil' if '/session_' in url or 'thread=' in url else 'projet Claude'}]({url})"


def activities():
    """Activités au long cours : (area, note, frontmatter), notes `type: activity` du `docs/` des areas."""
    out = []
    for f in (ROOT / "areas").glob("*/docs/**/*.md"):
        meta = frontmatter(read(f))
        if meta.get("type") == "activity":
            out.append((f.relative_to(ROOT / "areas").parts[0], f, meta))
    return sorted(out, key=lambda a: (a[0].lower(), a[1].name.lower()))


def readme_drift():
    """Écarts entre le tableau « Projets » d'un Readme et les fiches de son area (la fiche fait foi)."""
    out = []
    for readme in sorted((ROOT / "areas").glob("*/Readme.md"), key=lambda p: p.parent.name.lower()):
        area = readme.parent.name
        phases = {f.stem: frontmatter(read(f)).get("phase", "") for f in (readme.parent / "projects").glob("*.md")}
        m = re.search(r"(?ms)^(?:\*\*Projets\*\*|#+ Projets\b).*?\n(\|.*?)(?=\n[^|]|\Z)", read(readme))
        rows = {}
        for line in m.group(1).splitlines() if m else []:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            name = re.search(r"\[\[(\d\d-[^\]]+)\]\]|\[(\d\d-[^\]]+)\]\(", cells[0])
            if name and len(cells) > 1:
                rows[name.group(1) or name.group(2)] = cells[1].strip("` ")
        for name, phase in rows.items():
            if name not in phases:
                out.append(f"{area}/{name} est dans le Readme, sans fiche")
            elif phase.split(" ")[0] != phases[name]:
                out.append(f"{area}/{name} : le Readme dit `{phase}`, la fiche `{phases[name]}`")
        out += [f"{area}/{n} ({p}) manque au tableau du Readme" for n, p in sorted(phases.items()) if p in LISTED and n not in rows]
    return out


def homes():
    """Home (projet Claude) des areas : (area, Readme, home), d'après le champ `home` du Readme."""
    out = []
    for readme in sorted((ROOT / "areas").glob("*/Readme.md"), key=lambda p: p.parent.name.lower()):
        meta = frontmatter(read(readme))
        home = meta.get("home", "")
        if home.startswith("https://"):
            out.append((readme.parent.name, readme, home))
    return out


def state_of(f, limit=140, section="État"):
    """Première ligne de la section « État » (ou d'une autre) de la note, raccourcie ; « — » si elle manque."""
    m = re.search(rf"(?ms)^## {section}\s*\n(.*?)(?=^## |\Z)", read(f))
    line = next((l.strip() for l in m.group(1).splitlines() if l.strip()), "") if m else ""
    line = re.sub(r"\s+", " ", line)
    return cell(line if len(line) <= limit else line[:limit].rsplit(" ", 1)[0] + "…")


def render(maj, projects, maintained):
    active = [p for p in projects if p[2]["phase"] != "brainstorming"]
    brainstorming = [p for p in projects if p[2]["phase"] == "brainstorming"]

    def row(area, f, meta, with_state):
        session = session_link(meta["session"]) if has_session(meta) else "—"
        phase = meta["phase"] + (" (autonome)" if is_autonomous(meta) else "")
        waiting = f"{cell(meta['waiting_for'])} (depuis {meta.get('waiting_since', '?')})" if meta.get("waiting_for") else "—"
        state = f" {state_of(f)} |" if with_state else ""
        return (f"| {meta.get('weight') or '—'} | {area} | {link(cell(f.stem), f)} | {phase} |{state} {waiting} | "
                f"{session} | {meta.get('updated', '—')} |")

    table = ["| Poids | Area | Projet | Phase | État | En attente | Session Claude | Maj |", "|---|---|---|---|---|---|---|---|"]
    table += [row(*p, True) for p in active]
    if not active:
        table.append("| — | — | Aucun projet en cours | — | — | — | — | — |")
    ongoing = activities()
    if ongoing:
        table += ["", "## Activités au long cours", "", "| Area | Activité | Prochaine action | Maj |", "|---|---|---|---|"]
        table += [f"| {area} | {link(cell(f.stem), f)} | {state_of(f, section='Prochaine action')} | {meta.get('updated', '—')} |"
                  for area, f, meta in ongoing]
    if brainstorming:
        table += ["", "## En brainstorming", "", "| Poids | Area | Projet | Phase | En attente | Session Claude | Maj |", "|---|---|---|---|---|---|---|"]
        table += [row(*p, False) for p in brainstorming]
    if maintained:
        table += ["", "## En maintenance", "", "| Area | Projet | Session Claude | Maj |", "|---|---|---|---|"]
        for area, f, meta in maintained:
            table.append(f"| {area} | {link(cell(f.stem), f)} | {session_link(meta['session'])} | {meta.get('updated', '—')} |")
    home_rows = homes()
    if home_rows:
        table += ["", "## Home des areas", "", "| Area | Projet Claude |", "|---|---|"]
        for area, readme, home in home_rows:
            table.append(f"| {link(area, readme)} | [rouvrir]({home}) |")
    return "\n".join([
        "---", "type: root", f"updated: {maj}", "---", "# Sessions", "",
        "<!-- Généré par _memory_engine/bin/sessions.py (ouverture, grande étape, fermeture) : "
        "ne pas modifier à la main. Tableau principal : projets actifs triés par poids (0 = le plus important), avec phase, état et lien de session Claude ; "
        "les activités au long cours, puis les projets en brainstorming, dans un tableau en dessous ; "
        "les projets en maintenance à part. -->",
        "", *table, ""])


def launch_gaps(area, f, meta):
    """Un projet passe en `running` sans trace de validation ? Compare la fiche à sa version enregistrée (HEAD) ; hors Git, ne dit rien.
    Attendu, section « Validation au lancement » : objectif, critères et cohérence, chacun avec des mots datés de l'utilisateur, qui lui
    sont propres (un même « ok » pour les trois ne prouve pas qu'ils ont été revus) ; projet autonome : le kickoff seul."""
    if meta.get("phase") != "running":
        return ""
    def git(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if git("rev-parse", "--verify", "-q", "HEAD").returncode:
        return ""
    before = git("show", f"HEAD:./{f.relative_to(ROOT).as_posix()}")
    if before.returncode == 0 and frontmatter(before.stdout).get("phase") in ("running", "closing", MAINTENANCE):
        return ""
    points = ["Kickoff"] if meta.get("autonomous") == "true" else ["Objectif", "Critères", "Cohérence"]
    lines, said = section(read(f), "Validation au lancement"), {}
    for point in points:
        line = next((l for l in lines if re.match(rf"\s*[-*] \**{point}\b", l, re.I)), "")
        words = OWN_WORDS.search(line)
        if words and not date_problem(words.group(2)):
            said[point] = plain(words.group(1))
    missing = [p.lower() for p in points if p not in said]
    if missing:
        return f"sans validation datée ({', '.join(missing)})"
    return "avec un seul accord pour plusieurs points" if len(set(said.values())) < len(points) else ""


def check(projects):
    problems = [f"{f.relative_to(ROOT)} : passage en `running` {gap}. Revoir le lancement point par point avec l'utilisateur, puis écrire "
                f"« ### Validation au lancement » (standard-project-lifecycle) ; sinon, laisser `organizing`"
                for a, f, meta in projects if (gap := launch_gaps(a, f, meta))]
    problems += [f"{f.relative_to(ROOT)} : phase `{meta.get('phase') or 'absente'}` inconnue"
                for _, f, meta in open_projects(None) if meta.get("phase") not in PHASES]
    per_area = {}
    for area, f, meta in projects:
        if meta.get("waiting_for") and not meta.get("waiting_since"):
            problems.append(f"{f.relative_to(ROOT)} : `waiting_for` sans `waiting_since` (AAAA-MM-JJ)")
        if meta["phase"] in ACTIVE:
            per_area.setdefault(area, []).append(f.stem)
        if not has_session(meta):
            problems.append(f"{f.relative_to(ROOT)} : projet {meta['phase']} sans lien `session`")
        if weight(meta) == NO_WEIGHT:
            problems.append(f"{f.relative_to(ROOT)} : `weight` absent ou invalide (entier de 0 à 1000, 0 = le plus important)")
    autonomous = [p for p in projects if p[2]["phase"] in ACTIVE and is_autonomous(p[2])]
    for p in autonomous:
        if p[0] != AUTONOMOUS_AREA:
            problems.append(f"{label_of(p)} : projet autonome hors de {AUTONOMOUS_AREA}, seule area où il est permis")
    if len(autonomous) > MAX_AUTONOMOUS:
        problems.append(f"{len(autonomous)} projets autonomes actifs ({', '.join(map(label_of, autonomous))}) ; {MAX_AUTONOMOUS} au plus")
    for area, names in per_area.items():
        limit = max_active(area)
        if len(names) > limit:
            problems.append(f"areas/{area} : {len(names)} projets actifs ({', '.join(names)}) ; "
                            f"{'un seul attendu' if limit == 1 else f'{limit} au plus'}")
    conv = read(ROOT / "_memory_engine" / "Conventions.md")
    expected = dict(re.findall(r"(?m)^- `([a-z-]+)` : ([0-9]+(?:\.[0-9]+)*)\s*$", conv))
    for sk in sorted((ROOT / "_memory_engine" / "skills").glob("*/SKILL.md")):
        name = sk.parent.name
        m = re.search(r"Version du skill : ([0-9]+(?:\.[0-9]+)*)", read(sk))
        want = expected.get(name)
        if not m or want is None or m.group(1) != want:
            problems.append(f"{sk.relative_to(ROOT)} : version du skill {m.group(1) if m else 'absente'}, Conventions attend {want or 'rien (ajouter le skill à « Versions des skills »)'}")
    for src in sorted((ROOT / "_memory_engine" / "agents").glob("*.md")):
        dst = ROOT / ".claude" / "agents" / src.name
        if not dst.is_file() or read(dst) != read(src):
            problems.append(f"{dst.relative_to(ROOT)} : agent non déployé, copier {src.relative_to(ROOT)}")
    files = [ROOT / "README.md", ROOT / "MAIN.md", SESSIONS, *(ROOT / "_memory_engine").rglob("*.md")]
    for pattern in ("*/Readme.md", "*/projects/*.md"):
        files += (ROOT / "areas").glob(pattern)
    docs = [f for area in (ROOT / "areas").iterdir() for f in area.rglob("*.md")]
    for f in {*files, *docs}:
        if not f.is_file():
            continue
        if damaged(f):
            problems.append(f"{f.relative_to(ROOT)} : fichier illisible ou pas en UTF-8, à réenregistrer")
        kind = frontmatter(read(f)).get("type")
        if kind and kind not in TYPES:
            problems.append(f"{f.relative_to(ROOT)} : type `{kind}` inconnu (types : {', '.join(sorted(TYPES))})")
        meta = frontmatter(read(f))
        if meta.get("status") and meta["status"] not in ("verified-by-human", "inferred", "unverified", "draft"):
            problems.append(f"{f.relative_to(ROOT)} : `status` `{meta['status']}` inconnu (verified-by-human, inferred, unverified, draft)")
        if kind == "activity" and (meta.get("phase") or meta.get("weight") or "docs" not in f.relative_to(ROOT).parts):
            problems.append(f"{f.relative_to(ROOT)} : une activité n'a ni `phase` ni `weight` et vit dans le `docs/` de son area")
        for key in ("updated", "waiting_since", "verified", "valid_to"):
            wrong = date_problem(meta[key], future=key == "valid_to") if meta.get(key) else ""
            if wrong:
                problems.append(f"{f.relative_to(ROOT)} : `{key}` : {meta[key]}, date {wrong} (attendu : AAAA-MM-JJ)")
        if f.name == "Readme.md" and f.parent.parent == ROOT / "areas" and not read(f).strip():
            problems.append(f"{f.relative_to(ROOT)} : Readme vide")
        for n, line in enumerate(read(f).splitlines(), 1):
            if line.lstrip().startswith("|") and PIPED_LINK.search(line):
                problems.append(f"{f.relative_to(ROOT)}:{n} : lien à alias dans une ligne de tableau "
                                "(mettre un lien Markdown standard)")
    return problems


def plain(name):
    """Nom comparable : sans casse, accents (deux écritures Unicode possibles), espaces, tirets ni `.md`."""
    name = unicodedata.normalize("NFD", name.strip().removesuffix(".md"))
    return "".join(c for c in name if c.isalnum()).casefold()


def unnumbered(name):
    """Nom comparable sans son numéro : 01-PreparerLeSol → preparerlesol."""
    return plain(re.sub(r"^\s*\d+\s*-\s*", "", name))


def find(target, everything):
    """Fiches désignées par « Area/Projet » ou « Projet », puis fiches au nom proche s'il n'y en a aucune."""
    area, _, name = target.rpartition("/")
    in_area = [p for p in everything if plain(p[0]) == plain(area)]
    known_area = bool(plain(area)) and any(plain(d.name) == plain(area) for d in (ROOT / "areas").iterdir())
    pool = in_area if known_area else everything
    if known_area or not plain(area):
        found = [p for p in pool if plain(p[1].stem) == plain(name)]
        # « PreparerLeSol » désigne 01-PreparerLeSol, s'il n'y en a qu'un
        found = found or [p for p in pool if unnumbered(p[1].stem) == plain(name)]
        if found:
            return found, []
    wanted = unnumbered(name)

    def is_near(other):
        inside = min(len(wanted), len(other)) >= 4 and (wanted in other or other in wanted)
        return inside or SequenceMatcher(None, wanted, other).ratio() >= 0.8

    return [], [p for p in pool if wanted and is_near(unnumbered(p[1].stem))]


def field(text, name):
    """Texte d'un champ du Readme : ligne « **Nom** : … », ou premier paragraphe sous un titre « ### Nom »."""
    name = name.replace("'", "['’]")
    m = re.search(rf"(?m)^\*\*{name}\*\*\s*:[ \t]*(.*)$", text) or re.search(rf"(?m)^#+ {name}[ \t]*\n+(?!#)(.+)$", text)
    return m.group(1).strip() if m else ""


def is_assent(words):
    """Un simple accord (« oui », « ok, c'est bien ça ») n'est pas une raison d'être en soi : il porte sur une phrase déjà écrite (voir ENOUGH)."""
    return not re.sub(r"(?i)\b(oui|ok|d'accord|exact(ement)?|parfait|c'est (bien |toujours )?([çc]a|bon|juste|vrai)|je (valide|confirme))(?!\w)|[\W_]", "", words.replace("’", "'"))


def field_gap(value):
    """Ce qui manque à un champ pour compter comme écrit par l'utilisateur : ses mots entre guillemets, datés,
    ou un texte déjà écrit qu'il a jugé suffisant, à une date ; vide si rien ne manque."""
    enough = ENOUGH.search(value)
    if enough and not re.match(r"à préciser", value, re.I) and not date_problem(enough.group(1)):
        return ""
    if not value or re.match(r"(à préciser|provisoire)", value, re.I):
        return "à préciser"
    words = OWN_WORDS.search(value)
    if not words or date_problem(words.group(2)) or "ne sais pas" in words.group(1).lower() or is_assent(words.group(1)):
        return "écrit, sans les mots datés de l'utilisateur ni son accord daté"
    return ""


def section(text, name):
    """Lignes d'une section du Readme, sous « ### Nom » ou « **Nom** », jusqu'au titre suivant ; la première est la fin de la ligne de titre."""
    text = re.sub(r"(?s)%%.*?%%", "", text)
    m = re.search(rf"(?ms)^(?:#+ {name}\b|\*\*{name}\*\*)(.*?)(?=^#|^\*\*[^*\n]+\*\*|\Z)", text)
    return m.group(1).splitlines() if m else []


def entries(lines):
    """Vraies entrées d'une section, puces ou lignes de tableau : sans en-tête, ni « — », ni « aucune », ni « à préciser »."""
    out = []
    for n, line in enumerate(lines):
        line = line.strip()
        if line.startswith("|"):
            if set(line) <= set("|-: ") or (n + 1 < len(lines) and re.match(r"\s*\|[-: |]+$", lines[n + 1])):
                continue
            line = line.strip("|").split("|")[0].strip()
        elif re.match(r"[-*] ", line):
            line = line[2:].strip()
        else:
            continue
        if re.search(r"\w", line) and not re.match(r"\W*(aucune?\b|à préciser)", line, re.I):
            out.append(line)
    return out


def done_projects(area):
    """Projets effectués de l'area, du plus ancien au plus récent : (début au Journal, dernière maj, nom, issue). Calculé depuis les fiches."""
    out = []
    for _, f, meta in (p for p in open_projects(CLOSED) if p[0] == area):
        dates = re.findall(r"(?m)^- \**(\d{4}-\d{2}-\d{2})", read(f))
        end = meta.get("updated", "?")
        out.append((min([*dates, end]), end, f.stem, "terminé" if meta["phase"] == MAINTENANCE else "arrêté"))
    return sorted(out)


# La question d'une area sans raison d'être ; c'est la seule qui se pose, les autres champs s'affinent d'eux-mêmes
WHY = "Raison d'être"
QUESTION = "Que veux-tu tenir dans {}, et pourquoi cela compte-t-il pour toi ?"


def area_gaps(area, text):
    """Champs encore vides ou sans l'accord de l'utilisateur : {champ : manque}. Seule la raison d'être empêche d'être prête."""
    gaps = {name: field_gap(field(text, name)) for name in ("Raison d'être", "Standard à tenir")}
    principles = entries(section(text, "Principes"))
    if not any(not field_gap(p) for p in principles):
        gaps["Principes"] = "écrits, aucun avec les mots datés de l'utilisateur ni son accord daté" if principles else "à préciser"
    if not done_projects(area) and field_gap(field(text, "Déjà fait")):
        gaps["Déjà fait"] = "aucun projet clos, rien de dit par l'utilisateur"
    if not entries(section(text, "Idées")):
        gaps["Idées"] = "aucune idée pour la suite"
    return {name: gap for name, gap in gaps.items() if gap}


def area_state(area):
    """État d'une area et champs manquants : (idée | à préciser | en veille | prête | active, {champ : manque}). Tout est calculé."""
    readme = ROOT / "areas" / area / "Readme.md"
    if not readme.is_file():
        return "idée", {}
    gaps = area_gaps(area, read(readme))
    if gaps.get(WHY) == "à préciser":
        return "à préciser", gaps
    at_work = any(p[0] == area for p in open_projects(ACTIVE)) or any(a[0] == area for a in activities())
    asleep = re.search(r"(?m)^\*\*Areas en sommeil\*\*.*$", read(ROOT / "MAIN.md"))
    if not at_work and asleep and f"areas/{area}/" in asleep.group(0):
        return "en veille", gaps
    return ("à préciser" if WHY in gaps else "active" if at_work else "prête"), gaps


def gate_area(name):
    """L'area peut-elle avoir une page ? 0 = oui (prête ou active), 2 = non. N'écrit rien."""
    area = next((d.name for d in (ROOT / "areas").iterdir() if d.is_dir() and plain(d.name) == plain(name)), name)
    state, gaps = area_state(area)
    print(f"{state.upper()} : {area}, au {today()}. " + ("Une page est permise." if state in ("prête", "active") else "Pas de page."))
    if state == "idée":
        print("Aucun Readme : une area se lance par un projet de MyMain.")
        return 2
    for name_, gap in gaps.items():
        print(f"{'Manque' if name_ == WHY else 'À affiner, sans bloquer'} : {name_} ({gap}).")
    text = read(ROOT / "areas" / area / "Readme.md")
    if state == "à préciser":
        asked = ASKED.search("\n".join([field(text, WHY), *section(text, WHY)]))
        written = gaps[WHY] != "à préciser"
        if asked:
            print(f"Question déjà posée le {asked.group(1)} : ne pas la reposer.")
        elif written:
            print("Question à poser, une seule fois : montrer la raison d'être écrite et demander « Est-ce suffisant pour démarrer ? » (un accord suffit : ajouter « (jugé suffisant le AAAA-MM-JJ) » à la fin de la ligne)")
        else:
            question = QUESTION.format(area)
            print(f"Question à poser, une seule fois : « {question} » (« je ne sais pas encore » est une réponse ; un simple « oui » n'en est pas une, il le dit avec ses mots)")
    done = done_projects(area)
    if done:
        print("Projets effectués (début → dernière mise à jour, calculé depuis les fiches) :")
        print("\n".join(f"- {start} → {end} · {stem} · {issue}" for start, end, stem, issue in done))
    return 0 if state in ("prête", "active") else 2


def list_areas():
    """État de toutes les areas, et ce qui manque à celles « à préciser ». N'écrit rien, ne pose aucune question."""
    states = {d.name: area_state(d.name) for d in sorted((ROOT / "areas").iterdir(), key=lambda p: p.name.lower()) if d.is_dir()}
    for state in ("active", "prête", "en veille", "idée"):
        names = [a for a, (st, _) in states.items() if st == state]
        if names:
            print(f"{state.capitalize()} : {', '.join(names)}")
    todo = {a: gaps for a, (st, gaps) in states.items() if st == "à préciser"}
    print(f"À préciser : {len(todo)}")
    for area, gaps in todo.items():
        print(f"- {area} : raison d'être " + ("à dire" if gaps[WHY] == "à préciser" else "écrite, à juger suffisante"))
    return 0


def gate(target, cancelled=None):
    """Contrôle du lancement d'un projet : 0 = passe, 2 = bloqué, 1 = à préciser. N'écrit rien.
    Règle : dans une area, un projet ne s'ouvre pas tant que le plafond de projets actifs de l'area est atteint ; entre areas,
    aucune contrainte. `cancelled` : fait comme si ce projet actif de l'area était annulé."""
    if target.endswith("/") and plain(target) and cancelled is None:
        return gate_area(target.rstrip("/"))
    if not plain(target.rpartition("/")[2]):
        print(USAGE)
        return 1
    everything = open_projects(None)
    found, near = find(target, everything)
    if len(found) > 1:
        print(f"À PRÉCISER : plusieurs fiches pour {target} : {', '.join(map(label_of, found))}. Relancer avec le nom complet.")
        return 1
    mine = found[0] if found else None
    phase = mine[2].get("phase", "") if mine else None
    label = label_of(mine) if mine else target.strip()
    if mine and phase not in PHASES:
        print(f"À PRÉCISER : {label} a une phase inconnue (`{phase or 'absente'}`). Corriger sa fiche, puis relancer.")
        return 1
    typed = target.rpartition("/")[0]
    area = mine[0] if mine else next((d.name for d in (ROOT / "areas").iterdir() if d.is_dir() and plain(typed) and plain(d.name) == plain(typed)), None)
    if not area:
        print(f"À PRÉCISER : l'area de {label} est inconnue ou absente (`gate \"<Area>/<Projet>\"`).")
        for p in near:
            print(f"Nom proche : {label_of(p)} ({p[2].get('phase')}).")
        return 1
    if phase == MAINTENANCE:
        print(f"PASSE : {label} est en monitoring (maintenance), ce n'est pas un lancement.")
        return 0
    if phase in ACTIVE:
        print(f"PASSE : {label} est déjà en cours ({phase}), ce n'est pas un lancement.")
        return 0

    def rank(p):
        return weight(p[2]), p[0].lower(), p[1].name.lower()

    # Une phase inconnue compte comme un projet actif : une faute de frappe ne doit pas ouvrir la porte
    blockers = sorted((p for p in everything if p[0] == area and (p[2].get("phase") in ACTIVE or p[2].get("phase") not in PHASES)
                       and (not mine or p[1] != mine[1])), key=rank)
    cap = max_active(area)
    if cancelled is not None:
        gone, _ = find(cancelled, everything)
        if len(gone) != 1 or gone[0][1] not in [p[1] for p in blockers]:
            print(f"REFUSÉ : {cancelled} n'est pas un projet actif de {area}"
                  + (f" ; ce sont {', '.join(map(label_of, blockers))}." if blockers else " ; il n'y en a aucun."))
            return 2
        if len(blockers) - 1 >= cap:
            print(f"BLOQUÉ même après l'annulation de {label_of(gone[0])} : {area} garde {len(blockers) - 1} projet(s) actif(s), plafond {cap}. Ne rien annuler.")
            return 2
        print(f"PASSE si {label_of(gone[0])} est annulé : {label} prend sa place dans {area}. Rien n'est encore écrit.")
        return 0

    def line(p):
        known = p[2].get("phase") in PHASES
        parts = [label_of(p), p[2]["phase"] if known else f"phase inconnue (`{p[2].get('phase') or 'absente'}`), à corriger",
                 f"maj {p[2].get('updated', '?')}"]
        if p[2].get("waiting_for"):
            parts.append(f"attend {p[2]['waiting_for']}")
        if has_session(p[2]):
            parts.append(session_link(p[2]["session"]))
        return f"- {p[2].get('weight') or 'sans poids'} · " + " · ".join(parts)

    everyone_active = counted(everything)
    if len(blockers) < cap:
        print(f"PASSE : {label} peut s'ouvrir, {area} a {len(blockers)} projet(s) actif(s) sur {cap} permis.")
        for p in near:
            print(f"Nom proche : {label_of(p)} ({p[2].get('phase')}).")
        if len(everyone_active) > MAX_ACTIVE_ALERT:
            print(f"Rappel : {len(everyone_active)} projets actifs sur tout le brain (alerte au-delà de {MAX_ACTIVE_ALERT}), sans blocage entre areas.")
        return 0
    first = blockers[0]
    top, value = label_of(first), first[2].get("weight") or "absent"
    state = f"poids {mine[2].get('weight') or 'absent'}, {phase}" if mine else "aucune fiche"
    print(f"BLOQUÉ : {label} ({state}) : {area} a déjà {len(blockers)} projet(s) actif(s), plafond {cap}.")
    for p in near:
        print(f"Nom proche : {label_of(p)} ({p[2].get('phase')}).")
    print(f"Projet qui bloque : {top} (poids {value}, {first[2].get('phase')}).")
    others = [p for p in everything if p[2].get("phase") not in CLOSED and (not mine or p[1] != mine[1])]
    print(f"\nProjets en cours : {len(others)} (poids 0 = le plus important)")
    groups = (("Actifs", lambda x: x in ACTIVE), ("En collecte (brainstorming)", lambda x: x == "brainstorming"),
              ("Phase inconnue", lambda x: x not in PHASES))
    for title, belongs in groups:
        rows = sorted((p for p in others if belongs(p[2].get("phase"))), key=rank)
        if rows:
            print(f"\n{title} : {len(rows)}")
            print("\n".join(map(line, rows)))
    reopen = f" : {session_link(first[2]['session'])}" if has_session(first[2]) else ""
    aside = {None: f"Noter {label} en idée de son area, sans fiche.",
             "cancelled": f"Laisser {label} annulé, et le noter en idée s'il vaut encore."}.get(
                 phase, f"Sortir {label} du cycle : fiche en `cancelled`, et une idée si elle vaut encore.")
    print(f"\nSorties :\n1. Reprendre et finir {top}{' (déjà en closing)' if first[2].get('phase') == 'closing' else ''}{reopen}"
          f"\n2. {aside}\n3. Annuler {top} : {label} prend sa place dans {area}.")
    return 2


def main():
    projects = open_projects()
    maintained = [p for p in open_projects([MAINTENANCE]) if has_session(p[2])]
    old = read(SESSIONS) if SESSIONS.exists() else ""
    old_maj = frontmatter(old).get("updated", today())
    if render(old_maj, projects, maintained) == old:
        print("SESSIONS.md : inchangé")
    else:
        SESSIONS.write_text(render(today(), projects, maintained), encoding="utf-8")
        print("SESSIONS.md : mis à jour")
    active = [label_of(p) for p in counted(projects)]
    if len(active) > MAX_ACTIVE_ALERT:
        print(f"Alerte : {len(active)} projets actifs sur tout le brain (plus de {MAX_ACTIVE_ALERT}) : {', '.join(active)}")
    for p in projects:
        if p[2]["phase"] == "closing":
            print(f"Alerte : closing à finir : {label_of(p)} (maj {p[2].get('updated', '?')})")
    for gap in readme_drift():
        print(f"Alerte : tableau Projets à corriger : {gap}")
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
    args = sys.argv[1:]
    if not args:
        sys.exit(main())
    if args == ["areas"]:
        sys.exit(list_areas())
    if args[0] == "gate" and len(args) == 2:
        sys.exit(gate(args[1]))
    if args[0] == "gate" and len(args) == 4 and args[2] == "--cancel":
        sys.exit(gate(args[1], args[3]))
    print(USAGE)
    sys.exit(1)
