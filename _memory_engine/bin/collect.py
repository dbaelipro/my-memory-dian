#!/usr/bin/env python3
"""Écrit dans areas/<Area>/docs/resources/ les notes des sources web relevées par Claude dans Chrome :
vidéos YouTube, articles Substack, pages web (le pendant de linkedin.py pour ces sources).

Usage, depuis n'importe où :
  python3 _memory_engine/bin/collect.py known                  adresses déjà importées ou ignorées, séparées par des virgules
  python3 _memory_engine/bin/collect.py check <url>            dit si l'adresse est déjà connue (registre ou note) et où
  python3 _memory_engine/bin/collect.py write lot.json         écrit une note par source du lot, sans doublon
  python3 _memory_engine/bin/collect.py write lot.json --dry-run   montre ce qui serait écrit
  python3 _memory_engine/bin/collect.py drop <url> [raison]    supprime la note d'une source et l'ignore à l'avenir
  python3 _memory_engine/bin/collect.py video <url> <Area>    vidéo YouTube : description et transcription par yt-dlp (sans passer par la page), note écrite sans doublon
  python3 _memory_engine/bin/collect.py bookmarks [--file Bookmarks]   favoris Chrome du seul dossier réglé dans settings.md (« Dossier de favoris ») : les nouveaux liens vont dans la file
  python3 _memory_engine/bin/collect.py serve <dossier> [port]   récepteur local (127.0.0.1) : le navigateur y envoie ses lots, le texte ne passe pas par Claude
  python3 _memory_engine/bin/collect.py inbox                  liens gardés dans la file (sources/web/inbox/*.json, remplie par `bookmarks`), à lire puis écrire ; `write` les retire de la file
  python3 _memory_engine/bin/collect.py last                   date de la dernière collecte et jours écoulés
  python3 _memory_engine/bin/collect.py register               complète le registre depuis les notes présentes (migration)

Le lot est une liste JSON (« kind: web » : extractor et paywall en plus, affichés par `write`) produite par _memory_engine/bin/collect-browser.js (SRC.show()), complétée par Claude :
  kind      video | substack | web
  url       adresse de la source (canonique : le script la recalcule)
  title     titre
  author    auteur, chaîne ou publication
  date      date de publication, AAAA-MM-JJ (peut être vide)
  saved     date d'enregistrement, AAAA-MM-JJ (Substack ; sinon la date du jour)
  status    statut HTTP de la lecture (200 attendu)
  complete  true si le texte est entier (false : vidéo sans transcription, page lue en partie ; un article Substack
            incomplet, payant sans abonnement, n'est pas importé et reste à reprendre)
  text      texte de la source en Markdown (espaces normalisés par le navigateur)
  length    longueur du texte normalisé relevée dans le navigateur (garde-fou de recopie)
  area      nom exact d'un dossier de areas/, ou « Autres »
  facultatifs : publication, duration, lang

Le registre sources/web/registry.md garde une ligne par adresse déjà vue (importée ou ignorée) : un
réimport est impossible, même si la note est déplacée dans une autre area ou supprimée. Une ligne de
registre ne s'efface jamais. Une adresse déjà présente en frontmatter `url:` d'une note de
areas/*/docs/resources/ est aussi connue (notes écrites à la main avant le registre).

Une note va dans areas/<Area>/docs/resources/AAAA-MM-JJ-<slug>.md (area « Autres » : sources/web/Autres/).
Un texte raccourci ou allongé à la recopie fait refuser le lot entier (comme linkedin.py).
"""
import hashlib
import html
import http.server
import json
import re
import secrets
import subprocess
import sys
import tempfile
import unicodedata
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, parse_qsl, urlsplit
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
from linkedin import js_length  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "sources" / "web"
INBOX = WEB / "inbox"   # file remplie par `bookmarks` (favoris Chrome) ou à la main
AREAS = ROOT / "areas"
REGISTRE = WEB / "registry.md"
FALLBACK = "Autres"
KINDS = {"video": "youtube", "substack": "substack", "web": "web"}
TODAY = datetime.now(ZoneInfo("Europe/Paris")).strftime("%Y-%m-%d")
REGISTRE_LINE = re.compile(r"^- (\S+) — (\d{4}-\d{2}-\d{2}) — (importé|ignoré)\b", re.M)
ALIAS_LINE = re.compile(r"^- (\S+) — \S+ — importé — alias de (\S+)$", re.M)
URL_LINE = re.compile(r'^url:\s*"?(\S+?)"?\s*$', re.M)
# Même liste que dans collect-browser.js (canonical)
DROP_PARAMS = re.compile(r"^(utm_.*|mc_.*|fbclid|gclid|igshid|si|feature|ref|reference|referrer|source|sourceid|r|triedRedirect|publication_id|post_id|isFreemail|token|showWelcomeOnShare)$", re.I)
YT_ID = re.compile(r"^/(?:shorts|live|embed|v)/([\w-]{6,})")


