#!/usr/bin/env python3
"""Check the built site in _site/. Exits with an error if anything is wrong.

    python3 tools/check.py             offline checks (run before every deploy)
    python3 tools/check.py --links     also request every external link, slowly
"""
import json, re, sys, time, unicodedata, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse
import xml.etree.ElementTree as ET

from build import BLOCK, LAB_ID, NOT_PAPERS, OUT, PI, ROOT, SITE, author_names, load, local_projects, page_url, papers

problems, notes = [], []
bad = lambda where, msg: problems.append(f'{where}: {msg}')
VOID = {'img', 'meta', 'link', 'br', 'hr', 'input', 'source', 'col'}


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.meta, self.links, self.srcs, self.images, self.ids = [], [], [], [], []
        self.canonical, self.titles, self.h1, self.ld, self.text = [], [], [], [], []
        self.levels, self.stack = [], []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'meta':
            self.meta.append((a.get('name') or a.get('property'), a.get('content')))
        elif tag == 'link' and a.get('rel') == 'canonical':
            self.canonical.append(a.get('href'))
        elif tag == 'link' and a.get('rel') in ('stylesheet', 'icon'):
            self.srcs.append(a.get('href'))
        elif tag == 'a' and 'href' in a:
            self.links.append(a['href'])
        elif tag == 'img':
            self.images.append(a)
        if tag in ('img', 'script', 'iframe', 'video', 'source'):
            self.srcs += [a[k] for k in ('src', 'poster') if a.get(k)]
        if tag == 'title':
            self.titles.append('')
        if tag == 'h1':
            self.h1.append('')
        if re.fullmatch('h[1-6]', tag):
            self.levels.append(int(tag[1]))
        if tag == 'script' and a.get('type') == 'application/ld+json':
            self.ld.append('')
            tag = 'ld'
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        while self.stack and self.stack.pop() not in (tag, 'ld' if tag == 'script' else tag):
            pass

    def handle_data(self, data):
        if 'title' in self.stack and 'svg' not in self.stack:
            self.titles[-1] += data
        elif 'ld' in self.stack:
            self.ld[-1] += data
        elif not {'script', 'style'} & set(self.stack):
            self.text.append(data)
            if 'h1' in self.stack:
                self.h1[-1] += data

    def all(self, name):
        return [c for n, c in self.meta if n == name]


norm = lambda s: re.sub(r'\s+', ' ', s).strip()
quotes = lambda s: s.replace('‘', "'").replace('’', "'")
key = lambda n: ''.join(c for c in unicodedata.normalize('NFKD', n.lower()) if c.isalnum())


