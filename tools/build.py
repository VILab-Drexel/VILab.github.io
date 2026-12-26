#!/usr/bin/env python3
"""Build the site into _site/ from the files in this repository.

    python3 tools/build.py                    build
    python3 tools/build.py --new my-paper     start a page for a new paper

Sources: info.json (lab content and the publication list), data/papers/*.json
(one reviewed record per paper that has a page here), data/authors.json (home
pages of co-authors). HTML files hold <!-- build:NAME --> ... <!-- /build -->
blocks; the text inside is replaced. Everything else is copied unchanged.
Only the Python standard library is used. See CONTRIBUTING.md.
"""
import hashlib, html, json, re, shutil, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / '_site'
SITE = 'https://vilab-group.com/'
PI = {'name': 'Feng Liu', 'url': 'https://liufeng2915.github.io/', 'id': 'https://liufeng2915.github.io/#person'}
LAB_ID = SITE + '#lab'
DREXEL = {'@type': 'CollegeOrUniversity', 'name': 'Drexel University', 'url': 'https://drexel.edu/'}
RESEARCH = PI['url'] + 'research/'
HOME_TITLE = 'Visual Intelligence Lab | Drexel University'
HOME_DESC = ('Led by Feng Liu at Drexel University, the Visual Intelligence Lab studies human motion '
             'and identity, generative modeling, and embodied AI.')
PUBS_TITLE = 'Publications | Visual Intelligence Lab, Drexel University'
PUBS_DESC = ('Selected publications of the Visual Intelligence Lab at Drexel University by year, with links '
             'to project pages, papers, preprints, and code.')
# Not published: build inputs and repository files.
SKIP = {'.git', '.github', '_site', 'tools', 'data', '.env', '.gitignore', '__pycache__'}
# Pages under project/ that have no paper record. They stay out of the sitemap.
NOT_PAPERS = {'cv4edu': 'placeholder without content yet'}

esc = lambda s: html.escape(str(s), quote=True)
plain = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s))


def load(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def papers():
    return {p.stem: load(p.relative_to(ROOT)) for p in sorted((ROOT / 'data/papers').glob('*.json'))}


def page_url(slug):
    return f'{SITE}project/{slug}/'


def ld(graph):
    text = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=2)
    return '<script type="application/ld+json">\n' + text.replace('<', '\\u003c') + '\n</script>'


# ── Heads ────────────────────────────────────────────────────────────────────

