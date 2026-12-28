#!/usr/bin/env python3
"""把 agy 生成的無字圖片疊上對白／旁白，並依分鏡頁組成 PDF（不花模型 token）。
用法（在 storyboard/ 目錄）：
  python3 -I compose.py chap001                 # 疊字 + 產生 PDF
  python3 -I compose.py chap001 --no-pdf        # 只疊字
  python3 -I compose.py chap001 --images DIR    # 指定圖片目錄（預設 images/comic/vol01/chap001）
輸出：
  <圖片目錄>/lettered/<id>.png   疊字後的單格
  <圖片目錄>/../chap001.pdf      每個分鏡頁一頁 A4（150dpi），格子依數量排版
缺圖的格會畫灰底並標出 id，方便看出漏了哪些。
對白類型：說＝白底圓角框；心聲＝淡灰虛線框加括號；旁白＝深色字幕條（放上方）。
"""
import sys, pathlib, yaml
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
FONT_B = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
TC = 3  # ttc 內索引：JP0 KR1 SC2 TC3 HK4
PAGE_W, PAGE_H, MARGIN, GAP = 1240, 1754, 50, 24

def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size, index=TC)

NO_START = set('。，、！？；：）」』】》…—,.!?;:)')   # 這些符號不可出現在行首

def wrap(draw, text, f, maxw):
    lines, cur = [], ''
    for ch in text:
        if draw.textlength(cur + ch, font=f) > maxw and cur and ch not in NO_START:
            lines.append(cur); cur = ch
        else:
            cur += ch
    if cur: lines.append(cur)
    return lines

def box(img, items, where):
    """items: [(kind, text)]；where: 'top' 或 'bottom'。回傳新圖。"""
    img = img.convert('RGBA')
    w, h = img.size
    fs = max(18, w // 34)
    f = font(fs)
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    pad, gap = fs // 2, fs // 3
    maxw = int(w * 0.86) - 2 * pad
    blocks = []
    for kind, text in items:
        t = text if kind != '心聲' else f'（{text}）'
        ls = wrap(d, t, f, maxw)
        bw = max(d.textlength(l, font=f) for l in ls) + 2 * pad
        bh = len(ls) * int(fs * 1.35) + 2 * pad
        blocks.append((kind, ls, int(bw), int(bh)))
    total = sum(b[3] for b in blocks) + gap * (len(blocks) - 1)
    y = int(h * 0.03) if where == 'top' else h - total - int(h * 0.03)
    for kind, ls, bw, bh in blocks:
        x = (w - bw) // 2 if kind == '旁白' else int(w * 0.07) if where == 'bottom' else (w - bw) // 2
        r = fs // 2
        if kind == '旁白':
            d.rectangle([x, y, x + bw, y + bh], fill=(20, 24, 40, 215))
            col = (240, 240, 235, 255)
        elif kind == '心聲':
            d.rounded_rectangle([x, y, x + bw, y + bh], r, fill=(235, 235, 240, 190), outline=(90, 90, 100, 255), width=2)
            col = (50, 50, 60, 255)
        else:
            d.rounded_rectangle([x, y, x + bw, y + bh], r, fill=(255, 255, 255, 235), outline=(20, 20, 20, 255), width=3)
            col = (15, 15, 15, 255)
        ty = y + pad
        for l in ls:
            d.text((x + pad, ty), l, font=f, fill=col)
            ty += int(fs * 1.35)
        y += bh + gap
    return Image.alpha_composite(img, ov).convert('RGB')

def letter(img, panel):
    top, bot = [], []
    for dl in panel.get('dialogue') or []:
        text = str(dl['text']).strip()
        if not text: continue
        who = dl.get('who', '')
        if dl['t'] == '旁白':
            top.append(('旁白', text))
        else:
            bot.append((dl['t'], f'{who}：{text}' if who and dl['t'] == '說' else text))
    if top: img = box(img, top, 'top')
    if bot: img = box(img, bot, 'bottom')
    return img

def placeholder(pid, ratio):
    w, h = (1280, 720) if ratio == '16:9' else (960, 1280)
    im = Image.new('RGB', (w, h), (110, 110, 115))
    ImageDraw.Draw(im).text((20, 20), f'缺圖 {pid}', font=font(36, True), fill=(255, 255, 255))
    return im

def layout(n):
    """回傳每格的 (col, row, colspan)，欄數固定 2。"""
    cells, rows = [], (n + 1) // 2
    for i in range(n):
        r, c = divmod(i, 2)
        if n % 2 and i == n - 1:
            cells.append((0, r, 2))
        else:
            cells.append((c, r, 1))
    return cells, rows

def build_page(images):
    page = Image.new('RGB', (PAGE_W, PAGE_H), (250, 248, 242))
    cells, rows = layout(len(images))
    cw = (PAGE_W - 2 * MARGIN - GAP) // 2
    ch = (PAGE_H - 2 * MARGIN - GAP * (rows - 1)) // rows
    for im, (c, r, span) in zip(images, cells):
        bw = cw * span + GAP * (span - 1)
        s = min(bw / im.width, ch / im.height)
        im2 = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        x0 = MARGIN + c * (cw + GAP) + (bw - im2.width) // 2
        y0 = MARGIN + r * (ch + GAP) + (ch - im2.height) // 2
        page.paste(im2, (x0, y0))
        ImageDraw.Draw(page).rectangle([x0, y0, x0 + im2.width, y0 + im2.height], outline=(30, 30, 30), width=3)
    return page

def run(ch, imgdir, pdf):
    d = yaml.safe_load(open(HERE / f'{ch}.yaml', encoding='utf-8'))
    imgdir = pathlib.Path(imgdir) if imgdir else ROOT / 'images/comic/vol01' / ch
    out = imgdir / 'lettered'; out.mkdir(parents=True, exist_ok=True)
    pages, missing = [], []
    for s in d['sections']:
        for p in s['pages']:
            ims = []
            for q in p['panels']:
                src = imgdir / f"{q['id']}.png"
                if src.exists():
                    im = Image.open(src).convert('RGB')
                else:
                    missing.append(q['id'])
                    im = placeholder(q['id'], '16:9' if q['shot'] in ('遠景', '全景', '全景俯視', '全景仰視', '俯視') else '3:4')
                im = letter(im, q)
                im.save(out / f"{q['id']}.png")
                ims.append(im)
            pages.append(build_page(ims))
    print(f'{ch}: {sum(len(p["panels"]) for s in d["sections"] for p in s["pages"])} 格，缺圖 {len(missing)}')
    if missing: print('  缺：' + ' '.join(missing[:20]) + (' …' if len(missing) > 20 else ''))
    if pdf and pages:
        target = imgdir.parent / f'{ch}.pdf'
        pages[0].save(target, save_all=True, append_images=pages[1:], resolution=150)
        print(f'  PDF：{target}（{len(pages)} 頁）')

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    imgdir = a[a.index('--images') + 1] if '--images' in a else None
    for ch in [x for x in a if x.startswith('chap')]:
        run(ch, imgdir, '--no-pdf' not in a)