def check_record(slug, r, listed):
    w = f'data/papers/{slug}.json'
    if 'TODO' in json.dumps(r):
        bad(w, 'still has TODO text')
    for f in ('title', 'page_title', 'description', 'authors', 'cite', 'status', 'date', 'abstract', 'abstract_source',
              'bibtex_key', 'sources', 'updated', 'image'):
        if not r.get(f):
            bad(w, f'"{f}" is missing')
    if r.get('slug') != slug:
        bad(w, f'"slug" must be "{slug}"')
    if not re.fullmatch(r'\d{4}(-\d\d(-\d\d)?)?', r.get('date', '')):
        bad(w, '"date" must be YYYY, YYYY-MM, or YYYY-MM-DD')
    if r.get('date', '').endswith('-01-01'):
        bad(w, 'January 1 looks like a made-up date. Use the year alone if the day is unknown')
    if len(r.get('page_title', '')) > 95:
        bad(w, '"page_title" is longer than 95 characters')
    if not 70 <= len(r.get('description', '')) <= 210:
        bad(w, f'"description" has {len(r.get("description", ""))} characters; use 70 to 210')
    if len(r.get('abstract', '').split()) < 60:
        bad(w, '"abstract" is too short to be the full abstract')
    names = [a['name'] for a in r.get('authors', [])]
    for n in names:
        if re.search(r'[*†✉+\d,;]', n):
            bad(w, f'author "{n}" contains a marker; use equal_contribution or corresponding')
    if len(set(names)) != len(names):
        bad(w, 'an author appears twice')
    if r.get('cite') == 'proceedings':
        for f in ('name', 'type', 'publisher'):
            if not r.get('venue', {}).get(f):
                bad(w, f'"venue.{f}" is needed for a published version')
    elif r.get('cite') == 'preprint':
        if not r.get('arxiv'):
            bad(w, 'a preprint needs "arxiv"')
        if r.get('doi') or r.get('venue'):
            bad(w, 'a preprint record must not carry the DOI or venue of the published version')
        if r.get('arxiv') and r.get('date') != r['arxiv'].get('date'):
            bad(w, '"date" of a preprint must be the first arXiv date')
    else:
        bad(w, '"cite" must be "proceedings" or "preprint"')
    if r.get('doi') and not re.fullmatch(r'10\.\d{4,9}/\S+', r['doi']):
        bad(w, '"doi" must be the bare DOI, such as 10.1145/123.456')
    if r.get('arxiv') and not re.fullmatch(r'\d{4}\.\d{5}', r['arxiv'].get('id', '')):
        bad(w, '"arxiv.id" must look like 2603.08564, without a version')
    if slug not in listed:
        bad(w, f'info.json has no publication with "project": "project/{slug}/"')
        return
    p = listed[slug]
    if quotes(p['title']) != quotes(r['title']):
        bad(w, f'title differs from info.json: "{p["title"]}"')
    if [key(n) for n in author_names(p)] != [key(n) for n in names]:
        bad(w, 'author names or order differ from info.json')
    if r.get('arxiv') and r['arxiv']['id'] not in p['links'].get('arxiv', ''):
        bad(w, 'arXiv number differs from info.json')
    if (r.get('code') or '') != (p['links'].get('code') or ''):
        bad(w, 'code link differs from info.json')
    if not r.get('topics'):
        notes.append(f'{w}: no research topic, so the page links to the research overview')


def check_citation(slug, r, pg):
    w = f'project/{slug}/'
    for n in ('title', 'publication_date', 'conference_title', 'journal_title', 'doi', 'pdf_url'):
        if len(pg.all('citation_' + n)) > 1:
            bad(w, f'citation_{n} appears more than once')
    if pg.all('citation_title') != [r['title']]:
        bad(w, 'citation_title is not the paper title')
    if pg.all('citation_author') != [a['name'] for a in r['authors']]:
        bad(w, 'citation_author tags do not match the record')
    if len(pg.all('citation_publication_date')) != 1:
        bad(w, 'citation_publication_date is missing')
    for url in pg.all('citation_pdf_url'):
        f = OUT / 'project' / slug / url.rsplit('/', 1)[1]
        if url.rsplit('/', 1)[0] + '/' != page_url(slug):
            bad(w, 'citation_pdf_url must be in the same folder as the page')
        elif not f.exists() or f.read_bytes()[:5] != b'%PDF-':
            bad(w, f'{f.name} is not a PDF')
        elif f.stat().st_size >= 5_000_000:
            bad(w, f'{f.name} is 5 MB or larger, too big for Google Scholar')
        if not r['pdf'].get('license') or not r['pdf'].get('version'):
            bad(w, 'state the PDF version and license in the record')
    text = quotes(norm(' '.join(pg.text)))
    if quotes(norm(r['abstract'])) not in text:
        bad(w, 'the full abstract is not visible in the HTML')
    # Punctuation and line breaks in the heading may differ from the record.
    if key(pg.h1[0] if pg.h1 else '') != key(r['title']):
        bad(w, 'the page heading is not the paper title')
    squeezed = key(text)
    for a in r['authors']:
        if key(a['name']) not in squeezed:
            bad(w, f'author {a["name"]} is not visible')
    if PI['name'] in [a['name'] for a in r['authors']] and PI['url'] not in pg.links:
        bad(w, f'{PI["name"]} is not linked to {PI["url"]}')
    if not any(u.startswith(PI['url'] + 'research/') for u in pg.links):
        bad(w, 'no link to a research page')
    if SITE + 'publications/' not in pg.links:
        bad(w, 'no link to the publications page')


