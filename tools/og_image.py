"""Draw the link-preview images (assets/og-image.png and og-image-ar.png).

Usage:  python3 tools/og_image.py FONT_DIR

FONT_DIR must hold these TTFs from Google Fonts (not committed here):
  BricolageGrotesque-ExtraBold.ttf, InstrumentSans-Medium.ttf,
  InstrumentSans-SemiBold.ttf, IBMPlexSansArabic-Regular.ttf,
  IBMPlexSansArabic-SemiBold.ttf
Needs Pillow built with libraqm for the Arabic text.
"""

import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
FD = pathlib.Path(sys.argv[1])
W, H = 1200, 630
INK, SIGNAL, SOFT, MUTED, WHITE = "#14123a", "#6d4aff", "#c9bfff", "#a6a8cc", "#ffffff"
CHIP = "#211e52"


def font(name, size):
    return ImageFont.truetype(str(FD / name), size)


def avatar(size):
    im = Image.open(ROOT / "assets/mohammed.jpg").convert("RGB")
    im = ImageOps.fit(im, (size, size), centering=(0.5, 0.4))
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size * 4, size * 4), fill=255)
    mask = mask.resize((size, size), Image.LANCZOS)
    out = Image.new("RGBA", (size, size))
    out.paste(im, (0, 0), mask)
    return out


def bars(d, x, y, scale=1.0):
    # the site's four-bar mark
    for i, h in enumerate((9, 20, 14, 7)):
        bx = x + i * 7 * scale
        top = y + (20 - h) / 2 * scale
        d.rounded_rectangle((bx, top, bx + 4 * scale, top + h * scale), radius=2 * scale, fill=SIGNAL)


def draw(lang):
    ar = lang == "ar"
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    # soft glow behind the avatar
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    cx = 200 if ar else W - 185
    for r, a in ((300, 18), (230, 26), (170, 34)):
        gd.ellipse((cx - r, 250 - r, cx + r, 250 + r), fill=(109, 74, 255, a))
    img.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(img)

    av = 230
    ax = cx - av // 2
    d.ellipse((ax - 7, 125 - 7, ax + av + 7, 125 + av + 7), fill=SIGNAL)
    img.paste(avatar(av), (ax, 125), avatar(av))

    if not ar:
        x0 = 72
        bars(d, x0, 74, 1.4)
        d.text((x0 + 44, 76), "mohammed-elhaj.github.io", font=font("InstrumentSans-Medium.ttf", 24), fill=MUTED)
        d.text((x0, 150), "Mohammed Elhaj", font=font("BricolageGrotesque-ExtraBold.ttf", 84), fill=WHITE)
        d.text((x0, 272), "AI Engineer", font=font("InstrumentSans-SemiBold.ttf", 40), fill=SOFT)
        d.text((x0, 326), "Arabic voice agents, RAG and evals,", font=font("InstrumentSans-Medium.ttf", 32), fill=WHITE)
        d.text((x0, 366), "shipped to production.", font=font("InstrumentSans-Medium.ttf", 32), fill=WHITE)
        chips = [("+54.5% nDCG@10", "Arabic retrieval"), ("~2.05 s → ~1.2 s", "voice p50 latency"),
                 ("0.82 vs 0.60 F1", "invoice extraction")]
        big, small = font("BricolageGrotesque-ExtraBold.ttf", 30), font("InstrumentSans-Medium.ttf", 20)
        x = x0
        for a, b in chips:
            w = max(d.textlength(a, font=big), d.textlength(b, font=small)) + 44
            d.rounded_rectangle((x, 450, x + w, 556), radius=18, fill=CHIP)
            d.text((x + 22, 468), a, font=big, fill=WHITE)
            d.text((x + 22, 512), b, font=small, fill=MUTED)
            x += w + 16
    else:
        xr = W - 72
        kw = dict(direction="rtl", language="ar", anchor="ra")
        bars(d, xr - 26 * 1.4, 74, 1.4)
        d.text((xr - 50, 76), "mohammed-elhaj.github.io", font=font("InstrumentSans-Medium.ttf", 24), fill=MUTED, anchor="ra")
        d.text((xr, 136), "محمد الحاج", font=font("IBMPlexSansArabic-SemiBold.ttf", 96), fill=WHITE, **kw)
        d.text((xr, 280), "مهندس ذكاء اصطناعي", font=font("IBMPlexSansArabic-SemiBold.ttf", 40), fill=SOFT, **kw)
        d.text((xr, 338), "وكلاء صوتيون عرب، وأنظمة RAG وتقييم،", font=font("IBMPlexSansArabic-Regular.ttf", 32), fill=WHITE, **kw)
        d.text((xr, 382), "تعمل في بيئات إنتاج حقيقية.", font=font("IBMPlexSansArabic-Regular.ttf", 32), fill=WHITE, **kw)
        chips = [("+54.5% nDCG@10", "الاسترجاع العربي"), ("من 2.05 إلى 1.2 ث", "زمن استجابة الوكيل الصوتي"),
                 ("0.82 مقابل 0.60", "F1 لاستخراج الفواتير")]
        big = font("IBMPlexSansArabic-SemiBold.ttf", 28)
        small = font("IBMPlexSansArabic-Regular.ttf", 20)
        x = xr
        for a, b in chips:
            da = "rtl" if any("\u0600" <= c <= "\u06ff" for c in a) else "ltr"
            w = max(d.textlength(a, font=big, direction=da),
                    d.textlength(b, font=small, direction="rtl", language="ar")) + 44
            d.rounded_rectangle((x - w, 450, x, 562), radius=18, fill=CHIP)
            d.text((x - 22, 462), a, font=big, fill=WHITE, direction=da, anchor="ra")
            d.text((x - 22, 512), b, font=small, fill=MUTED, **kw)
            x -= w + 16
    name = "og-image-ar.png" if ar else "og-image.png"
    img.save(ROOT / "assets" / name, optimize=True)
    print("wrote assets/" + name)


if __name__ == "__main__":
    draw("en")
    draw("ar")
