"""Fetch open paper PDFs and render one figure thumbnail per journal article.

Run in GitHub Actions, where public publisher and arXiv PDFs are reachable.
The manifest records the original DOI, the PDF used, and the selected figure.
"""

import argparse
import base64
import difflib
import io
import json
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import fitz
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / 'scripts/publications_seed.json'
OUTPUT = ROOT / 'assets/publications'
DATA = ROOT / 'data/publications.json'
AGENT = 'nanugu-journal-gallery/1.0 (nanugu@gsu.edu)'
FIGURE_OVERRIDES = {
    '10.3847/1538-3881/ae9878': 'assets/limb-darkening-figure-5.png',
    '10.3847/1538-3881/ae505c': 'assets/chara-dual-field.webp',
    '10.1117/1.jatis.12.1.015008': 'assets/chara-delay-lines.webp',
    '10.3847/2041-8213/ad736c': 'assets/rw-cep-rebrightening.png',
    '10.3847/1538-3881/ace59d': 'assets/rw-cep-2023-figure-5.jpg',
    '10.3847/1538-4357/acd1e6': 'assets/ac-her-orbit-figure-2.png',
    '10.3847/1538-3881/aba957': 'assets/mirc-x-figure-2.webp',
}
# Source pages and crops for layouts where the automatic caption detector does
# not isolate the figure. Coordinates are in PDF points.
CURATED_FIGURES = {
    '10.3847/1538-3881/ae0648': ('https://arxiv.org/pdf/2509.10451', 7, (50, 52, 580, 407), 'Figure 1, CHARA optical path'),
    '10.1093/mnras/stae2522': ('https://chara.gsu.edu/files/2025Meeting/01_GIES.pdf', 19, (500, 145, 945, 455), 'CHARA meeting plot · Vega fringes'),
    '10.3847/1538-4357/ad13ec': ('https://arxiv.org/pdf/2312.08252', 12, (45, 50, 570, 315), 'Figure 1, binary orbit'),
    '10.1051/0004-6361/202245813': ('https://arxiv.org/pdf/2306.06240', 3, (52, 54, 300, 315), 'Figure 3, reconstructed MIRC-X image'),
    '10.1126/science.aba4633': ('https://arxiv.org/pdf/2004.01204', 19, (66, 4, 1120, 1028), 'Figure 1, GW Orionis disk'),
    '10.24840/2183-6493_001.002_0006': ('https://journalsojs3.fe.up.pt/index.php/upjeng/article/download/2183-6493_001.002_0006/35/97', 2, (75, 389, 520, 590), 'Figure 1, control system'),
}
SPRINGER_FIGURE = 'https://media.springernature.com/lw1200/springer-static/image/art%3A10.1007%2Fs12596-012-0112-y/MediaObjects/12596_2012_112_Fig4_HTML.gif'


def request(url, limit=55_000_000):
    req = urllib.request.Request(url, headers={'User-Agent': AGENT,
                                                'Accept': 'application/pdf,application/json,application/atom+xml,*/*'})
    with urllib.request.urlopen(req, timeout=35) as response:
        data = response.read(limit + 1)
        if len(data) > limit:
            raise ValueError('download exceeded size limit')
        return data


def normalized(value):
    value = unicodedata.normalize('NFKD', value or '').casefold()
    return re.sub('[^a-z0-9]+', ' ', value).strip()


def similarity(a, b):
    a, b = normalized(a), normalized(b)
    return difflib.SequenceMatcher(None, a, b).ratio()


