#!/usr/bin/env python3
"""Render IGNITE's static pages directly into the GitHub Pages publishing root."""
import json
import re
from datetime import date, datetime, timezone
from email.utils import format_datetime
from html import escape
from pathlib import Path
from urllib.parse import urlencode, urlparse
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / 'editorial'
BASE = '/ignite/'
ORIGIN = 'https://s-altachi.github.io'
REPO = 'https://github.com/s-altachi/ignite'
TAGLINE = 'Inspiring Enterprise. Empowering Futures.'
SUMMARY = 'Independent student-led coverage of business, enterprise, technology, agribusiness and careers in Kenya and beyond.'
SECTIONS = {
    'business': ('Business & Economy', 'Business', 'Markets, trade and the economic decisions shaping how firms and households operate.'),
    'entrepreneurship': ('Entrepreneurship', 'Entrepreneurship', 'The practical work of starting, financing and growing a business.'),
    'technology': ('Technology & Innovation', 'Technology', 'The commercial and public consequences of changes in technology.'),
    'agribusiness': ('Agribusiness', 'Agribusiness', 'Food, farming and the markets that connect producers to buyers.'),
    'careers': ('Careers & Employability', 'Careers', 'Skills, work and the routes into employment and professional practice.'),
    'opportunities': ('Opportunities', 'Opportunities', 'Programmes, training, procurement access and applications worth checking.'),
    'analysis': ('Opinion & Analysis', 'Analysis', 'Evidence-based interpretation and clearly attributed editorial arguments.'),
}
DESKS = {
    'business': 'Business Desk', 'entrepreneurship': 'Enterprise Desk', 'technology': 'Technology Desk',
    'agribusiness': 'Agribusiness Desk', 'careers': 'Careers Desk', 'opportunities': 'Opportunities Desk',
    'analysis': 'Analysis Desk',
}
KINDS = {'news': 'News', 'explainer': 'Explainer', 'guide': 'Guide', 'analysis': 'Analysis', 'opinion': 'Opinion'}
LAUNCH_DATE = date(2026, 12, 14)
MEDIA = json.loads((CONTENT / 'media.json').read_text())
SOURCES = json.loads((CONTENT / 'sources.json').read_text())
ROUTES = {}
ICON_SEARCH = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/></svg>'
ICON_THEME = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M20 15A9 9 0 0 1 9 4a9 9 0 1 0 11 11Z"/></svg>'


def site_file(path):
    if not path:
        return 'index.html'
    if path.endswith('/'):
        return path.rstrip('/').replace('/', '-') + '.html'
    return path.rsplit('/', 1)[-1]


def route(path=''):
    return BASE + site_file(path) if path else BASE


def absolute(path=''):
    return ORIGIN + route(path)


def date_label(value):
    return f'{value.day} {value:%b %Y}'


def time_tag(value):
    return f'<time datetime="{value.isoformat()}">{date_label(value)}</time>'


def link(label, path, attributes=''):
    return f'<a href="{escape(route(path))}" {attributes}>{escape(label)}</a>'


def ext(label, url, attributes=''):
    return f'<a href="{escape(url)}" {attributes}>{escape(label)}</a>'


def brand():
    return f'<a class="brand" href="{BASE}" aria-label="IGNITE home"><img src="{route("assets/ignite-mark.svg")}" width="64" height="64" alt="">IGNITE</a>'