def common_head(title, desc, url, image, kind='website'):
    return [
        f'<title>{esc(title)}</title>',
        f'<meta name="description" content="{esc(desc)}">',
        f'<link rel="canonical" href="{esc(url)}">',
        f'<meta property="og:site_name" content="Visual Intelligence Lab">',
        f'<meta property="og:type" content="{kind}">',
        f'<meta property="og:title" content="{esc(title)}">',
        f'<meta property="og:description" content="{esc(desc)}">',
        f'<meta property="og:url" content="{esc(url)}">',
        f'<meta property="og:image" content="{esc(image)}">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]


def person(name, authors):
    if name == PI['name']:
        return {'@type': 'Person', '@id': PI['id'], 'name': name, 'url': PI['url']}
    return {'@type': 'Person', 'name': name, **({'url': authors[name]} if name in authors else {})}


def lab_node():
    return {'@type': 'ResearchOrganization', '@id': LAB_ID, 'name': 'Visual Intelligence Lab', 'url': SITE,
            'logo': SITE + 'assets/images/vilab-logo.png', 'parentOrganization': DREXEL,
            'sameAs': ['https://drexel.edu/cci/research/centers-labs/visual-intelligence-lab-vilab/',
                       'https://github.com/VILab-Drexel']}


def website_node():
    return {'@type': 'WebSite', '@id': SITE + '#website', 'url': SITE, 'name': 'Visual Intelligence Lab',
            'inLanguage': 'en', 'publisher': {'@id': LAB_ID}}


def crumbs(url, *items):
    return {'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': [
        {'@type': 'ListItem', 'position': i, 'name': n, 'item': u} for i, (n, u) in enumerate(items, 1)]}


def citation_tags(r):
    """Highwire Press tags, which Google Scholar reads. One version of one paper."""
    v = r.get('venue') if r['cite'] == 'proceedings' else None
    tags = [('title', r['title'])] + [('author', a['name']) for a in r['authors']]
    tags.append(('publication_date', r['date'].replace('-', '/')))
    if v:
        tags.append((f"{v['type']}_title", v['name']))
        for key in ('volume', 'issue', 'issn', 'isbn'):
            if v.get(key):
                tags.append((key, v[key]))
        if v.get('pages'):
            tags += [('firstpage', v['pages'][0]), ('lastpage', v['pages'][1])]
        if r.get('doi'):
            tags.append(('doi', r['doi']))
    if r.get('arxiv'):
        tags.append(('arxiv_id', r['arxiv']['id']))
    if r.get('pdf'):
        tags.append(('pdf_url', page_url(r['slug']) + r['pdf']['file']))
    tags += [('abstract_html_url', page_url(r['slug'])), ('language', 'en')]
    return [f'<meta name="citation_{k}" content="{esc(val)}">' for k, val in tags]


def article_node(r, authors):
    url, v = page_url(r['slug']), r.get('venue')
    ids, same = [], []
    if r.get('doi'):
        ids.append({'@type': 'PropertyValue', 'propertyID': 'DOI', 'value': r['doi']})
        same.append('https://doi.org/' + r['doi'])
    if r.get('arxiv'):
        ids.append({'@type': 'PropertyValue', 'propertyID': 'arXiv', 'value': r['arxiv']['id']})
        same.append('https://arxiv.org/abs/' + r['arxiv']['id'])
    if r.get('publisher_url') and not r.get('doi'):
        same.insert(0, r['publisher_url'])
    node = {'@type': 'ScholarlyArticle', '@id': url + '#article', 'headline': r['title'], 'name': r['title'],
            'url': url, 'mainEntityOfPage': {'@id': url + '#webpage'}, 'inLanguage': 'en',
            'author': [person(a['name'], authors) for a in r['authors']],
            'datePublished': r['date'], 'abstract': r['abstract'], 'image': url + r['image'],
            'identifier': ids, 'sameAs': same}
    if r['cite'] == 'proceedings':
        node['isPartOf'] = {'@type': 'Book', 'name': v['name'], **({'isbn': v['isbn']} if v.get('isbn') else {})}
        node['publisher'] = {'@type': 'Organization', 'name': v['publisher']}
        if v.get('pages'):
            node['pageStart'], node['pageEnd'] = v['pages']
    else:
        node['creativeWorkStatus'] = 'Preprint'
        node['version'] = r['arxiv']['version']
    if r.get('pdf'):
        node['encoding'] = {'@type': 'MediaObject', 'encodingFormat': 'application/pdf',
                            'contentUrl': url + r['pdf']['file'], 'license': r['pdf']['license_url']}
    return node


def project_head(r, authors):
    url = page_url(r['slug'])
    graph = [
        {'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': r['page_title'],
         'description': r['description'], 'inLanguage': 'en',
         'isPartOf': {'@type': 'WebSite', '@id': SITE + '#website', 'url': SITE, 'name': 'Visual Intelligence Lab'},
         'mainEntity': {'@id': url + '#article'}, 'about': {'@id': url + '#article'},
         'relatedLink': [RESEARCH + t + '/' for t in r['topics']] or [RESEARCH],
         'breadcrumb': {'@id': url + '#breadcrumb'}},
        article_node(r, authors),
        crumbs(url, ('Visual Intelligence Lab', SITE), ('Publications', SITE + 'publications/'), (r['title'], url)),
    ]
    return '\n'.join(common_head(r['page_title'], r['description'], url, url + r['image'], 'article')
                     + citation_tags(r)
                     + ['<link rel="stylesheet" href="/project/shared.css">', ld(graph)])


# ── Project page blocks ──────────────────────────────────────────────────────

def bibtex(r):
    def flip(n):
        first, _, last = n.rpartition(' ')
        return f'{last}, {first}'
    names = ' and '.join(flip(a['name']) for a in r['authors'])
    title = re.sub(r'\b([A-Za-z0-9]*[A-Z][A-Za-z0-9]*[A-Z][A-Za-z0-9]*|3D)\b', r'{\1}', r['title'])
    title = title.replace('‘', '`').replace('’', "'")
    f, v, year = [('title', title), ('author', names)], r.get('venue'), r['date'][:4]
    if r['cite'] == 'proceedings':
        kind = 'inproceedings' if v['type'] == 'conference' else 'article'
        f.append(('booktitle' if kind == 'inproceedings' else 'journal', v['name']))
        f += [(k, v[k]) for k in ('series', 'volume') if v.get(k)]
        if v.get('article_number'):
            f.append(('articleno', v['article_number']))
        if v.get('pages'):
            f.append(('pages', '--'.join(v['pages'])))
        f += [('publisher', v['publisher']), ('year', year)]
        if r.get('doi'):
            f.append(('doi', r['doi']))
    else:
        a = r['arxiv']
        kind = 'misc'
        f += [('year', year), ('eprint', a['id']), ('archivePrefix', 'arXiv'), ('url', 'https://arxiv.org/abs/' + a['id'])]
    return f"@{kind}{{{r['bibtex_key']},\n" + ',\n'.join(f'  {k} = {{{x.replace("–", "--")}}}' for k, x in f) + '\n}'


def related(r, topics):
    links = [f'<a href="{RESEARCH}{t}/">{esc(topics[t])}</a>' for t in r['topics']]
    links = links or [f'<a href="{RESEARCH}">Research overview</a>']
    return '<p class="related-research"><strong>Related research:</strong> ' + ' · '.join(links) + '</p>'


def resources(r):
    a, out = r.get('arxiv'), []
    if r.get('publisher_url'):
        out.append((r['publisher_url'], 'Publisher', 'fas fa-book'))
    if r.get('fulltext_url'):
        out.append((r['fulltext_url'], 'PDF', 'fas fa-file-pdf'))
    elif r.get('pdf'):
        out.append((r['pdf']['file'], 'PDF', 'fas fa-file-pdf'))
    elif a:
        out.append((f"https://arxiv.org/pdf/{a['id']}", 'arXiv PDF', 'fas fa-file-pdf'))
    if a:
        out.append((f"https://arxiv.org/abs/{a['id']}", 'arXiv', 'fas fa-external-link-alt'))
    for key, label, icon in (('code', 'Code', 'fab fa-github'), ('data', 'Data', 'fas fa-database')):
        if r.get(key):
            out.append((r[key], label, icon))
    return out


def project_blocks(r, authors, topics):
    def byline():
        parts = []
        for a in r['authors']:
            n = esc(a['name'])
            u = authors.get(a['name'])
            mark = ('*' if a.get('equal_contribution') else '') + ('✉' if a.get('corresponding') else '')
            parts.append((f'<a href="{esc(u)}">{n}</a>' if u else n) + (f'<sup>{mark}</sup>' if mark else ''))
        return ', '.join(parts)
    buttons = '\n'.join(f'<a href="{esc(u)}" class="btn"><i class="{i}" aria-hidden="true"></i> {l}</a>'
                        for u, l, i in resources(r))
    return {
        'head': project_head(r, authors),
        'title': esc(r['title']),
        'authors': byline(),
        'status': esc(r['status']),
        'resources': buttons,
        'abstract': esc(r['abstract']),
        'related': related(r, topics),
        'bibtex': esc(bibtex(r)),
        'citation-note': f'<p class="citation-note">{esc(r["note"])}</p>' if r.get('note') else '',
    }


# ── Lab pages ────────────────────────────────────────────────────────────────

def slugify(name):  # drops middle initials: "Anil K. Jain" and "Anil Jain" are the same author
    return '-'.join(w for w in re.split(r'[^a-z0-9]+', re.sub(r"[´'’]", '', name.lower())) if len(w) > 1)


kw_slug = lambda k: re.sub(r'[^a-z0-9]+', '-', k.lower()).strip('-')
SEP = r'(,\s*and\s+|,\s*|\s+and\s+|\s*&\s*)'


def author_names(p):
    return [n for n in (x.strip(' *') for x in re.split(SEP, p['authors'])[::2]) if n]


def venue_text(p):
    v, y = p['venue'], str(p['year'])
    if y in v:
        return v
    m = re.search(r'\(([^)]+)\)\s*$', v)
    if not m:
        return f'{v}, {y}'
    q = re.search(r'\s+(Oral|Spotlight|Highlight|Poster)$', m[1], re.I)
    inner = f'{m[1][:q.start()]} {y}{q[0]}' if q else f'{m[1]} {y}'
    return v[:m.start()] + f'({inner})'


LINKS = (('project', 'Project'), ('publisher', 'Publisher'), ('pdf', 'PDF'), ('arxiv', 'arXiv'), ('code', 'Code'))


def pub_item(p, base, filters):
    """One <li>. base: path to the site root. filters: author names filter the lab list."""
    links = {k: u for k, u in p['links'].items() if u}
    href = lambda u: esc(u if re.match(r'https?:', u) else base + u)
    title = esc(p['title'])
    main = next((links[k] for k in ('project', 'publisher', 'pdf', 'arxiv') if k in links), None)
    if main:
        title = f'<a href="{href(main)}">{title}</a>'
    bits = re.split(SEP, p['authors'])
    for i in range(0, len(bits), 2):
        name, star = re.fullmatch(r'(.*?)(\**)', bits[i].strip(), re.S).groups()
        if filters and slugify(name):
            bits[i] = f'<a href="#publication?author={slugify(name)}" class="author-link">{esc(name)}</a>{star}'
        elif name == PI['name']:
            bits[i] = f'<a href="{PI["url"]}" class="author-link">{name}</a>{star}'
        else:
            bits[i] = esc(bits[i])
    row = ' | '.join(f'<a href="{href(links[k])}"{"" if k == "project" else " target=_blank rel=noopener"}>{label}</a>'
                     for k, label in LINKS if k in links).replace('target=_blank rel=noopener', 'target="_blank" rel="noopener"')
    data = ''
    if filters:
        data = (f' data-year="{p["year"]}" data-authors="{" ".join(map(slugify, author_names(p)))}"'
                f' data-keywords="{" ".join(map(kw_slug, p.get("keywords", [])))}"')
    badge = f'<span class="pub-badge">{esc(p["badge"])}</span>' if p.get('badge') else ''
    return (f'<li class="publication"{data}>\n<span class="pub-title">{badge}{title}</span>\n'
            f'<span class="authors">{"".join(bits)}</span>\n<span class="venue">{esc(venue_text(p))}</span>\n'
            + (f'<span class="links">{row}</span>\n' if row else '') + '</li>')


def pub_list(info, base, filters):
    pubs, out = info['publications'], []
    ul = lambda ps: '<ul class="publication-list">\n' + '\n'.join(pub_item(p, base, filters) for p in ps) + '\n</ul>'
    pre = sorted((p for p in pubs if p['type'] == 'preprint'), key=lambda p: -p['year'])
    if pre:
        out.append(f'<div class="pub-section">\n<h2 class="pub-section-title">Preprints</h2>\n{ul(pre)}\n</div>')
    done = [p for p in pubs if p['type'] == 'published']
    out.append('<div class="pub-section">\n<h2 class="pub-section-title">Published</h2>')
    for y in sorted({p['year'] for p in done}, reverse=True):
        out.append(f'<h3 class="pub-year">{y}</h3>\n' + ul([p for p in done if p['year'] == y]))
    return '\n'.join(out) + '\n</div>'


def keyword_bar(info):
    have = {k for p in info['publications'] for k in p.get('keywords', [])}
    order = [k for k in info['keyword_order'] if k in have]
    order += sorted(have - set(order))
    return ('<div class="pub-keyword-bar">' + '<span class="pub-keyword-sep"> | </span>'.join(
        f'<a href="#publication?keyword={kw_slug(k)}" class="pub-keyword">{esc(k)}</a>' for k in order) + '</div>')


def local_projects(info):
    """(slug, publication) for papers whose page is on this site, in list order."""
    out = []
    for p in info['publications']:
        m = re.fullmatch(r'project/([^/]+)/', p['links'].get('project', ''))
        if m:
            out.append((m[1], p))
    return out


def news(info):
    out = []
    for n in info['news']:
        d = date.fromisoformat(n['date']).strftime('%b %Y')
        out.append(f'<div class="news-item">\n<span class="news-date">{d}</span>\n<p class="news-title">{n["title"]}</p>\n</div>')
    return '\n'.join(out)


def highlights(info):
    return '\n'.join(f'<a class="highlight-item" href="{esc(h["url"])}">\n<div class="highlight-head"><img src="{esc(h["icon"])}" alt="" width="46" height="46">'
                     f'<h3>{esc(h["title"])}</h3></div>\n'
                     f'<p>{esc(h["summary"])}</p>\n</a>' for h in info['research_directions'] + info['impact_areas'])


def research(info):
    def card(x):
        w, h = x['image_size']
        link = f'href="{esc(x["url"])}" target="_blank" rel="noopener"'
        size = f'width="{w}" height="{h}"'
        if x.get('video'):  # script.js plays it while it is on screen; the image is its poster
            media = (f'<video data-src="{esc(x["video"])}" poster="{esc(x["image"])}" {size} muted loop playsinline preload="none" '
                     f'aria-label="{esc(x["alt"])}"></video>\n<button type="button" class="research-pause" hidden>Pause</button>')
        else:
            media = f'<a {link}><img src="{esc(x["image"])}" alt="{esc(x["alt"])}" {size} loading="lazy"></a>'
        projects = ' '.join(f'<a href="{esc(p["url"])}">{esc(p["name"])}</a>' for p in x['projects'])
        tags = ''.join(f'<span class="research-tag">{esc(t)}</span>' for t in x.get('tags', []))
        return (f'<article class="research-card">\n<figure>\n{media}\n<figcaption>{x["caption"]}</figcaption>\n</figure>\n'
                f'<h3><a {link}>{esc(x["title"])}</a></h3>\n<p>{esc(x["description"])}</p>\n<div class="research-tags">{tags}</div>\n'
                f'<div class="research-projects"><strong>Projects</strong> {projects}</div>\n</article>')
    grid = lambda key: '<div class="research-grid">\n' + '\n'.join(map(card, info[key])) + '\n</div>'
    return ('<h2>Research Directions</h2>\n' + grid('research_directions')
            + '\n<h2>Impact Areas</h2>\n' + grid('impact_areas'))


def team(info):
    t, out = info['team'], []

    def table(label, rows):
        body = '\n'.join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in rows)
        out.append(f'<h2>{label}</h2>\n<table class="people-table"><colgroup><col width="30%"><col width="70%"></colgroup><tbody>\n{body}\n</tbody></table>')

    def name(m):
        u = m.get('website') or m.get('linkedin') or m.get('google_scholar')
        return f'<a href="{esc(u)}" target="_blank" rel="noopener">{esc(m["name"])}</a>' if u else esc(m['name'])

    def about(m, key):
        if not (m.get('role') or m.get('affiliations')):
            school = ', '.join(filter(None, [m.get('degree'), m.get('school')])) if key == 'research_interns' else ''
            return esc(' · '.join(filter(None, [m.get('description'), school, m.get('period')])))
        h = f'<div class="member-role">{esc(m["role"])}</div>' if m.get('role') else ''
        for a in m.get('affiliations', []):
            h += '<div class="member-affil">' + (f'<a href="{esc(a["url"])}">{esc(a["text"])}</a>' if a.get('url') else esc(a['text'])) + '</div>'
        if m.get('description'):
            h += f'<div class="member-interests"><span class="member-interests-label">Research interests:</span> {esc(m["description"])}</div>'
        if m.get('google_scholar'):
            h += (f'<div class="member-affil"><a href="{esc(m["google_scholar"])}" target="_blank" rel="noopener">Google Scholar profile</a>'
                  f' · <a href="#publication?author={slugify(m["name"])}">Publications in this lab</a></div>')
        return h

    for key, label in (('faculty', 'Faculty'), ('phd_students', 'PhD Students'), ('research_interns', 'Research Interns'),
                       ('undergraduate_students', 'Undergraduate Students at Drexel'),
                       ('star_scholars', 'STAR Scholars at Drexel'), ('research_coops', 'Research Co-op Students at Drexel')):
        if t.get(key):
            table(label, [(name(m), about(m, key)) for m in t[key]])
    alumni = t.get('former_members', []) + t.get('alumni', [])
    if alumni:
        def desc(p):
            d = ' '.join(filter(None, [p.get('degree'), p.get('duration') and f'({p["duration"]})',
                                       p.get('current_position') and 'Now: ' + p['current_position']]))
            return esc(d or p.get('description', ''))
        table('Former Research Students and Alumni', [(name(p), desc(p)) for p in alumni])
    return '\n'.join(out)