def query_openalex(paper):
    doi = paper.get('doi')
    if doi:
        try:
            url = 'https://api.openalex.org/works/https://doi.org/' + urllib.parse.quote(doi, safe='/')
            return json.loads(request(url, 3_000_000))
        except Exception as error:
            print('OpenAlex DOI lookup:', str(error)[:100], flush=True)
    url = 'https://api.openalex.org/works?search=' + urllib.parse.quote(paper['title']) + '&per_page=5'
    results = json.loads(request(url, 4_000_000)).get('results', [])
    results = [x for x in results if any('anugu' in (a['author'].get('display_name') or '').lower()
                for a in x.get('authorships', []))]
    if not results:
        return None
    choice = max(results, key=lambda x: similarity(paper['title'], x.get('title')))
    return choice if similarity(paper['title'], choice.get('title')) >= .72 else None


def search_arxiv(title):
    # The Atom API returns original records; reject unrelated title matches.
    terms = ' '.join(normalized(title).split()[:8])
    url = 'https://export.arxiv.org/api/query?search_query=ti:' + urllib.parse.quote(terms) + '&start=0&max_results=5'
    try:
        root = ET.fromstring(request(url, 1_000_000))
        atom = '{http://www.w3.org/2005/Atom}'
        matches = []
        for entry in root.findall(atom + 'entry'):
            name = ' '.join((entry.findtext(atom + 'title') or '').split())
            link = entry.findtext(atom + 'id') or ''
            if 'arxiv.org' in link:
                matches.append((similarity(title, name), link.replace('/abs/', '/pdf/').replace('http://', 'https://')))
        if matches and max(matches)[0] >= .70:
            return max(matches)[1]
    except Exception as error:
        print('arXiv lookup:', str(error)[:90], flush=True)
    return None


def pdf_candidates(paper, work):
    locations = (work or {}).get('locations') or []
    urls = [x.get('pdf_url') for x in locations if x.get('pdf_url')]
    best = (work or {}).get('best_oa_location') or {}
    if best.get('pdf_url'):
        urls.append(best['pdf_url'])
    doi = paper.get('doi') or ''
    if doi.startswith(('10.3847/', '10.1088/')):
        urls.append('https://iopscience.iop.org/article/' + doi + '/pdf')
    arxiv = search_arxiv(paper['title']) if not any('arxiv.org' in u for u in urls) else None
    if arxiv:
        urls.insert(0, arxiv)
    unique = list(dict.fromkeys(urls))
    return sorted(unique, key=lambda u: (0 if 'arxiv.org' in u else 1,
                                          1 if 'aanda.org' in u else 0))


def caption_candidates(document):
    found = []
    pattern = re.compile(r'\b(?:Fig(?:ure)?\.?\s*)(\d{1,2})[\.:\s]')
    for page_number in range(min(len(document), 8)):
        page = document[page_number]
        for block in page.get_text('blocks'):
            if len(block) < 5 or not isinstance(block[4], str):
                continue
            text = ' '.join(block[4].split())
            match = pattern.search(text[:75])
            if match and ('Fig' in text[:10] or 'Figure' in text[:10]):
                # Captions may share a block with a preceding short phrase.
                found.append((int(match.group(1)), page_number, fitz.Rect(block[:4])))
    return found