def normalize(text):
    """À l'identique de norm() dans collect-browser.js : espaces normalisés, sauf dans les blocs de code."""
    parts = re.split(r"(^```\n[\s\S]*?\n```$)", re.sub(r"\r\n?", "\n", text or ""), flags=re.M)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r"[\u00a0\u202f\u2007\t ]+", " ", parts[i])
        parts[i] = re.sub(r"\n{3,}", "\n\n", re.sub(r" *\n *", "\n", parts[i]))
    return "".join(parts).strip(" \n")


def canonical(url):
    """Adresse canonique, à l'identique de canonical() dans collect-browser.js."""
    u = urlsplit(url.strip())
    host = re.sub(r"^(www|m)\.", "", u.hostname.lower() if u.hostname else "")
    query = parse_qsl(u.query, keep_blank_values=True)
    if host == "youtu.be":
        return "https://www.youtube.com/watch?v=" + u.path[1:]
    if host in ("youtube.com", "youtube-nocookie.com"):
        m = YT_ID.match(u.path)
        v = m.group(1) if m else dict(query).get("v")
        if v:
            return "https://www.youtube.com/watch?v=" + v
    keep = [(k, v) for k, v in query if not DROP_PARAMS.match(k)]
    q = "?" + "&".join(f"{k}={v}" for k, v in keep) if keep else ""
    if not host:
        raise ValueError(f"adresse invalide : {url!r}")
    route = "#" + u.fragment if u.fragment[:1] in ("/", "!") else ""   # « #/page » est une autre page, « #titre » non
    return "https://" + host + re.sub(r"/+$", "", u.path) + q + route


def slugify(text, limit=50):
    text = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text[:limit].rstrip("-") or "source"


def yaml_str(value):
    return json.dumps(value or "", ensure_ascii=False)


def resource_notes():
    notes = [n for d in AREAS.glob("*/docs/resources") for n in d.glob("*.md")]
    if WEB.exists():
        notes += list(WEB.rglob("*.md"))
    return notes


def note_urls():
    """Adresses canoniques des notes déjà présentes (frontmatter `url:`), avec leur chemin."""
    found = {}
    for n in resource_notes():
        if n.name == "registry.md":
            continue
        head = re.match(r"---\n(.*?)\n---\n", n.read_text(encoding="utf-8"), re.S)
        m = URL_LINE.search(head.group(1)) if head else None
        if m and "linkedin.com" not in m.group(1):
            try:
                found[canonical(m.group(1))] = n
            except Exception:
                pass
    return found


def find_note(url):
    """Note d'une source, même connue sous une autre adresse (alias du registre)."""
    notes = note_urls()
    alias_of = dict(ALIAS_LINE.findall(REGISTRE.read_text(encoding="utf-8"))) if REGISTRE.exists() else {}
    main_url = alias_of.get(url, url)
    for u, n in notes.items():
        if u in (url, main_url) or alias_of.get(u) == main_url:
            return n
    return None


def registre():
    return REGISTRE_LINE.findall(REGISTRE.read_text(encoding="utf-8")) if REGISTRE.exists() else []


def known_urls():
    return {u for u, _, _ in registre()} | set(note_urls())