def check_page(path):
    rel = str(path.relative_to(OUT))
    text = path.read_text(encoding='utf-8')
    pg = Page(text)
    if 'noindex' in ' '.join(c or '' for c in pg.all('robots')) or rel.endswith('viewer/index.html'):
        return pg, rel, False
    url = SITE + rel.removesuffix('index.html')
    if BLOCK.search(text) or '<!-- build:' in text:
        bad(rel, 'a build block was not filled')
    if len(pg.titles) != 1 or not norm(pg.titles[0]):
        bad(rel, 'needs exactly one <title>')
    if len(pg.all('description')) != 1:
        bad(rel, 'needs exactly one description')
    if pg.canonical != [url]:
        bad(rel, f'canonical must be {url}')
    if pg.all('og:url') != [url]:
        bad(rel, 'og:url must equal the canonical address')
    if len(pg.h1) != 1:
        bad(rel, f'has {len(pg.h1)} <h1> headings')
    if pg.all('keywords'):
        bad(rel, 'remove the keywords tag')
    for img in pg.all('og:image'):
        if not (OUT / urlparse(img).path.lstrip('/')).exists():
            bad(rel, f'og:image does not exist: {img}')
    if re.search(r'coming soon|lorem ipsum|\bTODO\b', ' '.join(pg.text), re.I):
        bad(rel, 'has placeholder text')
    for i in set(x for x in pg.ids if pg.ids.count(x) > 1):
        bad(rel, f'id "{i}" is used twice')
    for im in pg.images:
        if 'alt' not in im:
            bad(rel, f'image without alt: {im.get("src")}')
    graph = []
    for block in pg.ld:
        try:
            graph += json.loads(block)['@graph']
        except (ValueError, KeyError):
            bad(rel, 'JSON-LD is not valid')
    for n in graph:
        for a in [n] + (n.get('author') or []):
            if a.get('name') == PI['name'] and a.get('@id') != PI['id']:
                bad(rel, f'{PI["name"]} needs @id {PI["id"]}')
    for n in graph:
        if n.get('@type') == 'ScholarlyArticle' and LAB_ID in json.dumps(n.get('publisher', '')):
            bad(rel, 'the lab is not the publisher')
    has = any(n and n.startswith('citation_') for n, _ in pg.meta)
    is_paper = bool(re.fullmatch(r'project/[^/]+/index\.html', rel))
    if has and not is_paper:
        bad(rel, 'citation tags belong only on paper pages')
    return pg, rel, True


# A paper with the first keyword belongs under the second one too
WIDER = {'3D Face Modeling': '3D Human Digitization', **dict.fromkeys(
    ('Face Recognition', 'Gait Recognition', 'Person Re-Identification',
     'Aerial-Ground Recognition', 'Open-Set Recognition'), 'Biometrics')}