def layout(title, detail, path, body, active='', og_image='', article=None, noindex=False, scripts=()):
    canonical = absolute(path)
    display_title = f'{title} | IGNITE' if title else f'IGNITE | {TAGLINE}'
    tabs = [('', 'Home'), *((slug + '/', values[1]) for slug, values in SECTIONS.items()), ('magazine/', 'Magazine')]
    tab_html = []
    for href, name in tabs:
        current = ' aria-current="page"' if href == active else ''
        cls = ' class="mag-link"' if href == 'magazine/' else ''
        tab_html.append(link(name, href, current + cls))
    labels = [
        ('About', 'about/'), ('Editorial standards', 'standards/'), ('Corrections', 'corrections/'),
        ('Privacy', 'privacy/'), ('Contact', 'contact/'), ('Image credits', 'credits/'), ('RSS', 'rss.xml'),
    ]
    functions = ''.join(f'<script src="{route("assets/" + script)}" defer></script>' for script in ('site.js', *scripts))
    metadata = ''
    if article:
        schema = {
            '@context': 'https://schema.org', '@type': 'NewsArticle' if article['kind'] == 'news' else 'Article',
            'headline': article['title'], 'description': detail, 'mainEntityOfPage': canonical,
            'datePublished': article['date'].isoformat(), 'inLanguage': 'en-KE',
            'image': [absolute(og_image)] if og_image else [],
            'author': {'@type': 'Organization', 'name': article['byline'], 'url': absolute('about/')},
            'publisher': {'@type': 'Organization', 'name': 'IGNITE', 'url': absolute()},
            'articleSection': SECTIONS[article['category']][0],
        }
        payload = json.dumps(schema, ensure_ascii=False).replace('<', '\\u003c')
        metadata = f'<meta property="article:published_time" content="{article["date"].isoformat()}"><script type="application/ld+json">{payload}</script>'
    page_type = 'article' if article else 'website'
    index = '<meta name="robots" content="noindex,follow">' if noindex else ''
    og = (f'<meta property="og:image" content="{absolute(og_image)}"><meta name="twitter:card" content="summary_large_image">'
          if og_image else '<meta name="twitter:card" content="summary">')
    combined_tabs = ''.join(tab_html)
    footer_links = ''.join(link(name, href) for name, href in labels)
    return f'''<!doctype html>
<html lang="en-KE">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(display_title)}</title>
<meta name="description" content="{escape(detail)}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" type="application/rss+xml" title="IGNITE RSS" href="{route('rss.xml')}">
<link rel="icon" href="{route('assets/ignite-mark.svg')}" type="image/svg+xml">
<meta property="og:site_name" content="IGNITE">
<meta property="og:title" content="{escape(display_title)}">
<meta property="og:description" content="{escape(detail)}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="{page_type}">
{og}{metadata}{index}
<script src="{route('assets/theme.js')}"></script>
<link rel="stylesheet" href="{route('assets/site.css')}">
{functions}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
<div class="utility wrap">
<span>Rongo, Kenya <span aria-hidden="true">·</span> {LAUNCH_DATE:%A}, {date_label(LAUNCH_DATE)}</span>
<div class="utility-controls">
<a href="{route('search/')}">{ICON_SEARCH} Search</a>
<button type="button" data-theme-toggle aria-pressed="false">{ICON_THEME}<span data-theme-label>Dark mode</span></button>
</div>
</div>
<div class="mast wrap">{brand()}<p class="tagline">{TAGLINE}</p></div>
<nav class="nav" aria-label="Main navigation"><div class="wrap">
<button type="button" class="menu-button" aria-controls="sections" aria-expanded="false" data-menu-toggle>☰ Sections</button>
<div id="sections" class="menu-links">{combined_tabs}</div>
</div></nav>
</header>
<main id="main" class="wrap">{body}</main>
<footer class="footer"><div class="wrap">
<div class="footer-top"><div>{brand()}<p>Student-led digital publishing in Rongo, Kenya.</p></div>
<nav aria-label="Publication information">{footer_links}</nav></div>
<p>© {LAUNCH_DATE.year} IGNITE Media. Individual photographs retain their stated licences.</p>
</div></footer>
</body>
</html>'''


