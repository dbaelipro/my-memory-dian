// Relève des sources web (vidéos YouTube, articles Substack, pages web), à exécuter par Claude dans Chrome.
//
// Usage : exécuter ce fichier ENTIER dans un onglet ouvert sur le site voulu (javascript_tool), puis
// appeler les fonctions une par une (chaque appel sous 40 secondes ; une valeur renvoyée est coupée
// vers 1 000 caractères : afficher le lot avec SRC.show() et le lire avec get_page_text).
//
//   SRC.setKnown("url1,url2,…")      adresses déjà vues (python3 _memory_engine/bin/collect.py known)
//
//   Substack — onglet sur https://substack.com/inbox/saved (liste « Enregistré », API du lecteur) :
//   await SRC.substackQueue()        articles enregistrés et pas encore vus : [{n, url, title, saved, paid}]
//   await SRC.substackFetch(0, 5)    contenu des articles n° 0 à 4 de la file (texte en Markdown) → lot
//
//   YouTube — onglet sur la page de la liste de lecture de l'utilisateur (nom dans settings.md) :
//   await SRC.youtubeQueue()         vidéos de la liste pas encore vues : [{n, url, title, channel}]
//   puis, pour chaque vidéo, naviguer (navigate) vers son URL et, sur la page de la vidéo :
//   await SRC.youtubeVideo()         ouvre la transcription, relève titre, chaîne, description, texte → lot
//   (le lot s'accumule dans sessionStorage : il survit à la navigation entre vidéos de youtube.com)
//
//   Page web quelconque — onglet sur la page :
//   await SRC.page()                 titre, auteur, date, texte principal de la page ouverte → lot
//                                    (Readability s'il est chargé, comme le fait `collect.py serve` ; sinon un repli plus bruité)
//
//   SRC.show()                       affiche le lot en JSON dans la page (lire avec get_page_text)
//   SRC.reset()                      vide le lot
//
// Après une navigation (navigate vers une autre page du même site), le script n'est plus en mémoire :
// `eval(localStorage.SRC_CODE); SRC.setKnown(...)` le recharge sans le recoller en entier, mais sans Readability :
// pour une page web, recharger plutôt par le récepteur (`collect.py serve`).
//
// Lecture seule : rien n'est modifié sur les sites (Substack : l'article reste enregistré ; YouTube : la
// vidéo reste dans la liste). Le lot est complété par Claude (champ `area`) puis passé à collect.py.
(() => {
  const main = () => {
  const KEY = 'SRC_LOT';
  // À l'identique de norm() dans collect.py : espaces normalisés, sauf dans les blocs de code (l'indentation compte).
  const norm = s => (s || '').replace(/\r\n?/g, '\n').split(/(^```\n[\s\S]*?\n```$)/m).map((part, i) => i % 2 ? part
    : part.replace(/[\u00a0\u202f\u2007\t ]+/g, ' ').replace(/ *\n */g, '\n').replace(/\n{3,}/g, '\n\n')).join('').replace(/^[ \n]+|[ \n]+$/g, '');
  const TRACKING = /^(utm_.*|mc_.*|fbclid|gclid|igshid)$/i;
  // Lien d'un texte : on ne retire que les paramètres de suivi (watch?v=… doit rester ouvrable).
  const cleanLink = h => {
    try { const x = new URL(h); [...x.searchParams.keys()].forEach(k => TRACKING.test(k) && x.searchParams.delete(k)); return x.href.replace(/\)/g, '%29'); } catch (e) { return h; }
  };
  // Adresse canonique, à l'identique de canonical() dans collect.py.
  const canonical = u => {
    const x = new URL(u);
    let host = x.hostname.toLowerCase().replace(/^(www|m)\./, '');
    if (host === 'youtu.be') return 'https://www.youtube.com/watch?v=' + x.pathname.slice(1);
    if (host === 'youtube.com' || host === 'youtube-nocookie.com') {
      const m = x.pathname.match(/^\/(?:shorts|live|embed|v)\/([\w-]{6,})/);
      const v = m ? m[1] : x.searchParams.get('v');
      if (v) return 'https://www.youtube.com/watch?v=' + v;
    }
    const keep = [...x.searchParams].filter(([k]) => !/^(utm_.*|mc_.*|fbclid|gclid|igshid|si|feature|ref|reference|referrer|source|sourceid|r|triedRedirect|publication_id|post_id|isFreemail|token|showWelcomeOnShare)$/i.test(k));
    const q = keep.length ? '?' + keep.map(([k, v]) => k + '=' + v).join('&') : '';
    const route = /^#[!/]/.test(x.hash) ? x.hash : '';   // « #/page » est une autre page, « #titre » non
    return 'https://' + host + x.pathname.replace(/\/+$/, '') + q + route;
  };
  // Article entier ? Un aperçu payant fait ~1 caractère par mot, un texte entier ~6 : test sur le rapport, pas sur un marqueur (le bloc « paywall » reste dans un article lu en entier) ni sur une longueur.
  const substackComplete = (audience, html, words) => audience === 'everyone' || (words > 0 && (html || '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim().length >= 3 * words);
  let known = new Set();
  let queue = [];
  const load = () => { try { return JSON.parse(sessionStorage.getItem(KEY) || '[]'); } catch (e) { return []; } };
  const save = lot => sessionStorage.setItem(KEY, JSON.stringify(lot));
  const add = item => {
    const lot = load().filter(i => i.url !== item.url);
    item.text = norm(item.text);
    item.length = item.text.length;
    lot.push(item);
    save(lot);
    return { url: item.url, title: item.title, complete: item.complete, length: item.length, lot: lot.length };
  };
  const sleep = ms => new Promise(r => setTimeout(r, ms));

  // Entoure de marques en gardant les espaces de bord à l'extérieur (« *a* », pas « *a *b »).
  const wrap = (mark, s) => { const t = s.trim(); return /\n/.test(t) ? s : t ? (/^\s/.test(s) ? ' ' : '') + mark + t + mark + (/\s$/.test(s) ? ' ' : '') : s; };
  // HTML d'un article → Markdown léger (titres, paragraphes, listes, liens, citations, code).
  const UNWANTED = 'script,style,svg,button,form,noscript,.subscription-widget-wrap,.share-dialog,.captioned-button-wrap,.button-wrapper';
  const md = html => {
    const doc = new DOMParser().parseFromString(html, 'text/html');
    doc.querySelectorAll(UNWANTED).forEach(e => e.remove());
    return mdNode(doc.body);
  };
  // Même conversion depuis un nœud du DOM (sans analyser de HTML : les sites à Trusted Types l'interdisent).
  const mdNode = root => {
    // Texte d'un bloc de code, tel qu'affiché : <br> et <div> y font des lignes.
    const code = n => n.nodeType === 3 ? n.textContent : n.nodeType !== 1 ? '' : n.tagName === 'BR' ? '\n'
      : [...n.childNodes].map(code).join('') + (n.tagName === 'DIV' ? '\n' : '');
    const walk = (n, ctx = {}) => {
      if (n.nodeType === 3) return n.textContent.replace(/\s+/g, ' ');
      if (n.nodeType !== 1) return '';
      const kids = () => [...n.childNodes].map(c => walk(c, ctx)).join('');
      switch (n.tagName.toLowerCase()) {
        case 'h1': case 'h2': case 'h3': case 'h4': case 'h5': case 'h6':
          return '\n\n' + '#'.repeat(Math.min(6, +n.tagName[1] + 1)) + ' ' + kids().trim() + '\n\n';
        case 'p': return '\n\n' + kids().trim() + '\n\n';
        case 'br': return '\n';
        case 'hr': return '\n\n---\n\n';
        case 'strong': case 'b': return wrap('**', kids());
        case 'em': case 'i': return wrap('*', kids());
        case 'a': { const t = kids().trim().replace(/\s*\n\s*/g, ' '); const h = n.getAttribute('href') || ''; return t && /^https?:/.test(h) ? `[${t}](${cleanLink(h)})` : t; }
        case 'ul': case 'ol': { let i = 0; return '\n\n' + [...n.children].map(li => (n.tagName === 'OL' ? ++i + '. ' : '- ') + (() => { const t = walk(li, ctx).trim(); return li.querySelector && li.querySelector('pre,ul,ol,table,blockquote') ? t : t.replace(/\n+/g, ' '); })()).join('\n') + '\n\n'; }
        case 'blockquote': return '\n\n' + kids().trim().split('\n').map(l => '> ' + l).join('\n') + '\n\n';
        case 'pre': return '\n\n```\n' + code(n).replace(/^\s*\n|\s+$/g, '') + '\n```\n\n';
        case 'table': {
          const rows = [...n.querySelectorAll('tr')].map(r => [...r.children].map(c => walk(c, ctx).trim()));
          if (n.querySelector('table,pre,h1,h2,h3') || rows.length < 2 || rows.some(r => r.some(c => c.length > 400))) return kids();   // tableau de mise en page
          const line = r => '| ' + r.map(c => c.replace(/\s*\n\s*/g, ' ').replace(/\|/g, '\\|')).join(' | ') + ' |';
          return '\n\n' + [line(rows[0]), '|' + rows[0].map(() => '---|').join(''), ...rows.slice(1).map(line)].join('\n') + '\n\n';
        }
        case 'code': return '`' + n.textContent + '`';
        case 'dt': return '\n\n' + wrap('**', kids()) + '\n\n';
        case 'dd': case 'summary': return '\n\n' + kids().trim() + '\n\n';
        case 'figcaption': return '\n\n_' + n.textContent.trim().replace(/\s+/g, ' ') + '_\n\n';
        case 'td': case 'th': return kids() + ' ';
        case 'div': case 'section': case 'article': case 'main': case 'details': case 'tr': case 'address': return '\n' + kids() + '\n';
        case 'figure': case 'img': {
          if (n.querySelector && n.querySelector('pre,table,blockquote,p,ul,ol')) return kids();   // code, tableau ou citation présentés en figure
          const c = n.querySelector && n.querySelector('figcaption');
          return c ? walk(c, ctx) : '';
        }
        default: return kids();
      }
    };
    return walk(root);
  };

  const cleaned = e => {
    const c = e.cloneNode(true);
    c.querySelectorAll(UNWANTED + ',nav,header,footer,aside,[role=navigation],[role=complementary],.sidebar,.comments,#comments').forEach(x => x.remove());
    return c;
  };
  // Repli sans Readability : le bloc qui porte l'essentiel des paragraphes ; à défaut de paragraphes, la page entière.
  const mainText = () => {
    // Texte principal : article ou main s'ils portent l'essentiel des paragraphes de la page, sinon le plus petit bloc qui en porte 80 %.
    const pLen = e => [...e.querySelectorAll('p')].reduce((n, p) => n + p.innerText.length, 0);
    const total = pLen(document.body);
    if (total < 200) return mdNode(cleaned(document.body));   // page sans vrais paragraphes
    let root = [document.querySelector('article'), document.querySelector('main'), document.querySelector('[role=main]')]
      .find(e => e && pLen(e) >= 0.6 * total);
    if (!root) {
      root = document.body;
      for (let deeper = true; deeper;) {
        deeper = false;
        for (const c of root.children) if (pLen(c) >= 0.8 * total) { root = c; deeper = true; break; }
      }
    }
    return mdNode(cleaned(root));
  };

  return window.SRC = {
    setKnown(csv) { known = new Set(csv.split(',').filter(Boolean)); return known.size; },
    canonical, norm, mdNode,
    reset() { save([]); return 0; },
    show() {
      const lot = load();
      // Pas d'innerHTML : YouTube impose les Trusted Types.
      const pre = document.createElement('pre');
      pre.style.cssText = 'white-space:pre-wrap;font:12px monospace';
      pre.textContent = JSON.stringify(lot, null, 1);
      document.body.replaceChildren(pre);
      return { items: lot.length, chars: JSON.stringify(lot).length };
    },

    async substackQueue() {
      queue = [];
      let cursor = null;
      for (let page = 0; page < 10; page++) {
        const r = await fetch('/api/v1/reader/saved' + (cursor ? '?cursor=' + encodeURIComponent(cursor) : ''), { credentials: 'include' });
        if (!r.ok) return { erreur: r.status };
        const j = await r.json();
        const items = (j.items || []).filter(i => i.post);
        if (!items.length) break;
        for (const i of items) {
          const url = canonical(i.post.canonical_url);
          if (known.has(url)) continue;
          queue.push({ n: queue.length, id: i.post.id, origin: i.post.canonical_url, publication: (i.publication || {}).name || '', url, title: i.post.title, saved: (i.context && i.context.timestamp || '').slice(0, 10), paid: i.post.audience !== 'everyone' });
        }
        // La liste est dans l'ordre d'enregistrement : après dix posts connus de suite, le reste l'est aussi.
        if (items.slice(-10).every(i => known.has(canonical(i.post.canonical_url))) && items.length >= 10) break;
        cursor = j.nextCursor;
        if (!cursor) break;
      }
      return { aImporter: queue.length, file: queue.map(q => `${q.n}. ${q.saved} ${q.paid ? '[payant] ' : ''}${q.title} — ${q.url}`) };
    },

    async substackFetch(from, to) {
      const out = [];
      for (const q of queue.slice(from, to)) {
        const r = await fetch('/api/v1/posts/by-id/' + q.id, { credentials: 'include' });
        if (!r.ok) { out.push({ url: q.url, erreur: r.status }); continue; }
        const p = (await r.json()).post;
        const body = md(p.body_html || '');
        // Un article payant non lu en entier (pas d'abonnement) ne contient qu'un début : marqué incomplet.
        const complete = substackComplete(p.audience, p.body_html, p.wordcount);
        out.push(add({
          kind: 'substack', url: q.url, origin: q.origin, title: p.title, author: (p.publishedBylines || []).map(b => b.name).join(', '),
          date: (p.post_date || '').slice(0, 10), saved: q.saved, status: 200, complete,
          publication: q.publication,
          text: [p.subtitle ? '_' + p.subtitle + '_\n\n' : '', body].join(''),
        }));
        await sleep(300);
      }
      return out;
    },

    async youtubeQueue() {
      queue = [];
      const items = () => [...document.querySelectorAll('ytd-playlist-video-renderer')].map(e => {
        const a = e.querySelector('a#video-title');
        const id = ((a && a.getAttribute('href')) || '').match(/v=([\w-]{11})/);
        return id && { id: id[1], url: 'https://www.youtube.com/watch?v=' + id[1], title: a.innerText.trim(), channel: ((e.querySelector('ytd-channel-name') || {}).innerText || '').trim() };
      }).filter(Boolean);
      let all = items();
      // La liste de lecture n'a pas de date d'ajout : on défile jusqu'à dix vidéos connues de suite en fin de liste.
      for (let i = 0; i < 12; i++) {
        if (all.length >= 10 && all.slice(-10).every(v => known.has(v.url))) break;
        const before = all.length;
        window.scrollTo(0, document.documentElement.scrollHeight);
        await sleep(1500);
        all = items();
        if (all.length === before && i > 1) break;
      }
      queue = all.filter(v => !known.has(v.url)).map((v, n) => ({ n, ...v }));
      return { dansLaListe: all.length, aImporter: queue.length, file: queue.map(q => `${q.n}. ${q.title} (${q.channel}) — ${q.url}`) };
    },

    async youtubeVideo() {
      const pr = window.ytInitialPlayerResponse;
      const id = (location.search.match(/v=([\w-]{11})/) || [])[1];
      if (!id || !pr || (pr.videoDetails && pr.videoDetails.videoId !== id)) return { erreur: 'page de vidéo non chargée : recharger (navigate) puis relancer' };
      const vd = pr.videoDetails || {};
      const get = () => [...document.querySelectorAll('transcript-segment-view-model, ytd-transcript-segment-renderer')];
      if (!get().length) {
        const b = [...document.querySelectorAll('button')].find(e => /CallToAction/.test(e.className) && /transcri/i.test((e.innerText || '') + (e.getAttribute('aria-label') || '')));
        if (!b) { const more = document.querySelector('#expand'); if (more) more.click(); await sleep(800); }
        const b2 = b || [...document.querySelectorAll('button')].find(e => /transcri/i.test((e.innerText || '') + (e.getAttribute('aria-label') || '')) && !/chip/i.test(e.className));
        if (b2) b2.click();
        for (let i = 0; i < 20 && !get().length; i++) await sleep(500);
      }
      await sleep(1500);   // laisse la liste finir de se charger
      const segs = get().map(s => {
        // innerText : « 0:07 », « 7 secondes » (libellé d'accessibilité), puis le texte.
        const l = s.innerText.split('\n').map(x => x.trim()).filter(Boolean);
        return { t: l[0] || '', txt: l.slice(/^\d+\s+(seconde|minute|heure|second|hour|minute)/i.test(l[1] || '') ? 2 : 1).join(' ') };
      }).filter(s => s.txt && /^\d+(:\d+)+$/.test(s.t));
      const sec = t => t.split(':').reverse().reduce((a, v, i) => a + (+v) * 60 ** i, 0);
      // Un repère [mm:ss] au plus toutes les 60 secondes.
      let text = '', last = -999, para = '';
      for (const s of segs) {
        const at = sec(s.t);
        if (at - last >= 60) { if (para) text += para.trim() + '\n\n'; para = `[${s.t}] `; last = at; }
        para += s.txt + ' ';
      }
      text += para.trim();
      const desc = (vd.shortDescription || '').trim();
      const body = (desc ? '## Description\n\n' + desc + '\n\n' : '') + '## Transcription' + (segs.length ? '\n\n' + text : '\n\n_(pas de transcription disponible)_');
      const track = (((pr.captions || {}).playerCaptionsTracklistRenderer || {}).captionTracks || [])[0];
      const micro = ((pr.microformat || {}).playerMicroformatRenderer) || {};
      return add({
        kind: 'video', url: 'https://www.youtube.com/watch?v=' + id, title: vd.title, author: vd.author,
        date: (micro.publishDate || '').slice(0, 10), status: 200, complete: segs.length > 0,
        duration: Math.round(+vd.lengthSeconds / 60) + ' min', lang: track ? track.languageCode + (track.kind === 'asr' ? ' (auto)' : '') : '',
        text: body,
      });
    },

    // `asked` : l'adresse gardée par l'utilisateur, si elle redirige ailleurs (lien court) ; elle sera reconnue ensuite.
    async page(asked) {
      const meta = n => (document.querySelector(`meta[property="${n}"],meta[name="${n}"]`) || {}).content || '';
      // L'adresse déclarée par le site ne sert que si elle désigne bien une page du même site : certains déclarent leur accueil partout.
      // Copie locale servie par le récepteur (/page?url=…) : l'adresse réelle est dans src-url.
      const address = meta('src-url') || location.href;
      const here = canonical(address);
      let url = here;
      try {
        const o = canonical(meta('og:url'));
        if (new URL(o).host === new URL(here).host && new URL(o).pathname !== '/' && !new URL(here).hash) url = o;
      } catch (e) { /* og:url absent, relatif ou invalide */ }
      const status = (performance.getEntriesByType && (performance.getEntriesByType('navigation')[0] || {}).responseStatus) || 200;
      const paywall = !!document.querySelector('.paywall') || [...document.querySelectorAll('script[type="application/ld+json"]')].some(s => /"isAccessibleForFree"\s*:\s*"?false/i.test(s.textContent));
      // 1. Readability (le mode lecture de Firefox), si le récepteur local l'a servi. Le nœud est rendu tel quel : pas de HTML à analyser.
      let text = '', extractor = '', found = {};
      if (typeof window.Readability === 'function') {
        try {
          const a = new window.Readability(document.cloneNode(true), { serializer: e => e }).parse();
          if (a && a.content) {
            a.content.querySelectorAll(UNWANTED).forEach(e => e.remove());
            text = mdNode(a.content);
            found = a;
            extractor = 'readability';
          }
        } catch (e) { /* Trusted Types ou page inhabituelle : repli */ }
      }
      if (norm(text).length < 100) { text = mainText(); extractor = 'repli'; }
      const inPath = here.match(/\/(20\d\d)[/-](\d\d|[A-Za-z]{3})[/-](\d\d?)(?=[/-]|$)/);   // …/2025/Sep/30/…
      const month = inPath && (/^\d/.test(inPath[2]) ? inPath[2] : String('janfebmaraprmayjunjulaugsepoctnovdec'.indexOf(inPath[2].toLowerCase()) / 3 + 1).padStart(2, '0'));
      const dates = [meta('article:published_time'), found.publishedTime, meta('date'), (document.querySelector('time[datetime]') || {}).dateTime, inPath && `${inPath[1]}-${month}-${inPath[3].padStart(2, '0')}`];
      // Plusieurs signatures différentes : ce sont souvent celles des articles liés. Mieux vaut aucun auteur qu'un faux.
      const SIGNED = '[rel=author],[class*=byline i],[class*=author i],[class*=writtenby i]';
      const signed = new Set([...document.querySelectorAll(SIGNED)].filter(e => !e.querySelector(SIGNED)).map(e => norm(e.innerText)).filter(Boolean));
      const byline = signed.size > 1 ? '' : found.byline || [...signed][0] || '';
      return add({
        origin: address, asked,
        kind: /youtube\.com/.test(url) ? 'video' : 'web',   // un article Substack lu par adresse reste « web »
        url, title: meta('og:title') || document.title, author: meta('author') || meta('article:author') || byline.trim().slice(0, 80),
        publication: meta('og:site_name'),
        date: (dates.map(d => (d || '').slice(0, 10)).find(d => /^\d{4}-(0[1-9]|1[0-2])-\d\d$/.test(d))) || '', status, complete: norm(text).length > 500, paywall, extractor, text,
      });
    },
  };
  };
  // Garde le code dans localStorage : après une navigation (page de vidéo suivante), `eval(localStorage.SRC_CODE)` le recharge.
  try { localStorage.setItem('SRC_CODE', '(' + main.toString() + ')()'); } catch (e) { /* tant pis */ }
  return main();
})();