def main(network):
    if not (OUT / 'index.html').exists():
        sys.exit('Run python3 tools/build.py first.')
    info, recs = load('info.json'), papers()
    listed = dict(local_projects(info))
    folders = {p.name for p in (ROOT / 'project').iterdir() if p.is_dir()}
    for s in sorted(folders - set(recs) - set(NOT_PAPERS)):
        bad(f'project/{s}/', f'add data/papers/{s}.json')
    for s in sorted(set(listed) - set(recs)):
        bad('info.json', f'project/{s}/ has no data/papers/{s}.json')
    for s, r in recs.items():
        check_record(s, r, listed)
    seen = {}
    for p in info['publications']:
        k = key(p['title'])
        if k in seen:
            bad('info.json', f'"{p["title"]}" is listed twice')
        seen[k] = 1
        words = p.get('keywords', [])
        if not words:
            bad('info.json', f'"{p["title"][:50]}" has no keywords')
        for w in words:
            if w not in info['keyword_order']:
                bad('info.json', f'"{p["title"][:50]}": keyword "{w}" is not in keyword_order')
            if w in WIDER and WIDER[w] not in words:
                bad('info.json', f'"{p["title"][:50]}": "{w}" also needs "{WIDER[w]}"')
        for name, u in p['links'].items():
            if u and not re.match(r'https?://|project/', u):
                bad('info.json', f'"{p["title"][:50]}": {name} link "{u}" is not an address')

    pages, titles, descs, external = {}, {}, {}, {}
    for path in sorted(OUT.rglob('*.html')):
        pg, rel, public = check_page(path)
        pages[rel] = pg
        if public:
            for store, val, what in ((titles, norm(pg.titles[0]) if pg.titles else '', 'title'),
                                     (descs, (pg.all('description') or [''])[0], 'description')):
                if val in store:
                    bad(rel, f'same {what} as {store[val]}')
                store[val] = rel
    for s, r in recs.items():
        check_citation(s, r, pages[f'project/{s}/index.html'])

    # Links between files, and the fragments they point to
    tabs = {'home', 'team', 'vacancies', 'publication', 'research', 'photos', 'contact'}
    for rel, pg in pages.items():
        base = SITE + rel.removesuffix('index.html')
        for u in pg.links + pg.srcs:
            if u in ('#', '') or u.startswith('javascript:'):
                if 'viewer/' in rel:  # button in the interactive demo
                    continue
                bad(rel, 'has an empty link (href="#")')
                continue
            if re.match(r'(mailto|tel|data|blob):', u):
                continue
            full = urljoin(base, u)
            if not full.startswith(SITE):
                if u.startswith('http://') and u in pg.srcs:
                    bad(rel, f'loads over http: {u}')
                if u in pg.links:
                    external.setdefault(full.split('#')[0], rel)
                continue
            part = urlparse(full)
            f = OUT / unquote(part.path).lstrip('/')
            f = f / 'index.html' if f.is_dir() else f
            if not f.exists():
                bad(rel, f'link to a missing file: {u}')
            elif part.fragment:
                frag = part.fragment.split('?')[0]
                target = pages.get(str(f.relative_to(OUT)))
                if target and frag not in target.ids and not (f == OUT / 'index.html' and frag in tabs):
                    bad(rel, f'link to a missing section: {u}')

    # Sitemap and robots
    ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    locs = [e.text for e in ET.parse(OUT / 'sitemap.xml').iter(ns + 'loc')]
    expected = {SITE, SITE + 'publications/'} | {page_url(s) for s in recs}
    if set(locs) != expected or len(locs) != len(expected):
        bad('sitemap.xml', 'does not list exactly the home page, publications, and paper pages')
    if f'Sitemap: {SITE}sitemap.xml' not in (OUT / 'robots.txt').read_text():
        bad('robots.txt', 'does not name the sitemap')

    # Everything must be readable without JavaScript
    for rel in ('index.html', 'publications/index.html'):
        text = quotes(norm(' '.join(pages[rel].text)))
        for p in info['publications']:
            if quotes(norm(p['title'])) not in text:
                bad(rel, f'publication missing from the HTML: {p["title"]}')

    if network:
        check_links(external)
    for n in notes:
        print('note:', n)
    for p in problems:
        print('ERROR', p)
    print(f'{len(problems)} errors in {len(pages)} pages, {len(recs)} records, {len(info["publications"])} publications')
    sys.exit(bool(problems))


def check_links(external):
    """Sites are checked side by side, one request per second to each. Never requests Google Scholar."""
    def status(u):
        try:
            req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (link check)'})
            with urllib.request.urlopen(req, timeout=12) as res:
                return res.status
        except urllib.error.HTTPError as e:
            return e.code
        except Exception as e:
            return type(e).__name__

    def site(urls):
        out = []
        for u in urls:
            out.append((u, status(u)))
            time.sleep(1)
        return out

    hosts = {}
    for u in sorted(external):
        if 'scholar.google' not in u:
            hosts.setdefault(urlparse(u).netloc, []).append(u)
    with ThreadPoolExecutor(12) as pool:
        for u, code in (r for rows in pool.map(site, hosts.values()) for r in rows):
            if code in (404, 410):
                bad(external[u], f'dead link ({code}): {u}')
            elif code != 200:
                notes.append(f'could not confirm ({code}): {u}  on {external[u]}')


if __name__ == '__main__':
    main('--links' in sys.argv[1:])