def register(url, state, detail, date=TODAY):
    if (url, state) in {(u, e) for u, _, e in registre()}:
        return
    if not REGISTRE.exists():
        WEB.mkdir(parents=True, exist_ok=True)
        REGISTRE.write_text(
            "---\ntype: web-registry\n---\n# Registre des sources web\n\n"
            "Une ligne par source déjà vue par la collecte (vidéo YouTube, article Substack, page web) : "
            "importée (chemin de la note) ou ignorée (raison). Une adresse inscrite ici n'est jamais "
            "réimportée, même si sa note a été déplacée ou supprimée. Tenu par "
            "`_memory_engine/bin/collect.py` : ne pas modifier à la main, ne jamais effacer une ligne.\n\n",
            encoding="utf-8")
    with REGISTRE.open("a", encoding="utf-8") as f:
        f.write(f"- {url} — {date} — {state} — {detail}\n")


def area_ok(area):
    return area == FALLBACK or area in {d.name for d in AREAS.iterdir() if d.is_dir()}


def area_dir(area):
    if not area_ok(area):
        raise SystemExit(f"area inconnue : {area!r} (ls areas, ou « {FALLBACK} »)")
    if area == FALLBACK:
        return WEB / FALLBACK
    return AREAS / area / "docs" / "resources"


def render(item, url, area):
    """`url` : adresse canonique (registre) ; la note garde l'adresse d'origine, qui s'ouvre."""
    shown = item.get("origin") or item["url"]
    kind = item["kind"]
    src = KINDS[kind]
    saved = item.get("saved") or TODAY
    fm = ["---", "type: source", f"source: {src}", f"url: {shown}", f"title: {yaml_str(item.get('title'))}",
          f"author: {yaml_str(item.get('author'))}"]
    if item.get("publication"):
        fm.append(f"publication: {yaml_str(item['publication'])}")
    fm += [f"date: {item.get('date') or ''}", f"saved: {saved}", f"area: {area}"]
    if item.get("duration"):
        fm.append(f"duration: {yaml_str(item['duration'])}")
    if item.get("lang"):
        fm.append(f"lang: {yaml_str(item['lang'])}")
    fm += [f"complete: {'true' if item.get('complete') else 'false'}", f"tags: [{src}]", "---", ""]
    head = [f"# {item.get('title') or url}", ""]
    meta = [f"**Auteur :** {item.get('author') or '—'}"]
    if item.get("date"):
        meta.append(f"**Date :** {item['date']}")
    meta.append(f"**Source :** {shown}")
    if not item.get("complete"):
        meta.append("**Attention :** texte incomplet (" + ("article payant, début seulement" if kind == "substack"
                    else "pas de transcription disponible" if kind == "video" else "page lue en partie") + ")")
    return "\n".join(fm + head + ["  \n".join(meta), "", "---", "", item["text"].rstrip(), ""])


def alias(item, url):
    """Inscrit comme alias l'adresse ouverte et celle gardée par l'utilisateur (lien court), si elles diffèrent."""
    for given in filter(None, (item.get("origin"), item.get("asked"))):
        o = canonical(given)
        if o != url and o not in {u for u, _, _ in registre()}:
            register(o, "importé", f"alias de {url}")