def crop_figure(document, wanted=None):
    captions = caption_candidates(document)
    choices = sorted(captions, key=lambda x: (0 if wanted and x[0] == wanted else 1,
                                              0 if x[0] == 1 else 1, x[1]))
    for number, page_number, caption in choices[:8]:
        page = document[page_number]
        # Figure art is directly above its caption in the same column.
        width = page.rect.width
        if caption.width > width * .67:
            x0, x1 = 26, width - 26
        elif caption.x0 >= width * .48:
            x0, x1 = width * .49, width - 22
        else:
            x0, x1 = 24, width * .51
        top = max(28, caption.y0 - min(290, page.rect.height * .44))
        bottom = caption.y0 - 5
        # A long prose paragraph immediately before a figure is not part of
        # its artwork. Keep short labels and axis text inside the crop.
        for block in page.get_text('blocks'):
            if len(block) < 5 or not isinstance(block[4], str):
                continue
            bounds = fitz.Rect(block[:4])
            words = ' '.join(block[4].split())
            if (top < bounds.y1 < bottom - 80 and len(words) > 190
                    and bounds.x0 < x1 and bounds.x1 > x0
                    and not re.match(r'^(?:Fig(?:ure)?\.?\s*\d+)', words)):
                top = max(top, bounds.y1 + 5)
        if bottom - top < 100:
            continue
        clip = fitz.Rect(x0, top, x1, bottom) & page.rect
        pix = page.get_pixmap(matrix=fitz.Matrix(2.0, 2.0), clip=clip, alpha=False)
        return Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB'), f'Figure {number}', 'PDF crop'

    # Some journals use vector art with captions not identified by text extraction.
    for page_number in range(min(len(document), 7)):
        page = document[page_number]
        boxes = []
        for xref, *_ in page.get_images(full=True):
            for rect in page.get_image_rects(xref):
                area = rect.width * rect.height
                if area > 10_000 and rect.width > 90 and rect.height > 70:
                    boxes.append((area, rect))
        if boxes:
            rect = max(boxes)[1] + (-6, -6, 6, 6)
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), clip=rect & page.rect, alpha=False)
            return Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB'), 'Figure from paper', 'PDF image'
    raise ValueError('no identifiable figure in PDF')


def save_thumb(image, path):
    image = ImageOps.exif_transpose(image).convert('RGB')
    # Keep the complete plot rather than cropping away axes or annotations.
    image.thumbnail((1000, 680), Image.Resampling.LANCZOS)
    image.save(path, 'WEBP', quality=78, method=6)


def curated_figure(doi):
    if doi == '10.1007/s12596-012-0112-y':
        return (Image.open(io.BytesIO(request(SPRINGER_FIGURE))).convert('RGB'),
                'Figure 4, Shack–Hartmann spot pattern', 'Publisher figure image',
                'https://link.springer.com/article/' + doi)
    url, page_number, box, label = CURATED_FIGURES[doi]
    document = fitz.open(stream=request(url), filetype='pdf')
    pix = document[page_number].get_pixmap(matrix=fitz.Matrix(2, 2),
                                           clip=fitz.Rect(box), alpha=False)
    image = Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')
    method = 'Figure from CHARA science meeting' if doi == '10.1093/mnras/stae2522' else 'PDF figure crop'
    return image, label, method, url


