"""Render editorially selected, paper-specific figure candidates for visual QA.

The selection manifest is the durable record of choices; no Figure 1 default is
used here. The outputs remain candidates until the gallery contact sheets have
been inspected. GitHub Actions can fetch arXiv and publisher PDFs.
"""

import io
import json
from pathlib import Path

import fitz
from PIL import Image, ImageDraw, ImageOps

from figure_candidates import candidates, fetch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'curated-review'
SELECT = json.loads((ROOT / 'scripts/figure_selections.json').read_text())
ALT_SOURCES = {
    'p009': 'https://arxiv.org/pdf/2603.09489',
    'p018': 'https://arxiv.org/pdf/2512.05220',
}
MANUAL = {
    # Correct figure selected; isolate the science or hardware panels.
    'p016': (6, (35, 405, 295, 600), 'orbital solution'),
    'p018': (14, (290, 70, 468, 325), 'nova V1674 Her CHARA image panels of Figure 1'),
    'p025': (11, (85, 55, 500, 250), 'SPHERE and ALMA disk images in Figure 8'),
    'p045': (13, (148, 55, 460, 265), 'MYSTIC dewar photograph, Figure 6'),
    'p060': (9, (140, 235, 510, 375), 'stellar surface maps of Figure 3'),
    'p063': (17, (40, 435, 565, 692), 'α Del outer orbit in Figure 10'),
    'p064': (6, (38, 435, 295, 672), 'WR 140 visual orbit'),
    'p071': (3, (307, 175, 558, 370), 'HR 8799 e orbit'),
    'p079': (12, (40, 48, 296, 365), 'BP Cru Brγ spectro-astrometric centroids'),
}


def preview_pages(paper_id, document):
    pages = min(20, len(document))
    width, height = 360, 500
    image = Image.new('RGB', (width * 4, height * ((pages + 3) // 4)), 'white')
    draw = ImageDraw.Draw(image)
    for n in range(pages):
        pix = document[n].get_pixmap(matrix=fitz.Matrix(.55, .55), alpha=False)
        page = Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')
        page.thumbnail((width - 14, height - 38))
        x, y = n % 4 * width, n // 4 * height
        image.paste(page, (x + (width-page.width)//2, y+5))
        draw.text((x+12, y+height-28), f'PDF page {n+1}', fill='black')
    image.save(OUT / f'special-{paper_id}.webp', 'WEBP', quality=75)


def figure_clip(page, figure, previous):
    caption = fitz.Rect(figure['bbox'])
    width = page.rect.width
    if caption.width > width * .65:
        x0, x1 = 30, width - 30
    elif caption.x0 > width * .48:
        x0, x1 = width * .49, width - 26
    else:
        x0, x1 = 26, width * .51
    top_limit = max(32, previous + 8)
    bottom = caption.y0 - 5
    images = []
    for item in page.get_image_info():
        rect = fitz.Rect(item['bbox'])
        if (rect.width * rect.height > 2800 and rect.y1 <= caption.y0 + 4
                and rect.y0 >= top_limit and rect.y1 >= caption.y0 - 490
                and rect.x0 < x1 and rect.x1 > x0):
            images.append(rect)
    if images:
        # Multi-panel reconstructions can be separate PDF images. Include all
        # panels in the current figure's region and allow for axes/labels.
        top = min(r.y0 for r in images) - 16
        left = min(r.x0 for r in images) - 16
        right = max(r.x1 for r in images) + 16
        bottom_image = max(r.y1 for r in images) + 14
        clip = fitz.Rect(max(x0, left), max(top_limit, top),
                         min(x1, right), min(bottom, bottom_image))
        method = 'embedded image and labels'
    else:
        top = max(top_limit, bottom - (590 if caption.width > width*.65 and bottom > 610 else 365))
        clip = fitz.Rect(x0, top, x1, bottom)
        method = 'page figure crop'

    # The photographic panels matter more than the adjacent optical cartoon.
    if figure['id'] == 'p006':
        clip = fitz.Rect(width*.64, max(40, caption.y0-190), width*.94, caption.y0-6)
        method = 'hardware photograph panel of Figure 1'
    elif figure['id'] == 'p070':
        clip = fitz.Rect(width*.11, max(40, caption.y0-170), width*.49, caption.y0-6)
        method = 'C-RED ONE camera photograph panel of Figure 1'
    elif figure['id'] == 'p080':
        clip = fitz.Rect(width*.51, max(40, caption.y0-280), width*.95, caption.y0-6)
        method = 'GRAVITY instrument photograph'
    return clip & page.rect, method


def main():
    OUT.mkdir(exist_ok=True)
    papers = {p['id']: p for p in json.loads((ROOT/'data/publications.json').read_text())}
    report = []
    for paper_id, selected in SELECT.items():
        source = ALT_SOURCES.get(paper_id, papers[paper_id]['pdf_source'])
        row = {'id': paper_id, 'source': source, 'selected': selected}
        try:
            document = fitz.open(stream=fetch(source), filetype='pdf')
            options = candidates(document)
            row['figures'] = [{'number': f['figure'], 'page': f['page'],
                               'caption': f['caption']} for f in options]
            if selected == 0:
                preview_pages(paper_id, document)
                print(paper_id, 'REVIEW', len(options), 'figures', flush=True)
            else:
                if paper_id in MANUAL:
                    page_number, box, method = MANUAL[paper_id]
                    page = document[page_number - 1]
                    clip = fitz.Rect(box) & page.rect
                    item = next((f for f in options if f['figure'] == selected),
                                {'caption': f'Figure {selected}, {method}'})
                else:
                    item = next(f for f in options if f['figure'] == selected)
                    item['id'] = paper_id
                    previous = max([f['bbox'][3] for f in options
                                    if f['page'] == item['page'] and f['bbox'][1] < item['bbox'][1]] or [0])
                    page = document[item['page'] - 1]
                    clip, method = figure_clip(page, item, previous)
                pix = page.get_pixmap(matrix=fitz.Matrix(2.25, 2.25), clip=clip, alpha=False)
                image = Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')
                ImageOps.pad(image, (1000, 680), color='white').save(
                    OUT / f'{paper_id}.webp', 'WEBP', quality=83, method=6)
                row['crop'] = [round(x,1) for x in clip]
                row['method'] = method
                row['caption'] = item['caption']
                print(paper_id, 'Figure', selected, method, flush=True)
        except Exception as error:
            row['error'] = str(error)[:250]
            print(paper_id, 'ERROR', error, flush=True)
        report.append(row)
        (OUT/'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')

    selected_ids = [k for k in SELECT if (OUT/f'{k}.webp').exists()]
    for part, start in enumerate(range(0, len(selected_ids), 30), 1):
        ids = selected_ids[start:start+30]
        w,h = 360, 260
        sheet = Image.new('RGB', (w*3, h*((len(ids)+2)//3)), '#e7ebeb')
        draw = ImageDraw.Draw(sheet)
        for n, paper_id in enumerate(ids):
            frame = Image.open(OUT/f'{paper_id}.webp')
            frame.thumbnail((w-8,h-45))
            x,y = (n%3)*w,(n//3)*h
            sheet.paste(frame,(x+(w-frame.width)//2,y+3))
            draw.text((x+12,y+h-31),f'{paper_id}  Fig {SELECT[paper_id]}  {papers[paper_id]["title"][:31]}',fill='#14313b')
        sheet.save(OUT/f'contact-{part:02d}.webp','WEBP',quality=84)


if __name__ == '__main__':
    main()