def cmd_write(path, dry):
    """Tout est contrôlé avant la première écriture : un lot est écrit en entier ou refusé."""
    try:
        lot = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise SystemExit(f"LOT REFUSÉ : {path} illisible ({e})")
    known = known_urls()
    kept = {canonical(i["url"]): i["saved"] for i in inbox_items() if i.get("saved")}   # date d'ajout du favori
    plan, problems, seen = [], [], set()
    for item in lot if isinstance(lot, list) else [lot]:
        try:
            url = canonical(item["url"])
            given = [canonical(item[k]) for k in ("origin", "asked") if item.get(k)]
        except (KeyError, TypeError, AttributeError, ValueError) as e:
            problems.append(f"source sans adresse valide ({e})")
            continue
        if url in seen:
            problems.append(f"{url} : deux fois dans le lot")
            continue
        seen.add(url)
        item["saved"] = item.get("saved") or next((kept[u] for u in [*given, url] if u in kept), "")
        if item.get("kind") not in KINDS:
            problems.append(f"{url} : kind inconnu {item.get('kind')!r}")
            continue
        text = normalize(item.get("text"))
        if text and js_length(text) != item.get("length"):
            problems.append(f"{url} : longueur {js_length(text)} au lieu de {item.get('length')} (recopie fautive)")
            continue
        if item.get("status") != 200:
            problems.append(f"{url} : statut {item.get('status')} (page en erreur, à relancer)")
            continue
        if url in known:
            note = find_note(url)
            # Même adresse déclarée par le site mais autre texte : ce n'est pas la même page.
            words = set(re.findall(r"\w{4,}", text.lower()))
            old = set(re.findall(r"\w{4,}", note.read_text(encoding="utf-8").lower())) if note else words
            other = words and len(words & old) < 0.5 * len(words)
            plan.append((url, "conflit" if other and any(g not in known for g in given) else "déjà connue", item))
            continue
        if not area_ok(item.get("area") or FALLBACK):
            problems.append(f"{url} : area inconnue {item.get('area')!r} (ls areas, ou « {FALLBACK} »)")
            continue
        if any(item.get(k) and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(item[k])) for k in ("date", "saved")):
            problems.append(f"{url} : date {item.get('date')!r} ou {item.get('saved')!r} hors du format AAAA-MM-JJ")
            continue
        if item["kind"] == "substack" and not item.get("complete"):
            # Pas d'inscription au registre : l'article pourra être repris si l'utilisateur s'abonne.
            plan.append((url, "incomplet", None))
            continue
        item["text"] = text
        # Une page web vide a pu être lue trop tôt : on la garde dans la file au lieu de l'ignorer pour toujours.
        plan.append((url, "à écrire" if text else "vide" if item["kind"] == "web" else "ignorée", item))
    if problems:
        print("LOT REFUSÉ :\n  " + "\n  ".join(problems))
        raise SystemExit(1)
    written = 0
    for url, what, item in plan:
        if what == "déjà connue":
            note = find_note(url)
            print(f"= {url} (déjà connue{f' : {note.relative_to(ROOT)}' if note else ''})")
            if not dry:
                alias(item, url)
            continue
        if what == "conflit":
            print(f"! {item.get('asked') or item.get('origin')} : le site lui donne l'adresse d'une source déjà gardée ({url}), mais un autre texte. "
                  "Non importée, reste dans la file : à signaler")
            continue
        if what == "vide":
            print(f"! {url} (page vide, sans doute lue trop tôt : non importée, reste dans la file, à relancer)")
            continue
        if what == "incomplet":
            print(f"~ {url} (article payant incomplet, non importé, non inscrit au registre)")
            continue
        if what == "ignorée":
            print(f"- {url} (sans texte, ignorée)")
            if not dry:
                register(url, "ignoré", "sans texte")
            continue
        area = item.get("area") or FALLBACK
        folder = area_dir(area)
        date = item.get("date") or item.get("saved") or TODAY
        target = folder / f"{date}-{slugify(item.get('title'))}.md"
        n = 2
        while target.exists():
            target = folder / f"{date}-{slugify(item.get('title'))}-{n}.md"
            n += 1
        print(f"+ {target.relative_to(ROOT)}  ({item['kind']}, {len(item['text'])} car., {'complet' if item.get('complete') else 'INCOMPLET'}{', lecture de repli' if item.get('extractor') == 'repli' else ''}{', PAGE PAYANTE' if item.get('paywall') else ''})")
        if item["kind"] == "web":   # de quoi repérer un mur de connexion ou un aperçu
            print(f"    début : {item['text'][:120]!r}\n    fin   : {item['text'][-120:]!r}")
        if not dry:
            folder.mkdir(parents=True, exist_ok=True)
            target.write_text(render(item, url, area), encoding="utf-8")
            register(url, "importé", str(target.relative_to(ROOT)).replace("areas/", "", 1))
            alias(item, url)
            written += 1
    if not dry:
        clear_inbox()
    print(f"{written} note(s) écrite(s)" + (" (essai à blanc)" if dry else ""))
    if written:   # le rapprochement avec un projet se perd s'il n'est que dans la consigne de l'agent
        active = [f"{f.parents[1].name}/{f.stem}" for f in sorted(AREAS.glob("*/projects/*.md"))
                  if re.search(r"^phase: (organizing|running)\b", f.read_text(encoding="utf-8"), re.M)]
        print("À écrire dans le compte rendu, pour chaque note : « sert à <projet> parce que… », ou « aucun projet ». "
              "Projets actifs : " + (", ".join(active) or "aucun"))