def contact(info):
    c, a = info['contact'], info['contact']['address']
    item = lambda icon, h, body: (f'<div class="info-item">\n<div class="info-icon"><i class="fas {icon}"></i></div>\n'
                                  f'<div class="info-content">\n<h3>{h}</h3>\n<p>{body}</p>\n</div>\n</div>')
    mail = esc(c['email'].strip())
    return '\n'.join([
        item('fa-user', 'Contact', esc(c['name'])),
        item('fa-location-dot', 'Office Address', '<br>\n'.join(esc(x) for x in (
            f'{a["building"]}, {a["department"]}', a['university'], a['street'], a['city']))),
        item('fa-envelope', 'Email', f'<a href="mailto:{mail}">{mail}</a>')])


def map_frame(info):
    m = info['contact']['map']
    src = f'https://www.google.com/maps?q={m["latitude"]}%2C{m["longitude"]}&z={m.get("zoom", 16)}&output=embed'
    return f'<iframe id="map" title="Map of the lab location" loading="lazy" allowfullscreen src="{esc(src)}"></iframe>'


def home_head(info):
    f = info['team']['faculty'][0]
    graph = [website_node(), {**lab_node(), 'description': HOME_DESC, 'member': {'@id': PI['id']}},
             {'@type': 'WebPage', '@id': SITE + '#webpage', 'url': SITE, 'name': HOME_TITLE, 'description': HOME_DESC,
              'inLanguage': 'en', 'isPartOf': {'@id': SITE + '#website'}, 'about': {'@id': LAB_ID}},
             {'@type': 'Person', '@id': PI['id'], 'name': PI['name'], 'url': PI['url'],
              'jobTitle': f['role'].split(',')[0], 'affiliation': {'@id': LAB_ID}, 'worksFor': DREXEL}]
    return '\n'.join(common_head(HOME_TITLE, HOME_DESC, SITE, SITE + 'assets/images/og-lab.jpg') + [ld(graph)])


