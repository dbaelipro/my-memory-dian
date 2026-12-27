#!/usr/bin/env python3
"""Usage : python3 _memory_engine/bin/test_collect.py — vérifie, sur une copie temporaire du dépôt, les garanties de collect.py :
adresses ramenées à une seule forme, doublons refusés, file qui se vide sans rien perdre, adresse de la note ouvrable,
favoris, récepteur local, accord entre le navigateur et le script (demande node)."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEXT = ("Un texte de test assez long pour être une note, avec plusieurs mots. " * 3).strip()


AUTRE = "Rien à voir : cuisine, tomates, basilic, huile, fromage, pâtes fraîches, vinaigre balsamique."


def tree(html_text):
    """Petit arbre DOM en JSON, de quoi essayer mdNode sans navigateur."""
    root = {"t": "DIV", "a": {}, "c": []}
    stack = [root]

    class P(HTMLParser):
        def handle_starttag(self, tag, attrs):
            node = {"t": tag.upper(), "a": dict(attrs), "c": []}
            stack[-1]["c"].append(node)
            if tag not in ("br", "img", "hr"):
                stack.append(node)

        def handle_endtag(self, tag):
            stack.pop()

        def handle_data(self, data):
            stack[-1]["c"].append(data)
    P().feed(html_text)
    return root


MINI_DOM = """
const wrapNode = d => { if (typeof d === 'string') return {nodeType: 3, textContent: d};
  const childNodes = d.c.map(wrapNode), children = childNodes.filter(n => n.nodeType === 1);
  const all = s => children.flatMap(c => [...(s.split(',').includes(c.tagName.toLowerCase()) ? [c] : []), ...c.querySelectorAll(s)]);
  return {nodeType: 1, tagName: d.t, childNodes, children, getAttribute: k => d.a[k] ?? null, querySelectorAll: all, querySelector: s => all(s)[0] || null,
    textContent: childNodes.map(n => n.textContent).join('')}; };