def inbox_items():
    items = []
    for f in sorted(INBOX.glob("*.json")) if INBOX.exists() else []:
        try:
            item = json.loads(f.read_text(encoding="utf-8"))
            canonical(item["url"])
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            print(f"! {f.relative_to(ROOT)} illisible, laissé en place : {e}")
            continue
        item["_file"] = f
        items.append(item)
    return items


def cmd_inbox():
    """Liste la file : les adresses gardées dans la file, à lire dans Chrome puis à écrire avec `write`."""
    clear_inbox()
    for it in inbox_items():
        print(f"nouvelle : {it.get('title')!r} {it['url']}")
    # (les liens déjà connus sont retirés par clear_inbox, appelé ici et par `write`)


def clear_inbox():
    """Retire de la file tout lien dont l'adresse est connue (importée, ignorée ou alias)."""
    known = known_urls()
    for it in inbox_items():
        if canonical(it["url"]) in known:
            it["_file"].unlink()


def cmd_drop(url, reason):
    url = canonical(url)
    path = find_note(url)
    if path:
        path.unlink()
        print(f"supprimée : {path.relative_to(ROOT)}")
    else:
        print(f"note introuvable pour {url} ; adresse inscrite comme ignorée")
    register(url, "ignoré", reason or "retiré par l'utilisateur")


def cmd_last():
    dates = [d for _, d, e in registre() if e == "importé"]
    if not dates:
        print("aucune collecte")
        return
    last = max(dates)
    days = (datetime.strptime(TODAY, "%Y-%m-%d") - datetime.strptime(last, "%Y-%m-%d")).days
    print(f"dernière collecte : {last} ({days} jours)")


def cmd_register():
    added = 0
    for url, n in note_urls().items():
        if url not in {u for u, _, _ in registre()}:
            register(url, "importé", str(n.relative_to(ROOT)).replace("areas/", "", 1))
            added += 1
    print(f"{added} ligne(s) ajoutée(s) au registre")


def transcript_from_json3(data, step=60):
    """Transcription en paragraphes, un repère [mm:ss] par minute (même mise en forme que collect-browser.js)."""
    text, last, para = "", -10**6, ""
    for ev in data.get("events", []):
        words = "".join(sg.get("utf8", "") for sg in ev.get("segs", []) or []).replace("\n", " ").strip()
        if not words:
            continue
        at = ev.get("tStartMs", 0) // 1000
        if at - last >= step:
            if para:
                text += para.strip() + "\n\n"
            h, m, sec = at // 3600, at % 3600 // 60, at % 60
            para = f"[{h}:{m:02d}:{sec:02d}] " if h else f"[{m}:{sec:02d}] "
            last = at
        para += words + " "
    return (text + para.strip()).strip()


def pick_subtitles(info):
    """(langue, manuels ?) : sous-titres manuels dans la langue de la vidéo, sinon automatiques (« fr-FR » de la vidéo = clé « fr »)."""
    manual, auto = info.get("subtitles") or {}, info.get("automatic_captions") or {}
    want = (info.get("language") or "").lower()
    if not want:   # langue non déclarée : l'original, jamais une traduction automatique
        orig = [k for k in auto if k.lower().endswith("-orig")]
        want = orig[0].lower() if orig else next(iter(manual)).lower() if len(manual) == 1 else "fr"
    for source, by_hand in ((manual, True), (auto, False)):
        keys = sorted(source, key=lambda k: (k.lower() != want, not k.lower().endswith("-orig"), len(k)))
        for k in keys:
            if k.lower().split("-")[0] == want.split("-")[0]:
                return k, by_hand
    return want, False