def page(path, title, detail, body, **kwargs):
    dest = ROOT / site_file(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(layout(title, detail, path, body, **kwargs))
    if not kwargs.get('noindex'):
        ROUTES[path] = kwargs.get('article', {}).get('date') if kwargs.get('article') else None


def breadcrumbs(*items):
    cells = [f'<li>{link("Home", "")}</li>']
    cells.extend(f'<li>{link(label, url) if url else escape(label)}</li>' for label, url in items)
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{"".join(cells)}</ol></nav>'


def heading(title, text='', kicker=''):
    label = f'<p class="kicker">{escape(kicker)}</p>' if kicker else ''
    return f'<header class="page-heading">{label}<h1>{escape(title)}</h1><p class="dek">{escape(text)}</p></header>'


def block_heading(title, more=None):
    a = link(more[0] + ' →', more[1]) if more else ''
    return f'<header class="block-heading"><h2>{escape(title)}</h2>{a}</header>'


def photo(key, css='story-picture', lazy=True, decorative=False):
    alt = '' if decorative else MEDIA[key][0]
    loading = 'loading="lazy"' if lazy else 'fetchpriority="high"'
    return f'<img class="{css}" src="{route("assets/media/" + key + ".webp")}" alt="{escape(alt)}" {loading} decoding="async">'


def image_figure(key):
    alt, caption, creator, source_url, licence, licence_url = MEDIA[key]
    credit = f'{ext(creator, source_url)} / {ext(licence, licence_url)}'
    return f'<figure class="article-image">{photo(key, css="", lazy=False)}<figcaption>{escape(caption)}. {credit}. Resized and cropped for display.</figcaption></figure>'


def load_articles():
    articles = []
    for file in sorted(CONTENT.glob('*.article.md')):
        front, body = file.read_text().strip().split('\n\n', 1)
        item = dict(line.split(': ', 1) for line in front.splitlines())
        item['slug'] = file.name.removesuffix('.article.md')
        item['path'] = f'stories/{item["slug"]}/'
        item['body'] = body
        item['date'] = date.fromisoformat(item['date'])
        item['sources'] = item['sources'].split()
        item['read'] = max(1, (len(body.split()) + 179) // 180)
        item['byline'] = item.get('byline', 'IGNITE ' + DESKS[item['category']])
        for key in item['sources']:
            label, url = SOURCES[key]
            assert urlparse(url).scheme == 'https', f'Invalid source for {file.name}'
        if item.get('image'):
            assert item['image'] in MEDIA
        assert re.fullmatch(r'[a-z\d-]+', item['slug'])
        articles.append(item)
    return sorted(articles, key=lambda item: (item['date'], item.get('rank', '').zfill(4), item['slug']), reverse=True)


def kicker(item):
    name = SECTIONS[item['category']][0]
    return f'{name} · {KINDS[item["kind"]]}'


def byline(item):
    return f'<p class="byline"><span>{escape(item["byline"])}</span>{time_tag(item["date"])}<span>· {item["read"]} min read</span></p>'


def story_card(item, use_picture=True, searchable=False, level=3):
    name = item['title']
    href = item['path']
    image = ''
    if use_picture and item.get('image'):
        image = f'<a class="image-link" href="{route(href)}" aria-label="{escape(name)}">{photo(item["image"], decorative=True)}</a>'
    attributes = ''
    if searchable:
        keywords = ' '.join((name, item['dek'], item['body'], SECTIONS[item['category']][0]))
        attributes = f' data-result data-category="{item["category"]}" data-keywords="{escape(keywords)}"'
    return f'<article class="story-card"{attributes}>{image}<p class="kicker">{escape(kicker(item))}</p><h{level}>{link(name, href)}</h{level}><p class="dek">{escape(item["dek"])}</p>{byline(item)}</article>'


def brief(item, daily=False):
    css = 'daily' if daily else 'brief'
    return f'<article class="{css}"><p class="kicker">{escape(kicker(item))}</p><h3>{link(item["title"], item["path"])}</h3>{time_tag(item["date"]) if daily else ""}</article>'


def mini_markdown(body):
    parts = []
    for block in body.strip().split('\n\n'):
        block = block.strip()
        if block.startswith('## '):
            parts.append(f'<h2>{escape(block[3:])}</h2>')
        elif block:
            parts.append(f'<p>{escape(" ".join(block.splitlines()))}</p>')
    return '\n'.join(parts)


def article_page(item, others):
    department = item['category']
    url = absolute(item['path'])
    message = item['title'] + ' | IGNITE'
    social = [
        ('WhatsApp', 'https://wa.me/?' + urlencode({'text': message + ' ' + url})),
        ('LinkedIn', 'https://www.linkedin.com/sharing/share-offsite/?' + urlencode({'url': url})),
        ('Facebook', 'https://www.facebook.com/sharer/sharer.php?' + urlencode({'u': url})),
        ('Email', 'mailto:?' + urlencode({'subject': message, 'body': url})),
    ]
    share_links = ''.join(ext(name, path, 'class="btn quiet" rel="noopener noreferrer"') for name, path in social)
    sources = ''.join(f'<li>{ext(*SOURCES[key])}</li>' for key in item['sources'])
    related = [other for other in others if other['slug'] != item['slug'] and other['category'] == department][:3]
    if len(related) < 3:
        related.extend(other for other in others if other['category'] != department and other['slug'] not in [r['slug'] for r in related])
    picture = image_figure(item['image']) if item.get('image') else ''
    method = ('IGNITE desk research. This piece interprets the evidence and is published as opinion.' if item['kind'] == 'opinion'
              else 'Produced by the IGNITE desk using the published sources below.')
    title = escape(item['title'])
    body = f'''
{breadcrumbs((SECTIONS[department][0], department + '/'), (item['title'], ''))}
<div class="article-layout"><article>
<header class="article-head"><p class="kicker">{escape(kicker(item))}</p><h1>{title}</h1>
<p class="dek">{escape(item['dek'])}</p>{byline(item)}</header>
{picture}<div class="article-columns">
<p class="method">{method}</p>
<div class="copy">{mini_markdown(item['body'])}</div>
<section class="sources" aria-label="Sources"><h2>Sources</h2><ul>{sources}</ul></section>
<section class="share" aria-label="Share this article"><p class="kicker">Share this article</p><div class="actions">{share_links}
<button type="button" class="btn quiet" data-copy-link>Copy link</button></div><p data-share-status role="status"></p></section>
</div></article></div>
<section class="block">{block_heading('Related coverage')}<div class="story-grid">{''.join(story_card(other) for other in related[:3])}</div></section>'''
    image = f'assets/media/{item["image"]}.webp' if item.get('image') else 'assets/social.png'
    page(item['path'], item['title'], item['dek'], body, active=department + '/', og_image=image, article=item)


def magazine_card(edition):
    cover = f'<img src="{route(edition["cover"])}" width="480" height="621" alt="Original IGNITE cover, {escape(edition["edition"])}" loading="lazy">'
    body = f'''<section class="mag-feature">{cover}<div><p class="kicker">{escape(edition['edition'])} · Cover date {date_label(edition['date'])}</p>
<h2>{escape(edition['title'])}</h2><p>{escape(edition['description'])}</p><div class="actions">
{link('Read magazine →', edition['path'], 'class="btn light"')}
{link('All editions', 'magazine/', 'class="btn"') if edition.get('show_archive') else ''}</div></div></section>'''
    return body


def magazine_page(edition):
    path = edition['path']
    pages = edition['pages']
    pdf = edition['pdf']
    base = BASE + edition['page_base'].rsplit('/', 1)[-1]
    title = edition['title'] + ' · ' + edition['edition']
    body = f'''{breadcrumbs(('Magazine', 'magazine/'), (edition['edition'], ''))}
{heading(edition['title'], f"Cover date {date_label(edition['date'])} · {pages} pages", edition['edition'])}
<section class="reader" data-reader data-pages="{pages}" data-page-base="{base}" aria-label="Online magazine reader">
<div class="reader-controls">
<div class="group" role="group" aria-label="Page navigation"><button data-action="prev" type="button" aria-label="Previous page">Previous</button>
<label for="page-number">Page</label><input data-page id="page-number" type="number" min="1" max="{pages}" value="1">
<output for="page-number" data-page-status aria-live="polite">of {pages}</output>
<button data-action="next" type="button" aria-label="Next page">Next ›</button></div>
<div class="group" role="group" aria-label="Zoom"><button data-action="out" type="button" aria-label="Zoom out">−</button>
<output data-zoom-status aria-live="polite">100%</output>
<button data-action="in" type="button" aria-label="Zoom in">+</button><button data-action="fit" type="button">Fit width</button></div>
<div class="group"><button data-action="full" type="button" aria-pressed="false">Full screen</button>
{link('Download PDF', pdf, 'class="btn" download')}</div></div>
<p class="reader-links">{link('Open original tagged PDF', pdf)} · The original PDF also provides selectable text.</p>
<p class="reader-links" data-page-error role="status" hidden>Page preview unavailable. Open the original PDF to read this page.</p>
<div class="reader-canvas" tabindex="0" role="region" aria-label="Magazine page preview">
<img data-page-image src="{base}page-01.webp" width="1714" height="2218" alt="IGNITE magazine, original page 1 of {pages}.">
</div>
<noscript><p class="reader-links">Open or download the original PDF from the links above to read all pages.</p></noscript></section>'''
    page(path, title, edition['description'], body, active='magazine/', og_image=edition['cover'], scripts=('reader.js',))


def build_home(articles, edition):
    slugs = {item['slug']: item for item in articles}
    lead = slugs['kenya-growth-better-jobs']
    briefs = [slugs[slug] for slug in ('kenya-inflation-november-2026', 'kenya-coffee-auction-volume', 'erasmus-mundus-joint-masters')]
    featured = [slugs[slug] for slug in ('kenya-mobile-sim-growth', 'kenya-tea-auction-volumes', 'recognition-of-prior-learning')]
    shown = {item['slug'] for item in [lead, *briefs, *featured]}
    latest = [item for item in articles if item['slug'] not in shown and item['category'] != 'analysis'][:6]
    analyses = [item for item in articles if item['category'] == 'analysis'][:3]
    picture = photo(lead['image'], lazy=False, decorative=True)
    lead_url = route(lead['path'])
    section_labels = '<span>Kenya, East Africa &amp; the world</span>'
    body = f'''
<div class="intro"><p class="kicker">The lead</p>{section_labels}</div>
<div class="hero">
<article class="lead"><a href="{lead_url}" class="image-link" aria-label="{escape(lead['title'])}">{picture}</a>
<div><p class="kicker">{escape(kicker(lead))}</p><h1>{link(lead['title'], lead['path'])}</h1>
<p class="dek">{escape(lead['dek'])}</p>{byline(lead)}</div></article>
<aside class="briefs" aria-label="Top stories"><h2>Top stories</h2>{''.join(brief(item) for item in briefs)}</aside></div>
<section class="block">{block_heading('Featured stories', ('Browse all stories', 'search/'))}
<div class="story-grid">{''.join(story_card(item) for item in featured)}</div></section>
<div class="bottom-grid"><section class="block">{block_heading('Latest stories', ('All stories', 'search/'))}{''.join(brief(item, daily=True) for item in latest)}</section>
<div><aside class="ad-slot" aria-label="Demonstration advertisement"><strong>Advertisement</strong><span>Demonstration placement</span></aside>
<section class="block">{block_heading('Opinion & Analysis', ('View section', 'analysis/'))}{''.join(brief(item) for item in analyses)}</section></div></div>
{magazine_card({**edition, 'show_archive': True})}'''
    page('', '', SUMMARY, body, og_image='assets/media/nairobi.webp')


def categories(articles):
    for slug, (label, short, detail) in SECTIONS.items():
        chosen = [item for item in articles if item['category'] == slug]
        body = f'''{breadcrumbs((label, ''))}{heading(label, detail)}
<div class="story-grid category-stories">{''.join(story_card(item, level=2) for item in chosen)}</div>'''
        pictured = next((item for item in chosen if item.get('image')), None)
        image = f'assets/media/{pictured["image"]}.webp' if pictured else 'assets/social.png'
        page(slug + '/', label, detail, body, active=slug + '/', og_image=image)
    options = ''.join(f'<option value="{key}">{escape(label)}</option>' for key, (label, _, _) in SECTIONS.items())
    body = f'''{breadcrumbs(('Search', ''))}{heading('Search IGNITE', 'Find stories by subject or section.')}
<form class="search-form" role="search" aria-label="Search the publication" data-search>
<label>Keywords<input type="search" name="q" placeholder="Coffee, AI, internships…"></label>
<label for="search-section">Section<select id="search-section" name="category"><option value="">All sections</option>{options}</select></label>
<button class="btn" type="submit">Search</button></form>
<noscript><p>Search filters require JavaScript. All stories are listed below.</p></noscript>
<p class="result-status" role="status" data-result-status>{len(articles)} stories</p>
<div class="story-grid category-stories">{''.join(story_card(item, use_picture=False, searchable=True, level=2) for item in articles)}</div>'''
    page('search/', 'Search', 'Search stories across IGNITE’s editorial desks.', body, active=None, noindex=True)


def information_pages():
    info = {
        'about': ('About IGNITE', 'A student-led digital publication from Rongo, Kenya.', [
            ('Our coverage', 'IGNITE follows enterprise, jobs, business, technology and food systems. It is a student-led project for the Internet and Electronic Publishing course at Rongo University. The university does not own, operate or endorse IGNITE.'),
            ('The newsroom', 'Website pieces use editorial desk bylines and identify their reporting method. The standalone magazine retains the credits printed in the original edition.'),
        ]),
        'standards': ('Editorial standards', 'How IGNITE writes, sources and labels its work.', [
            ('Sourcing', 'We identify and link to underlying documents where available. Figures carry their reporting period, and estimates, projections and official statements are identified as such. We distinguish desk research, analysis, opinion and service guides.'),
            ('Photography', 'File photos are labelled on article pages. Where we use licensed images, the photographer and the applicable licence are identified. We also distinguish a figure or illustration from a documentary photo.'),
            ('Advertising', 'Demonstration advertising placements model the page layout for the course. They do not represent purchases or endorsements. Editorial decisions are made independently.'),
        ]),
        'corrections': ('Corrections policy', 'How to flag an error in an IGNITE story.', [
            ('Reporting an error', f'Use {link("our contact page", "contact/")} and include the article URL, the disputed passage and any supporting source. Please leave personal information out of public submissions.'),
            ('Updating the record', 'Material errors should receive a dated correction on the article page that explains what changed. Minor copy edits can be made without a notice. Corrections in the magazine can be recorded alongside its archive entry, preserving the original edition.'),
        ]),
        'privacy': ('Privacy', 'How the site handles visitor information.', [
            ('Site features', 'IGNITE does not run its own accounts, subscriptions, analytics or advertising trackers. Theme preferences can be stored in your browser. Search terms are processed on the page and may appear in the address bar and browser history.'),
            ('Hosting and other services', f'GitHub Pages hosts the site and handles ordinary web requests under the {ext("GitHub Privacy Statement", "https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement")}. External links and sharing buttons open services with their own privacy terms.'),
        ]),
        'contact': ('Contact IGNITE', 'Send a correction, question or rights request.', [
            ('Public feedback', f'Use the {ext("IGNITE repository issue tracker", REPO + "/issues")} for website feedback and non-confidential corrections. GitHub requires sign-in to post. Published issues can be read by other people.'),
            ('Private information', 'Keep personal information, confidential material and supporting documents you cannot share publicly out of repository issues.'),
        ]),
    }
    for slug, (title, detail, entries) in info.items():
        content = ''.join(f'<h2>{escape(name)}</h2><p>{text}</p>' for name, text in entries)
        page(slug + '/', title, detail, breadcrumbs((title, '')) + heading(title, detail) + f'<div class="copy legal">{content}</div>', active=None)
    credits = ''.join(f'<li>{escape(caption)}. {ext(creator, source)} / {ext(licence, license_url)}. Resized and cropped for display.</li>'
                      for _, caption, creator, source, licence, license_url in MEDIA.values())
    text = ('<h2>Website photography</h2><ul>' + credits + '</ul><h2>Brand and magazine</h2>'
            '<p>The IGNITE web mark was created for this project. The original cover and page previews are rendered from the supplied IGNITE PDF. Individual credits for the original magazine appear on its pages.</p>')
    page('credits/', 'Image credits', 'Sources and licences for photography on IGNITE.',
         breadcrumbs(('Image credits', '')) + heading('Image credits') + f'<div class="copy legal">{text}</div>', active=None)
    page('404.html', 'Page not found', 'The requested page could not be found.',
         heading('Page not found', 'The address may have changed.') + f'<p class="block">{link("Return to IGNITE", "")} · {link("Search stories", "search/")}</p>',
         active=None, noindex=True)


def feeds(articles):
    atom = 'http://www.w3.org/2005/Atom'
    ET.register_namespace('atom', atom)
    root = ET.Element('rss', version='2.0')
    channel = ET.SubElement(root, 'channel')
    for name, value in [('title', 'IGNITE'), ('link', absolute()), ('description', SUMMARY), ('language', 'en-KE')]:
        ET.SubElement(channel, name).text = value
    ET.SubElement(channel, f'{{{atom}}}link', href=absolute('rss.xml'), rel='self', type='application/rss+xml')
    for story in articles:
        item = ET.SubElement(channel, 'item')
        pub_date = datetime.combine(story['date'], datetime.min.time(), tzinfo=timezone.utc)
        for name, value in [
            ('title', story['title']), ('link', absolute(story['path'])), ('guid', absolute(story['path'])),
            ('description', story['dek']), ('pubDate', format_datetime(pub_date, usegmt=True)),
            ('category', SECTIONS[story['category']][0]),
        ]:
            ET.SubElement(item, name).text = value
    ET.indent(root)
    ET.ElementTree(root).write(ROOT / 'rss.xml', xml_declaration=True, encoding='utf-8')
    urls = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for path, date_value in sorted(ROUTES.items()):
        child = ET.SubElement(urls, 'url')
        ET.SubElement(child, 'loc').text = absolute(path)
        if date_value:
            ET.SubElement(child, 'lastmod').text = date_value.isoformat()
    ET.indent(urls)
    ET.ElementTree(urls).write(ROOT / 'sitemap.xml', xml_declaration=True, encoding='utf-8')


def build():
    articles = load_articles()
    editions = []
    for file in sorted(CONTENT.glob('*.edition.json')):
        edition = json.loads(file.read_text())
        edition.update(path=f'magazine/{file.name.removesuffix(".edition.json")}/', date=date.fromisoformat(edition['cover_date']))
        editions.append(edition)
    editions.sort(key=lambda edition: edition['date'], reverse=True)
    build_home(articles, editions[0])
    categories(articles)
    for item in articles:
        article_page(item, articles)
    detail = 'Read the complete standalone digital editions of IGNITE.'
    cards = ''.join(magazine_card(edition) for edition in editions)
    page('magazine/', 'Magazine archive', detail, breadcrumbs(('Magazine', '')) + heading('Magazine archive', detail) + cards,
         active='magazine/', og_image=editions[0]['cover'])
    for edition in editions:
        magazine_page(edition)
    information_pages()
    feeds(articles)
    print(f'Built {len(articles)} articles, {len(editions)} magazine editions, and {len(ROUTES)} sitemap URLs.')


if __name__ == '__main__':
    build()
