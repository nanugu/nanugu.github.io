"""Make compact, captioned contact sheets to review *all* figures in each paper.

This is an editorial aid. A person should choose the result or hardware image;
figure order is deliberately not used as a ranking signal.
"""

import io
import json
import re
import urllib.request
from pathlib import Path

import fitz
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'figure-review'
AGENT = 'nanugu-publication-figure-review/1.0 (nanugu@gsu.edu)'
CAPTION = re.compile(r'^\s*(?:Fig(?:ure)?\.?\s*)(\d{1,2})(?:\s*[.:–-]|\s{2,})', re.I)
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
SMALL = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': AGENT})
    with urllib.request.urlopen(req, timeout=45) as response:
        return response.read(60_000_000)


def candidates(document):
    result = []
    seen = set()
    for page_number, page in enumerate(document):
        for block in page.get_text('blocks'):
            if len(block) < 5 or not isinstance(block[4], str):
                continue
            caption = ' '.join(block[4].split())
            match = CAPTION.match(caption)
            if not match:
                continue
            number = int(match.group(1))
            if number in seen or number > 30 or page_number > 60:
                continue
            seen.add(number)
            result.append({'figure': number, 'page': page_number + 1,
                           'caption': caption[:360],
                           'bbox': [round(v, 1) for v in block[:4]]})
    return sorted(result, key=lambda x: x['figure'])


def contact_sheet(paper, document, figures):
    figures = figures[:15]
    w, h = 420, 610
    columns = 3
    rows = (len(figures) + columns - 1) // columns
    sheet = Image.new('RGB', (w * columns, h * rows), '#f3f5f1')
    draw = ImageDraw.Draw(sheet)
    for index, item in enumerate(figures):
        x, y = (index % columns) * w, (index // columns) * h
        page = document[item['page'] - 1]
        pix = page.get_pixmap(matrix=fitz.Matrix(0.8, 0.8), alpha=False)
        img = Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')
        img.thumbnail((w - 18, 455), Image.Resampling.LANCZOS)
        sheet.paste(img, (x + (w - img.width) // 2, y + 9))
        draw.text((x + 12, y + 466), f'FIG {item["figure"]}  ·  PDF PAGE {item["page"]}', fill='#183942', font=FONT)
        words = item['caption']
        lines = []
        while words and len(lines) < 5:
            fragment = words[:58]
            split = fragment.rfind(' ') if len(words) > 58 else len(words)
            if split < 25: split = 58
            lines.append(words[:split])
            words = words[split:].lstrip()
        for n, line in enumerate(lines):
            draw.text((x + 12, y + 494 + n * 20), line, fill='#40565c', font=SMALL)
    sheet.save(OUT / f'{paper["id"]}.webp', 'WEBP', quality=69, method=5)


def main():
    OUT.mkdir(exist_ok=True)
    papers = json.loads((ROOT / 'data/publications.json').read_text())
    index = []
    for count, paper in enumerate(papers, 1):
        url = paper.get('pdf_source') or ''
        record = {'id': paper['id'], 'title': paper['title'], 'doi': paper['doi'],
                  'source': url, 'figures': []}
        try:
            if not url or 'doi.org/' in url or 'link.springer.com/article/' in url or 'chara.gsu.edu/files/2025Meeting/' in url:
                raise ValueError('existing selected image; no paper PDF in manifest')
            pdf = fetch(url)
            if not pdf.startswith(b'%PDF'):
                raise ValueError('source is not a PDF')
            document = fitz.open(stream=pdf, filetype='pdf')
            figures = candidates(document)
            record['figures'] = figures
            if figures:
                contact_sheet(paper, document, figures)
            else:
                raise ValueError('no figure captions parsed')
            print(f'{count:02}/{len(papers)} {paper["id"]} {len(figures)} figures {paper["title"][:55]}', flush=True)
        except Exception as error:
            record['error'] = str(error)[:140]
            print(f'{count:02}/{len(papers)} {paper["id"]} SKIP: {record["error"]}', flush=True)
        index.append(record)
        (OUT / 'index.json').write_text(json.dumps(index, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