def cmd_video(url, area):
    """Vidéo YouTube lue par yt-dlp : métadonnées, description et sous-titres (manuels, sinon automatiques)."""
    url = canonical(url)
    if url in known_urls():
        print(f"= {url} (déjà connue)")
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        base = ["yt-dlp", "--no-update", "--skip-download", "-o", f"{tmp}/v"]
        meta = subprocess.run(base + ["--dump-single-json", url], capture_output=True, text=True)
        if meta.returncode:
            print("yt-dlp ne lit pas la vidéo :", meta.stderr.strip()[-300:])
            return 1
        info = json.loads(meta.stdout)
        lang, manual = pick_subtitles(info)
        subs = subprocess.run(base + ["--write-subs" if manual else "--write-auto-subs", "--sub-langs", lang,
                                      "--sub-format", "json3", url], capture_output=True, text=True)
        files = list(Path(tmp).glob("v.*.json3"))
        if not files:
            # Rien n'est écrit : le refus est souvent passager, et une note sans transcription bloquerait la reprise.
            print("pas de sous-titres pour la langue", lang, ": rien n'est écrit, passer par la page.", subs.stderr.strip()[-200:])
            return 1
        transcript = transcript_from_json3(json.loads(files[0].read_text(encoding="utf-8")))
    desc = (info.get("description") or "").strip()
    body = (f"## Description\n\n{desc}\n\n" if desc else "") + "## Transcription\n\n" + (transcript or "_(pas de transcription disponible)_")
    text = normalize(body)
    d = info.get("upload_date") or ""
    item = {"kind": "video", "url": url, "title": info.get("title"), "author": info.get("uploader") or info.get("channel"),
            "date": f"{d[:4]}-{d[4:6]}-{d[6:]}" if d else "", "status": 200, "complete": bool(transcript), "text": text,
            "length": js_length(text), "area": area, "duration": f"{round((info.get('duration') or 0) / 60)} min",
            "lang": lang + ("" if manual else " (auto)")}
    with tempfile.TemporaryDirectory() as tmp:
        lot = Path(tmp) / "lot.json"
        lot.write_text(json.dumps([item], ensure_ascii=False), encoding="utf-8")
        cmd_write(str(lot), False)
    return 0


def bookmarks_folder():
    """Nom du dossier de favoris à lire, d'après `areas/MyMain/docs/settings.md` (« Dossier de favoris : `nom` »)."""
    m = re.search(r"Dossier de favoris[^`\n]*`([^`]+)`", (ROOT / "areas" / "MyMain" / "docs" / "settings.md").read_text(encoding="utf-8"))
    if not m:
        raise SystemExit("settings.md : ligne « Dossier de favoris : `nom` » absente")
    return m.group(1)