def publications_page(info, home):
    """publications/index.html: the full list as plain HTML, with the lab page's header."""
    url = SITE + 'publications/'
    items = [{'@type': 'ListItem', 'position': i, 'name': p['title'],
              **({'url': page_url(slug)} if (slug := dict((q['title'], s) for s, q in local_projects(info)).get(p['title'])) else {})}
             for i, p in enumerate(info['publications'], 1)]
    graph = [{'@type': 'CollectionPage', '@id': url + '#webpage', 'url': url, 'name': PUBS_TITLE, 'description': PUBS_DESC,
              'inLanguage': 'en', 'isPartOf': {'@type': 'WebSite', '@id': SITE + '#website', 'url': SITE, 'name': 'Visual Intelligence Lab'},
              'about': {'@id': LAB_ID}, 'breadcrumb': {'@id': url + '#breadcrumb'},
              'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(items), 'itemListElement': items}},
             crumbs(url, ('Visual Intelligence Lab', SITE), ('Publications', url))]
    head = '\n'.join(common_head(PUBS_TITLE, PUBS_DESC, url, SITE + 'assets/images/og-lab.jpg') + [ld(graph)])
    page = (ROOT / 'tools/publications.html').read_text(encoding='utf-8')
    nav = re.search(r'<nav class="navbar">.*?</nav>', home, re.S)[0]
    nav = nav.replace('href="#', 'href="../#').replace('src="assets/', 'src="../assets/').replace(' active"', '"')
    nav = nav.replace('href="../#publication" class="nav-link"', 'href="../publications/" class="nav-link active"')
    return fill(page, {'head': head, 'nav': nav, 'publications': pub_list(info, '../', False)}, 'publications')


# ── Build ────────────────────────────────────────────────────────────────────

BLOCK = re.compile(r'(?P<ind>[ \t]*)<!-- build:(?P<name>[\w-]+) -->.*?<!-- /build -->', re.S)


def fill(text, blocks, where):
    def sub(m):
        if m['name'] not in blocks:
            sys.exit(f'{where}: unknown block "{m["name"]}"')
        return m['ind'] + blocks[m['name']]
    return BLOCK.sub(sub, text)


def sitemap(recs):
    urls = [(SITE, None), (SITE + 'publications/', None)] + [(page_url(s), r.get('updated')) for s, r in recs.items()]
    body = ''.join(f'  <url><loc>{esc(u)}</loc>' + (f'<lastmod>{d}</lastmod>' if d else '') + '</url>\n' for u, d in urls)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}</urlset>\n')