def make_contact_sheet(papers, offset=0, part=1):
    cell_w, cell_h = 340, 245
    cols = 3
    sheet = Image.new('RGB', (cols * cell_w, ((len(papers) + cols - 1) // cols) * cell_h), '#f3f2ed')
    draw = ImageDraw.Draw(sheet)
    for i, paper in enumerate(papers):
        x, y = (i % cols) * cell_w, (i // cols) * cell_h
        file = ROOT / (paper.get('image') or '')
        if file.is_file():
            im = Image.open(file).convert('RGB')
            im.thumbnail((320, 190))
            sheet.paste(im, (x + (cell_w-im.width)//2, y + (195-im.height)//2))
        draw.text((x+10, y+198), f'{offset+i+1:02d}  {paper["year"]}  {paper["title"][:37]}', fill='#172b32')
        draw.text((x+10, y+219), (paper.get('figure') or 'NO FIGURE')[:50], fill='#48676c')
    out = io.BytesIO()
    sheet.save(out, format='JPEG', quality=55, optimize=True)
    print(f'CONTACT_SHEET_{part:02d}_BASE64:' + base64.b64encode(out.getvalue()).decode(), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--limit', type=int, default=0)
    parser.add_argument('--contact-sheet', action='store_true')
    parser.add_argument('--overwrite-curated', action='store_true',
                        help='Replace editorial image choices with automatic first-figure crops')
    args = parser.parse_args()
    if DATA.exists() and not args.overwrite_curated:
        existing = json.loads(DATA.read_text())
        if any(paper.get('method') == 'Editorial selection from paper' for paper in existing):
            parser.error('Existing gallery has curated figures; pass --overwrite-curated to replace them')
    papers = json.loads(SEED.read_text())
    if args.limit:
        papers = papers[:args.limit]
    OUTPUT.mkdir(parents=True, exist_ok=True)
    DATA.parent.mkdir(parents=True, exist_ok=True)
    final = []
    for i, seed in enumerate(papers, 1):
        paper = {k: seed[k] for k in ('title', 'year', 'first_author', 'venue', 'doi')}
        paper['id'] = f'p{i:03d}'
        paper['figure'] = ''
        paper['image'] = ''
        paper['pdf_source'] = ''
        try:
            work = query_openalex(seed)
            if work:
                paper['title'] = work.get('title') or paper['title']
                paper['doi'] = paper['doi'] or (work.get('doi') or '').replace('https://doi.org/', '')
                authors = work.get('authorships') or []
                if authors:
                    paper['first_author'] = authors[0].get('author', {}).get('display_name') or paper['first_author']
                source = (work.get('primary_location') or {}).get('source') or {}
                paper['venue'] = source.get('display_name') or paper['venue']
                paper['date'] = work.get('publication_date') or seed.get('date')
            # OpenAlex records the 2015 U.Porto article with a 2018 deposit date.
            if paper['doi'] == '10.24840/2183-6493_001.002_0006':
                paper['date'] = '2015-12-01'
            paper['url'] = ('https://doi.org/' + paper['doi']) if paper['doi'] else ('https://scholar.google.com/scholar?q=' + urllib.parse.quote(paper['title']))
            override = FIGURE_OVERRIDES.get((paper['doi'] or '').lower())
            if (paper['doi'] or '').lower() in (*CURATED_FIGURES, '10.1007/s12596-012-0112-y'):
                image, figure, method, paper['pdf_source'] = curated_figure(paper['doi'].lower())
            elif override and (ROOT / override).is_file():
                image = Image.open(ROOT / override)
                figure = 'Selected paper figure'
                paper['pdf_source'] = paper['url']
                method = 'Author-selected figure'
            else:
                errors = []
                for url in pdf_candidates(paper, work):
                    try:
                        blob = request(url)
                        if not blob.startswith(b'%PDF'):
                            raise ValueError('response is not a PDF')
                        document = fitz.open(stream=blob, filetype='pdf')
                        image, figure, method = crop_figure(document)
                        paper['pdf_source'] = url
                        break
                    except Exception as error:
                        errors.append(f'{urllib.parse.urlsplit(url).netloc}: {str(error)[:55]}')
                else:
                    raise ValueError('; '.join(errors) or 'no public PDF URL')
            target = OUTPUT / f'{paper["id"]}.webp'
            save_thumb(image, target)
            paper['image'] = 'assets/publications/' + target.name
            paper['figure'] = figure
            paper['method'] = method
            print(f'[{i}/{len(papers)}] IMAGE {target.stat().st_size:6d} {figure}: {paper["title"][:82]}', flush=True)
        except Exception as error:
            paper['error'] = str(error)[:280]
            print(f'[{i}/{len(papers)}] MISSING {paper["title"][:72]}: {paper["error"]}', flush=True)
        final.append(paper)
        DATA.write_text(json.dumps(final, ensure_ascii=False, indent=2) + '\n')
        time.sleep(.12)
    final.sort(key=lambda p: p.get('date') or str(p['year']), reverse=True)
    DATA.write_text(json.dumps(final, ensure_ascii=False, indent=2) + '\n')
    print('SUMMARY:', len(final), 'papers,', sum(bool(x['image']) for x in final), 'figures,',
          sum(bool(x.get('doi')) for x in final), 'DOIs', flush=True)
    if args.contact_sheet:
        for part, start in enumerate(range(0, len(final), 18), 1):
            make_contact_sheet(final[start:start+18], start, part)


if __name__ == '__main__':
    main()