def folder_links(path, name):
    """Liens du seul dossier `name` d'un fichier de favoris Chrome (sous-dossiers compris) ; None si le dossier n'existe pas. Rien d'autre n'est gardé ni affiché."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    found, folders = [], []

    def links(node):
        for c in node.get("children", []):
            if c.get("type") == "url":
                yield c
            else:
                yield from links(c)

    def walk(node):
        if node.get("type") == "folder" and node.get("name") == name:
            folders.append(name)
            found.extend(links(node))
        else:
            for c in node.get("children", []):
                walk(c)

    for root in data.get("roots", {}).values():
        if isinstance(root, dict):
            walk(root)
    if not folders:
        return None
    out = []
    for b in found:
        if not b.get("url", "").startswith(("http://", "https://")):
            continue
        added = ""
        if str(b.get("date_added", "")).isdigit():
            ts = int(b["date_added"]) / 1_000_000 - 11644473600   # microsecondes depuis 1601
            added = datetime.fromtimestamp(ts, ZoneInfo("Europe/Paris")).strftime("%Y-%m-%d")
        out.append({"url": b["url"], "title": b.get("name", ""), "saved": added})
    return out


def cmd_bookmarks(args):
    name = bookmarks_folder()
    if "--file" in args:
        files = [args[args.index("--file") + 1]]
    else:
        base = Path.home() / "Library/Application Support/Google/Chrome"
        # Chrome garde à part les favoris du compte Google (synchronisés, donc ceux du téléphone) : AccountBookmarks.
        files = [str(f) for n in ("Bookmarks", "AccountBookmarks") for f in sorted(base.glob(f"*/{n}"))]
        if not files:
            raise SystemExit("aucun favori Chrome sur cette machine : à lancer sur l'ordinateur de l'utilisateur, pas dans le cloud")
    known, added, seen, exists = known_urls(), 0, 0, False
    for f in map(Path, files):   # Chrome écrit aussi une version chiffrée : si elle est bien plus récente, le fichier lisible est abandonné
        crypted = f.with_name(f"Encrypted{f.name}2")
        if crypted.exists() and crypted.stat().st_mtime - f.stat().st_mtime > 86400:
            print(f"! {f.parent.name}/{f.name} n'est plus tenu à jour par Chrome (version chiffrée plus récente) : des favoris peuvent manquer")
    INBOX.mkdir(parents=True, exist_ok=True)
    for f in files:
        try:
            links = folder_links(f, name)
        except (OSError, ValueError, AttributeError) as e:
            print(f"! favoris illisibles, passés : {Path(f).parent.name}/{Path(f).name} ({e})")
            continue
        exists = exists or links is not None
        for link in links or []:
            seen += 1
            try:
                url = canonical(link["url"])
            except ValueError as e:
                print(f"! favori illisible, passé : {link['title']!r} ({e})")
                continue
            target = INBOX / f"{slugify(url, 60)}-{hashlib.sha1(url.encode()).hexdigest()[:8]}.json"
            if url in known or target.exists():
                continue
            target.write_text(json.dumps(link, ensure_ascii=False), encoding="utf-8")
            added += 1
    if not exists:
        print(f"dossier « {name} » introuvable dans les favoris Chrome lus ({len(files)} fichier(s)) : à créer par l'utilisateur")
        return
    print(f"dossier « {name} » : {seen} lien(s), {added} nouveau(x) dans la file")


def browser_bundle():
    """Script du navigateur, précédé de Readability (Mozilla, `vendor/`) pour lire le texte principal d'une page."""
    here = Path(__file__).parent
    return ((here / "vendor" / "Readability.js").read_text(encoding="utf-8")
            + "\nwindow.Readability = Readability;\n"
            + (here / "collect-browser.js").read_text(encoding="utf-8")).encode()


def local_copy(url):
    """(statut, type, octets) d'une page publique lue par curl, prête à être ouverte dans Chrome depuis le récepteur.
    Pour les sites dont la politique de sécurité (CSP) interdit à leur page de parler au récepteur.
    Scripts retirés, adresse réelle notée dans `src-url`. Ni cookies ni connexion : page publique seulement."""
    if urlsplit(url).scheme not in ("http", "https"):
        raise ValueError(f"adresse invalide : {url!r}")
    with tempfile.TemporaryDirectory() as tmp:
        body = Path(tmp) / "page"
        got = subprocess.run(["curl", "-sSL", "--compressed", "--max-time", "30", "--max-filesize", "10000000",
                              "--proto", "=http,https", "--proto-redir", "=http,https",
                              "-A", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36",
                              "-o", str(body), "-w", "%{http_code}\n%{url_effective}\n%{content_type}", "--", url], capture_output=True, text=True)
        if got.returncode:
            raise OSError(got.stderr.strip()[-200:])
        status, final, ctype = got.stdout.split("\n", 2)
        data = body.read_bytes()
    if "html" not in ctype.lower():
        raise ValueError(f"pas une page web : {ctype}")
    if "charset=" not in ctype.lower():   # sinon Chrome devine, et les accents cassent
        said = re.search(rb"<meta[^>]+charset=[\"']?([\w-]+)", data[:4096], re.I)
        try:
            data.decode("utf-8")
            guess = "utf-8"
        except UnicodeDecodeError:
            guess = said.group(1).decode() if said else "windows-1252"
        ctype = f"text/html; charset={guess}"
    data = re.sub(rb"<script\b(?![^>]*ld\+json).*?</script[^>]*>", b"", data, flags=re.S | re.I)
    where = html.escape(final, quote=True).encode()
    head = b'<meta name="src-url" content="' + where + b'"><base href="' + where + b'">'
    doctype = re.match(rb"\s*<!doctype[^>]*>", data, re.I)   # tout au début : la page ne peut pas poser les siennes avant
    at = doctype.end() if doctype else 0
    return int(status), ctype, data[:at] + head + data[at:]