def build(out=OUT):
    info, recs, authors = load('info.json'), papers(), load('data/authors.json')
    topics = {x['url'].rstrip('/').rsplit('/', 1)[1]: x['title'] for x in info['research_directions'] + info['impact_areas']}
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(ROOT, out, ignore=lambda d, names: [n for n in names if Path(d) == ROOT and n in SKIP])

    home = (ROOT / 'index.html').read_text(encoding='utf-8')
    home = fill(home, {
        'head': home_head(info), 'intro': esc(info['lab']['description']).replace(PI['name'], f'<a href="{PI["url"]}">{PI["name"]}</a>', 1), 'news': news(info), 'highlights': highlights(info),
        'team': team(info),
        'publications': '<div id="pub-all">\n' + keyword_bar(info) + '\n' + pub_list(info, '', True) + '\n</div>',
        'research': research(info), 'contact': contact(info), 'map': map_frame(info)}, 'index.html')
    # Browsers may keep these files until their content changes.
    for f in ('styles.css', 'script.js'):
        rev = hashlib.sha256((ROOT / f).read_bytes()).hexdigest()[:10]
        home = re.sub(re.escape(f) + r'(\?v=[\w-]+)?"', f'{f}?v={rev}"', home)
    (out / 'index.html').write_text(home, encoding='utf-8')
    (out / 'publications').mkdir()
    rev = hashlib.sha256((ROOT / 'styles.css').read_bytes()).hexdigest()[:10]
    (out / 'publications/index.html').write_text(
        publications_page(info, home).replace('styles.css"', f'styles.css?v={rev}"'), encoding='utf-8')

    for slug, r in recs.items():
        src = ROOT / 'project' / slug / 'index.html'
        if not src.exists():
            sys.exit(f'project/{slug}/index.html is missing. Run: python3 tools/build.py --new {slug}')
        (out / 'project' / slug / 'index.html').write_text(
            fill(src.read_text(encoding='utf-8'), project_blocks(r, authors, topics), f'project/{slug}'), encoding='utf-8')

    (out / 'sitemap.xml').write_text(sitemap(recs), encoding='utf-8')
    (out / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n', encoding='utf-8')
    print(f'Built {out}: {len(recs)} project pages, {len(info["publications"])} publications')


def new(slug):
    page, rec = ROOT / 'project' / slug, ROOT / 'data/papers' / f'{slug}.json'
    if not re.fullmatch(r'[a-z0-9-]+', slug) or page.exists() or rec.exists():
        sys.exit('Choose a new name in lowercase letters, digits, and hyphens.')
    page.mkdir()
    shutil.copy(ROOT / 'tools/template/index.html', page / 'index.html')
    text = (ROOT / 'tools/template/record.json').read_text(encoding='utf-8').replace('SLUG', slug)
    rec.write_text(text, encoding='utf-8')
    print(f'Fill in data/papers/{slug}.json and project/{slug}/index.html, add project/{slug}/og.jpg (1200×630),\n'
          f'add the paper to info.json, then run: python3 tools/build.py && python3 tools/check.py')


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--new':
        new(sys.argv[2])
    elif len(sys.argv) == 1:
        build()
    else:
        sys.exit(__doc__)