"""


def run(copy, *args):
    out = subprocess.run([sys.executable, "-I", str(copy / "_memory_engine/bin/collect.py"), *args],
                         capture_output=True, text=True)
    return out.stdout + out.stderr


def item(url, **extra):
    base = {"kind": "web", "url": url, "title": "Page de test", "author": "A", "date": "2026-01-01", "status": 200,
            "complete": True, "text": TEXT, "length": len(TEXT), "area": "Autres"}
    base.update(extra)
    return base


def write(copy, tmp, *items):
    lot = Path(tmp) / "lot.json"
    lot.write_text(json.dumps(list(items)), encoding="utf-8")
    return run(copy, "write", str(lot))


def queue(copy, url, name):
    d = copy / "sources/web/inbox"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{name}.json").write_text(json.dumps({"url": url, "title": "t"}), encoding="utf-8")


def main():
    checks = []

    def check(name, ok):
        checks.append(ok)
        print(("ok   " if ok else "ÉCHEC ") + name)

    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "repo"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git"))
        inbox = copy / "sources/web/inbox"
        notes = lambda: sorted((copy / "sources/web/Autres").glob("*.md")) if (copy / "sources/web/Autres").exists() else []

        # 1. Adresses : une page, une seule forme canonique
        same = ["https://www.youtube.com/watch?v=abcDEF12345", "https://youtu.be/abcDEF12345",
                "https://www.youtube.com/shorts/abcDEF12345", "https://m.youtube.com/live/abcDEF12345?feature=share",
                "https://www.youtube.com/watch?v=abcDEF12345&t=30s&list=PLxyz"]
        got = {run(copy, "check", u).split(" : ", 1)[1].strip() for u in same}
        check("YouTube : watch, youtu.be, shorts, live, t= → une seule adresse", len(got) == 1)
        a = run(copy, "check", "https://exemple.org/p?id=3&reference=x&sourceid=y&utm_source=z").split(" : ", 1)[1].strip()
        check("reference= et sourceid= ne changent pas l'adresse", a == "https://exemple.org/p?id=3")

        # 2. Une note, plusieurs adresses ; l'adresse de la note s'ouvre telle que donnée
        origin = "http://www.exemple.org:8080/Article/?utm_source=x"
        first = write(copy, tmp, item("https://exemple.org/article", origin=origin))
        n = notes()
        check("une note écrite", len(n) == 1)
        check("write demande à quel projet la note sert", "sert à <projet>" in first)
        check("la note garde l'adresse d'origine", n and f"url: {origin}" in n[0].read_text(encoding="utf-8"))
        write(copy, tmp, item("https://exemple.org/article"))
        write(copy, tmp, item(origin))
        check("même page sous deux adresses : toujours une seule note", len(notes()) == 1)

        # 3. File de l'extension : un lien déjà connu, ou dont la page déclare une autre adresse, sort de la file
        queue(copy, "https://exemple.org/article", "a")
        queue(copy, origin, "b")
        run(copy, "inbox")
        check("liens connus retirés de la file (sans lot)", not list(inbox.glob("*.json")))
        queue(copy, "https://autre.org/redirige", "c")
        write(copy, tmp, item("https://vrai.org/page", origin="https://autre.org/redirige", title="Autre"))
        check("lien dont la page déclare une autre adresse : sorti de la file", not list(inbox.glob("*.json")))
        check("deux notes en tout", len(notes()) == 2)
        check("registre : adresse déclarée et adresse d'origine connues",
              run(copy, "check", "https://autre.org/redirige").startswith("connue")
              and run(copy, "check", "https://vrai.org/page").startswith("connue"))

        # 5. Substack : article payant entier (même court) gardé, aperçu tronqué refusé
        js = (ROOT / "_memory_engine/bin/collect-browser.js").read_text(encoding="utf-8")
        fn = re.search(r"const substackComplete = .*", js).group(0)
        probe = fn + """
        const full = '<div class="paywall">x</div><p>' + 'mot '.repeat(300) + '</p>';
        const cut = '<p>' + 'a'.repeat(300) + '</p>';
        console.log(JSON.stringify([substackComplete('only_paid', full, 300), substackComplete('only_paid', cut, 300),
          substackComplete('everyone', cut, 300), substackComplete('only_paid', full, 0)]));"""
        out = subprocess.run(["node", "-e", probe], capture_output=True, text=True).stdout.strip()
        check("Substack : payant court entier gardé, aperçu refusé, gratuit gardé, mots inconnus refusé",
              out == "[true,false,true,false]")

        # 6. Transcription YouTube (yt-dlp json3) : repère par minute, texte intact
        sys.path.insert(0, str(copy / "_memory_engine/bin"))
        import collect as c
        ev = [{"tStartMs": 1000, "segs": [{"utf8": "Bonjour"}, {"utf8": " à tous"}]}, {"tStartMs": 30000, "segs": [{"utf8": "suite"}]},
              {"tStartMs": 61000, "segs": [{"utf8": "minute deux"}]}, {"tStartMs": 62000, "segs": [{"utf8": "\n"}]}]
        got = c.transcript_from_json3({"events": ev})
        check("transcription : un repère [mm:ss] par minute, texte intact",
              got == "[0:01] Bonjour à tous suite\n\n[1:01] minute deux")

        check("sous-titres : « fr-FR » trouve la clé « fr » automatique",
              c.pick_subtitles({"language": "fr-FR", "automatic_captions": {"en": [], "fr": []}}) == ("fr", False)
              and c.pick_subtitles({"language": "en", "subtitles": {"en": []}, "automatic_captions": {"en": []}}) == ("en", True))

        # 7. Favoris : seul le dossier réglé est lu ; le reste des favoris n'entre jamais dans la file
        name = c.bookmarks_folder()
        fake = {"roots": {"bookmark_bar": {"type": "folder", "name": "Barre", "children": [
            {"type": "url", "name": "Secret", "url": "https://prive.example/secret", "date_added": "0"},
            {"type": "folder", "name": name, "children": [
                {"type": "url", "name": "Un", "url": "https://exemple.org/un?utm_source=x", "date_added": "13400000000000000"},
                {"type": "folder", "name": "Sous", "children": [{"type": "url", "name": "Deux", "url": "https://exemple.org/deux"}]},
                {"type": "url", "name": "Interne", "url": "chrome://settings"}]}]},
            "other": {"type": "folder", "name": "Autres", "children": [{"type": "url", "name": "Autre", "url": "https://prive.example/autre"}]}}}
        fb = Path(tmp) / "Bookmarks"
        fb.write_text(json.dumps(fake), encoding="utf-8")
        for f in inbox.glob("*.json"):
            f.unlink()
        out = run(copy, "bookmarks", "--file", str(fb))
        files = [json.loads(f.read_text(encoding="utf-8"))["url"] for f in inbox.glob("*.json")]
        check("favoris : les 2 liens du dossier (sous-dossier compris) entrent dans la file", len(files) == 2 and "2 nouveau" in out)
        check("favoris : le reste des favoris et chrome:// n'entrent pas", not any("prive" in u or "chrome:" in u for u in files))
        run(copy, "bookmarks", "--file", str(fb))
        check("favoris : relancer ne double rien", len(list(inbox.glob("*.json"))) == 2)
        vide = Path(tmp) / "Vide"
        vide.write_text(json.dumps({"roots": {"other": {"type": "folder", "name": "Autres", "children": []}}}), encoding="utf-8")
        check("favoris : dossier absent signalé, pas « 0 lien »", "introuvable" in run(copy, "bookmarks", "--file", str(vide)))
        # Favoris du compte Google (téléphone) : fichier AccountBookmarks, à côté de Bookmarks
        home = Path(tmp) / "home"
        profil = home / "Library/Application Support/Google/Chrome/Profile 1"
        profil.mkdir(parents=True)
        (profil / "Bookmarks").write_text(vide.read_text(encoding="utf-8"), encoding="utf-8")
        (profil / "AccountBookmarks").write_text(json.dumps({"roots": {"synced": {"type": "folder", "name": "Mobile", "children": [
            {"type": "folder", "name": name, "children": [{"type": "url", "name": "Tel", "url": "https://exemple.org/telephone"}]}]}}}), encoding="utf-8")
        out = subprocess.run([sys.executable, "-I", str(copy / "_memory_engine/bin/collect.py"), "bookmarks"],
                             capture_output=True, text=True, env={**os.environ, "HOME": str(home)}).stdout
        check("favoris : ceux du compte (téléphone) sont lus aussi", "1 nouveau" in out)

        # 8. Récepteur local : un lot posté par le navigateur arrive intact sur le disque
        import threading
        import urllib.error
        import urllib.parse
        import urllib.request
        srv = c.http.server.HTTPServer(("127.0.0.1", 0), c.make_handler(Path(tmp), "cle"))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        root = f"http://127.0.0.1:{srv.server_port}"
        base = root + "/cle"
        payload = json.dumps([item("https://exemple.org/recu", title="é à ü")], ensure_ascii=False).encode()
        urllib.request.urlopen(urllib.request.Request(base + "/lot-1", data=payload, method="POST"))
        check("récepteur : le lot posté est écrit octet pour octet", (Path(tmp) / "lot-1.json").read_bytes() == payload)
        urllib.request.urlopen(urllib.request.Request(base + "/lot-1", data=b"[]", method="POST"))
        check("récepteur : un second lot du même nom n'écrase pas le premier", (Path(tmp) / "lot-1.json").read_bytes() == payload and (Path(tmp) / "lot-1-2.json").exists())
        check("récepteur : sert le script du navigateur", all(w in urllib.request.urlopen(base + "/collect-browser.js").read() for w in (b"substackComplete", b"window.Readability = Readability")))
        codes = []
        for req in (root + "/known", root + "/faux/known", urllib.request.Request(root + "/faux/intrus", data=b"x", method="POST")):
            try:
                codes.append(urllib.request.urlopen(req).status)
            except urllib.error.HTTPError as e:
                codes.append(e.code)
        check("récepteur : sans la clé, ni lecture ni dépôt", codes == [403] * 3 and not (Path(tmp) / "intrus.json").exists())
        # Copie locale d'une page dont la CSP bloque le récepteur : scripts retirés, adresse réelle notée, rien ne sort
        class Site(c.http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(404 if "perdue" in self.path else 200)
                self.send_header("Content-Type", "text/html")
                self.send_header("Content-Security-Policy", "default-src 'none'")
                self.end_headers()
                self.wfile.write("<!doctype html><!-- <head> --><html><head><title>é</title></head><body><script>mal()</script><p>Été</p></body></html>".encode())

            def log_message(self, *a):
                pass
        site = c.http.server.HTTPServer(("127.0.0.1", 0), Site)
        threading.Thread(target=site.serve_forever, daemon=True).start()
        os.environ["no_proxy"] = "127.0.0.1"
        addr = f"http://127.0.0.1:{site.server_port}/"
        r = urllib.request.urlopen(base + "/page?url=" + urllib.parse.quote(addr + "a?x=1&y=2", safe=""))
        got = r.read().decode()
        check("copie locale : texte gardé, scripts retirés, adresse réelle notée",
              "Été" in got and "utf-8" in r.headers["Content-Type"] and "mal()" not in got and f'content="{addr}a?x=1&amp;y=2"' in got)
        check("copie locale : rien ne sort (CSP, référent)", "default-src 'none'" in r.headers["Content-Security-Policy"] and r.headers["Referrer-Policy"] == "no-referrer")
        codes = []
        for u in (addr + "perdue", "file:///etc/hosts"):
            try:
                codes.append(urllib.request.urlopen(base + "/page?url=" + urllib.parse.quote(u, safe="")).status)
            except urllib.error.HTTPError as e:
                codes.append(e.code)
        check("copie locale : erreur du site transmise, fichier local refusé", codes == [404, 502])
        site.shutdown()
        srv.shutdown()

        # 4. Texte recopié de travers : lot refusé
        bad = item("https://exemple.org/autre", length=len(TEXT) - 1)
        check("longueur fautive : lot refusé", "LOT REFUSÉ" in write(copy, tmp, bad))

        # 9. Rien ne se perd en silence
        for f in inbox.glob("*.json"):
            f.unlink()
        write(copy, tmp, item("https://blog.example/a", title="Premier"))
        queue(copy, "https://blog.example/b", "conflit")
        out = write(copy, tmp, item("https://blog.example/a", title="Second", origin="https://blog.example/b", text=AUTRE, length=len(AUTRE)))
        check("adresse déclarée fausse (autre texte) : signalée et gardée dans la file", out.startswith("!") and (inbox / "conflit.json").exists())
        queue(copy, "https://blog.example/lente", "vide")
        out = write(copy, tmp, item("https://blog.example/lente", text="", length=0))
        check("page vide : ni écrite ni ignorée, reste dans la file", "page vide" in out and (inbox / "vide.json").exists())
        check("page en erreur : refusée", "statut 404" in write(copy, tmp, item("https://blog.example/404", status=404)))
        before = len(notes())
        outs = [write(copy, tmp, item("https://blog.example/ok"), {**item("https://blog.example/ko"), **bad})
                for bad in ({"area": "Inconnue"}, {"area": "../sources"}, {"date": "2026/01/05"}, {"url": "https://[bad"}, {"url": "https://blog.example/ok"})]
        check("lot fautif (area, date, adresse, doublon) : refusé en entier", all("LOT REFUSÉ" in o and "Traceback" not in o for o in outs) and len(notes()) == before)
        (Path(tmp) / "casse.json").write_text("{", encoding="utf-8")
        (inbox / "casse.json").write_text("{", encoding="utf-8")
        outs = [run(copy, "write", str(Path(tmp) / "casse.json")), run(copy, "bookmarks", "--file", str(Path(tmp) / "casse.json")), run(copy, "inbox")]
        check("fichiers abîmés : signalés, sans arrêt brutal", all("illisible" in o and "Traceback" not in o for o in outs))

        # 10. Suppression par n'importe laquelle des adresses d'une source
        write(copy, tmp, item("https://blog.example/canon", title="Alias", origin="https://blog.example/autre-adresse"))
        out = run(copy, "drop", "https://blog.example/canon")
        check("drop retrouve la note par son autre adresse", "supprimée" in out)

        # 11. Le navigateur et le script normalisent pareil (adresses et textes, code compris)
        urls = ["https://www.Exemple.org/a/?utm_source=x&id=2#titre", "https://app.example/#/a", "https://youtu.be/abcDEF12345?si=z", "https://exemple.org/p?ref=1&q=a b"]
        texts = ["a\u00a0 b \n\n\n\n c", "avant\n\n```\nif x:\n    y  = 1\n\n\n\nz\n```\n\n  après ", "```\n\tseul\n```", "é 🎉\r\nfin "]
        probe = ("globalThis.window = {}; globalThis.localStorage = {setItem() {}}; const S = eval(require('fs').readFileSync(process.argv[1], 'utf8'));"
                 "const [u, t] = JSON.parse(process.argv[2]); console.log(JSON.stringify([u.map(S.canonical), t.map(S.norm)]));")
        res = subprocess.run(["node", "-e", probe, str(copy / "_memory_engine/bin/collect-browser.js"), json.dumps([urls, texts])], capture_output=True, text=True)
        js = json.loads(res.stdout or "[[], []]")
        check("navigateur et script : mêmes adresses", js[0] == [c.canonical(u) for u in urls])
        check("navigateur et script : mêmes textes", js[1] == [c.normalize(t) for t in texts])
        check("l'indentation du code est gardée", "    y  = 1" in js[1][1])

        # 11 bis. HTML → Markdown : rien de ce qui se lit ne disparaît
        page = ("<figure><pre>npm i\n  x</pre></figure><figure><table><tr><th>A</th><th>B</th></tr><tr><td>1</td><td>2</td></tr></table><figcaption>Prix</figcaption></figure>"
                "<figure><blockquote><p>Cité</p></blockquote></figure><ol><li>Lancer :<pre>def f():\n    return 1</pre></li><li>Puis<ul><li>sous A</li><li>sous B</li></ul></li></ol>"
                "<pre>ligne1<br>ligne2</pre><dl><dt>Terme</dt><dd>Sens</dd></dl><div>un</div><div>deux</div><p>Voir <a href='https://y.example/watch?v=1&utm_source=z'>ici</a>.</p>")
        probe = ("globalThis.window = {}; globalThis.localStorage = {setItem() {}};" + MINI_DOM +
                 "const S = eval(require('fs').readFileSync(process.argv[1], 'utf8')); console.log(JSON.stringify(S.norm(S.mdNode(wrapNode(JSON.parse(process.argv[2]))))));")
        res = subprocess.run(["node", "-e", probe, str(copy / "_memory_engine/bin/collect-browser.js"), json.dumps(tree(page))], capture_output=True, text=True)
        md = json.loads(res.stdout or '""')
        wanted = ["```\nnpm i\n  x\n```", "| A | B |\n|---|---|\n| 1 | 2 |", "_Prix_", "> Cité", "def f():\n    return 1", "- sous A\n- sous B",
                  "ligne1\nligne2", "**Terme**\n\nSens", "un\n\ndeux", "[ici](https://y.example/watch?v=1)"]
        lost = [w for w in wanted if w not in md]
        check("page → note : code, tableau, citation, listes, définitions et liens gardés" + (f" (manque {lost} dans {md!r}{res.stderr[-300:]})" if lost else ""), not lost)

        # 11 ter. Lien court : reconnu et sorti de la file une fois la page écrite
        for f in inbox.glob("*.json"):
            f.unlink()
        queue(copy, "https://court.example/abc", "court")
        shown = run(copy, "inbox")
        write(copy, tmp, item("https://cible.example/article", origin="https://cible.example/article", asked="https://court.example/abc"))
        check("lien court : affiché tel quel, puis sorti de la file", "https://court.example/abc" in shown and not list(inbox.glob("*.json")))
        (inbox / "date.json").write_text(json.dumps({"url": "https://date.example/a", "title": "t", "saved": "2026-11-30"}), encoding="utf-8")
        write(copy, tmp, item("https://date.example/a", title="Date ajout", date=""))
        dated = [n.name for n in notes() if "saved: 2026-11-30" in n.read_text(encoding="utf-8")]
        check("date d'ajout du favori : gardée dans la note", dated == ["2026-11-30-date-ajout.md"])
        check("vidéo sans langue déclarée : l'original, pas une traduction",
              c.pick_subtitles({"automatic_captions": {"en": [], "fr": [], "en-orig": []}}) == ("en-orig", False)
              and c.pick_subtitles({"subtitles": {"en": []}, "automatic_captions": {"en": [], "fr": []}}) == ("en", True))

        # 12. Vidéo sans sous-titres (refus passager) : rien n'est écrit, la reprise reste possible
        faux = Path(tmp) / "bin"
        faux.mkdir()
        (faux / "yt-dlp").write_text("#!/bin/sh\ncase \"$*\" in *dump-single-json*) echo '{\"title\": \"V\", \"language\": \"fr\"}';; *) echo 'HTTP Error 429' >&2;; esac\n", encoding="utf-8")
        (faux / "yt-dlp").chmod(0o755)
        video = subprocess.run([sys.executable, "-I", str(copy / "_memory_engine/bin/collect.py"), "video", "https://youtu.be/zzzDEF12345", "Autres"],
                               capture_output=True, text=True, env={**os.environ, "PATH": f"{faux}:{os.environ['PATH']}"})
        check("vidéo sans sous-titres : rien d'écrit, reprise possible", video.returncode == 1 and run(copy, "check", "https://youtu.be/zzzDEF12345").startswith("nouvelle"))

    ko = checks.count(False)
    print(f"{len(checks) - ko}/{len(checks)} contrôles réussis")
    return 1 if ko else 0


if __name__ == "__main__":
    sys.exit(main())