def make_handler(out_dir, key):
    """GET /<clé>/collect-browser.js, /<clé>/known, /<clé>/page?url=… (copie locale) ; POST /<clé>/<nom> écrit <nom>.json dans out_dir.
    La clé, tirée à chaque lancement, empêche un autre site ouvert dans le navigateur de lire le registre ou de déposer un lot."""
    out_dir = Path(out_dir)

    class Handler(http.server.BaseHTTPRequestHandler):
        def _cors(self):
            for k, v in (("Access-Control-Allow-Origin", "*"), ("Access-Control-Allow-Headers", "*"), ("Access-Control-Allow-Methods", "GET, POST")):
                self.send_header(k, v)

        def do_OPTIONS(self):
            self.send_response(204)
            self._cors()
            self.end_headers()

        def _name(self):
            """Nom demandé si la clé est bonne ; sinon répond 403 et renvoie None."""
            parts = self.path.split("?")[0].strip("/").split("/")
            if len(parts) == 2 and secrets.compare_digest(parts[0].encode(), key.encode()):
                return parts[1]
            self.send_response(403)
            self.end_headers()
            return None

        def do_GET(self):
            name = self._name()
            if name is None:
                return
            status, headers = 200, []
            if name == "page":
                try:
                    status, ctype, body = local_copy(parse_qs(urlsplit(self.path).query).get("url", [""])[0])
                except (OSError, ValueError) as e:
                    status, ctype, body = 502, "text/plain; charset=utf-8", str(e).encode()
                # Aucun script de la copie ne s'exécute, pas même servi d'ici ('unsafe-eval' ne sert qu'à Claude) ;
                # rien n'est chargé du dehors ; la clé ne fuit pas par le référent.
                headers = [("Content-Type", ctype), ("Referrer-Policy", "no-referrer"), ("X-Content-Type-Options", "nosniff"),
                           ("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-eval'; connect-src 'self'; form-action 'none'")]
            else:
                body = ",".join(sorted(known_urls())).encode() if name == "known" else browser_bundle()
            self.send_response(status)
            for k, v in headers:
                self.send_header(k, v)
            self._cors()
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            name = self._name()
            if name is None:
                return
            name = slugify(name, 60)
            data = self.rfile.read(int(self.headers["Content-Length"]))
            target, n = out_dir / f"{name}.json", 2
            while target.exists():   # jamais d'écrasement : lot-1, lot-1-2, lot-1-3…
                target, n = out_dir / f"{name}-{n}.json", n + 1
            target.write_bytes(data)
            self.send_response(200)
            self._cors()
            self.end_headers()
            self.wfile.write(f"ok {len(data)} {target.name}".encode())

        def log_message(self, *a):
            pass
    return Handler


def cmd_serve(args):
    out = Path(args[0])
    out.mkdir(parents=True, exist_ok=True)
    port = int(args[1]) if len(args) > 1 else 8765
    key = secrets.token_urlsafe(16)
    print(f"récepteur sur http://127.0.0.1:{port}/{key}, lots dans {out} (Ctrl+C pour arrêter)", flush=True)
    http.server.ThreadingHTTPServer(("127.0.0.1", port), make_handler(out, key)).serve_forever()


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    cmd, args = argv[0], argv[1:]
    if cmd == "known":
        print(",".join(sorted(known_urls())))
    elif cmd == "check":
        url = canonical(args[0])
        note = find_note(url)
        inreg = [l for l in registre() if l[0] == url]
        print(("connue" if url in known_urls() else "nouvelle") + f" : {url}" + (f" → {note.relative_to(ROOT)}" if note else "") + (" (registre)" if inreg else ""))
    elif cmd == "write":
        cmd_write(args[0], "--dry-run" in args)
    elif cmd == "drop":
        cmd_drop(args[0], " ".join(args[1:]))
    elif cmd == "serve":
        cmd_serve(args)
    elif cmd == "bookmarks":
        cmd_bookmarks(args)
    elif cmd == "video":
        return cmd_video(args[0], args[1])
    elif cmd == "inbox":
        cmd_inbox()
    elif cmd == "last":
        cmd_last()
    elif cmd == "register":
        cmd_register()
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
