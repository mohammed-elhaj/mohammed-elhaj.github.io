"""Generate the inline SVG diagrams used on the case-study pages.

Each page holds its diagram between two marker comments:

    <!-- diagram:csqe-en -->  ...svg...  <!-- /diagram -->

Run `python3 tools/diagrams.py` from the repo root to regenerate them in
place. Colours come from the page's CSS variables (see `.dg` in
styles.css), so the diagrams follow light and dark mode. Arabic versions
are mirrored so they read right to left.
"""

import html
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent


def box(id, x, y, w, h, label, kind="box", sub=None):
    return dict(id=id, x=x, y=y, w=w, h=h, label=label, kind=kind, sub=sub)


def render(did, W, H, nodes, edges, title, desc, rtl=False, notes=()):
    """nodes: list of box(); edges: list of (points, label, dashed, label_xy)."""

    def mx(x, w=0):
        return W - x - w if rtl else x

    out = [
        f'<svg class="dg" viewBox="0 0 {W} {H}" role="img" '
        f'aria-labelledby="{did}-t {did}-d" xmlns="http://www.w3.org/2000/svg"'
        + (' direction="rtl"' if rtl else "")
        + ">",
        f'<title id="{did}-t">{html.escape(title)}</title>',
        f'<desc id="{did}-d">{html.escape(desc)}</desc>',
        f'<defs><marker id="{did}-ah" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path class="ah" d="M0 0L10 5L0 10z"/></marker></defs>',
    ]
    # group outlines first, so boxes sit on top
    for n in sorted(nodes, key=lambda n: n["kind"] != "group"):
        x = mx(n["x"], n["w"])
        cls = {"box": "b", "accent": "b acc", "tool": "b tl", "group": "grp"}[n["kind"]]
        out.append(
            f'<rect class="{cls}" x="{x}" y="{n["y"]}" width="{n["w"]}" '
            f'height="{n["h"]}" rx="{8 if n["kind"] == "group" else 12}"/>'
        )
        lines = n["label"].split("\n")
        if n["kind"] == "group":
            # group label is centred along the top edge, which reads the same
            # in both directions
            tx = x + n["w"] / 2
            anchor = "middle"
            out.append(
                f'<text class="gl" x="{tx}" y="{n["y"] + 22}" text-anchor="{anchor}">'
                f"{html.escape(n['label'])}</text>"
            )
            continue
        sub = n["sub"].split("\n") if n["sub"] else []
        total = len(lines) * 19 + len(sub) * 16
        cy = n["y"] + n["h"] / 2 - total / 2 + 14
        cx = x + n["w"] / 2
        for i, ln in enumerate(lines):
            out.append(
                f'<text class="bl" x="{cx}" y="{cy + i * 19:.0f}" text-anchor="middle">'
                f"{html.escape(ln)}</text>"
            )
        for j, ln in enumerate(sub):
            out.append(
                f'<text class="sl" x="{cx}" y="{cy + len(lines) * 19 + j * 16:.0f}" '
                f'text-anchor="middle">{html.escape(ln)}</text>'
            )
    for pts, label, dashed, lxy in edges:
        d = "M" + " L".join(f"{mx(px)} {py}" for px, py in pts)
        out.append(
            f'<path class="e{" dash" if dashed else ""}" d="{d}" '
            f'marker-end="url(#{did}-ah)"/>'
        )
        if label:
            lx, ly = lxy
            out.append(
                f'<text class="el" x="{mx(lx)}" y="{ly}" text-anchor="middle">'
                f"{html.escape(label)}</text>"
            )
    for (nx, ny, text) in notes:
        out.append(
            f'<text class="sl" x="{mx(nx)}" y="{ny}" text-anchor="middle">{html.escape(text)}</text>'
        )
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------- CSQE

def csqe(lang):
    ar = lang == "ar"
    L = {
        "corpus": ("المدوّنة", "2.06 مليون مقطع") if ar else ("Corpus", "2.06M Arabic passages"),
        "q": ("سؤال المستخدم", "بالعربية") if ar else ("User query", "in Arabic"),
        "llm": ("توسيع بنموذج لغوي\nمرتكز على المدوّنة", "CSQE") if ar else ("LLM expansion,\ngrounded in the corpus", "CSQE"),
        "bm25": ("BM25", "استرجاع نصّي") if ar else ("BM25", "sparse, keyword"),
        "dense": ("مسترجع كثيف", "تشابه دلالي") if ar else ("Dense retriever", "semantic"),
        "fuse": ("دمج\nالترتيبين",) if ar else ("Fuse the\ntwo rankings",),
        "out": ("أفضل المقاطع", "إلى النموذج اللغوي") if ar else ("Top passages", "to the LLM"),
        "e_exp": "السؤال الموسَّع" if ar else "expanded query",
        "e_orig": "السؤال الأصلي كما هو" if ar else "original query, unchanged",
        "e_ground": "تأصيل" if ar else "grounding",
    }
    nodes = [
        box("corpus", 230, 18, 220, 60, L["corpus"][0], sub=L["corpus"][1]),
        box("q", 20, 122, 160, 64, L["q"][0], sub=L["q"][1]),
        box("llm", 230, 112, 220, 84, L["llm"][0], "accent", L["llm"][1]),
        box("bm25", 560, 122, 170, 64, L["bm25"][0], sub=L["bm25"][1]),
        box("dense", 560, 268, 170, 64, L["dense"][0], sub=L["dense"][1]),
        box("fuse", 775, 190, 110, 76, L["fuse"][0], "tool"),
        box("out", 910, 190, 120, 76, L["out"][0], sub=L["out"][1]),
    ]
    edges = [
        ([(340, 78), (340, 110)], L["e_ground"], True, (382, 99)),
        ([(180, 154), (228, 154)], None, False, None),
        ([(450, 154), (558, 154)], L["e_exp"], False, (504, 143)),
        ([(100, 186), (100, 300), (558, 300)], L["e_orig"], False, (330, 290)),
        ([(730, 154), (752, 154), (752, 214), (773, 214)], None, False, None),
        ([(730, 300), (752, 300), (752, 244), (773, 244)], None, False, None),
        ([(885, 228), (908, 228)], None, False, None),
    ]
    title = ("التصميم غير المتماثل: السؤال الموسَّع إلى BM25 والأصلي إلى المسترجع الكثيف"
             if ar else "Asymmetric hybrid: expanded query to BM25, original query to the dense retriever")
    desc = ("يوسّع نموذج لغوي السؤال اعتماداً على المدوّنة، ثم يذهب السؤال الموسَّع إلى BM25 "
            "والسؤال الأصلي إلى المسترجع الكثيف، ويُدمج الترتيبان قبل إرسال أفضل المقاطع إلى النموذج."
            if ar else
            "An LLM expands the user's query using the corpus. The expanded query goes to BM25, "
            "the original query goes to the dense retriever, and the two ranked lists are fused "
            "before the top passages reach the LLM.")
    return render(f"csqe-{lang}", 1040, 350, nodes, edges, title, desc, rtl=ar)


# ---------------------------------------------------------------- voice

def voice(lang):
    ar = lang == "ar"
    T = (lambda a, e: a if ar else e)
    nodes = [
        box("phone", 20, 62, 150, 58, T("الهاتف", "Phone"), sub=T("أرقام سعودية عبر SIP", "Saudi numbers, SIP")),
        box("web", 20, 150, 150, 58, T("الويب", "Web"), sub=T("ودجت قابلة للتضمين", "embeddable widget")),
        box("room", 210, 100, 130, 70, "LiveKit", sub=T("غرفة المكالمة", "call room")),
        box("worker", 380, 30, 410, 230, T("وكيل صوتي يُستدعى لكل مكالمة", "Voice agent, dispatched per call"), "group"),
        box("stt", 400, 76, 112, 64, T("تحويل الكلام", "Speech"), sub=T("إلى نص", "to text")),
        box("llm", 528, 76, 118, 64, T("نموذج لغوي", "LLM"), "accent", T("+ أدوات ومعرفة", "+ tools, knowledge")),
        box("tts", 662, 76, 112, 64, T("تحويل النص", "Text"), sub=T("إلى كلام", "to speech")),
        box("s2s", 400, 188, 374, 50, T("خيار كلام إلى كلام (Gemini Live)", "Speech-to-speech option (Gemini Live)"), "tool"),
        box("cfg", 830, 30, 150, 120, T("إعدادات كل شركة", "Per-company config"),
            sub=T("الشخصية، التعليمات\nاللغة، الصوت\nالأدوات، قاعدة المعرفة", "persona, prompt\nlanguage, voice\ntools, knowledge")),
        box("api", 830, 180, 150, 60, T("أنظمة الشركة", "Company APIs"), sub=T("تُستدعى أثناء المكالمة", "called during the call")),
        box("ana", 380, 300, 410, 64, T("تحليلات بعد المكالمة", "Post-call analytics"),
            sub=T("المواضيع، المشاعر، الرضا، خطر التصعيد", "topics, sentiment, CSAT, escalation risk")),
        box("eval", 830, 300, 150, 64, T("منظومة التقييم", "Eval harness"), sub=T("محكّمون آليون\nومتصلون مُحاكَون", "LLM judges,\nsimulated callers")),
    ]
    edges = [
        ([(170, 91), (190, 91), (190, 125), (208, 125)], None, False, None),
        ([(170, 179), (190, 179), (190, 145), (208, 145)], None, False, None),
        ([(340, 135), (378, 135)], None, False, None),
        ([(512, 108), (526, 108)], None, False, None),
        ([(646, 108), (660, 108)], None, False, None),
        ([(830, 90), (792, 90)], None, False, None),
        ([(790, 210), (828, 210)], None, False, None),
        ([(585, 260), (585, 298)], T("التسجيل والنص", "recording, transcript"), False, (660, 284)),
        ([(828, 332), (792, 332)], None, False, None),
    ]
    notes = [(587, 166, T("لكل مرحلة سلسلة بدائل من عدّة مزوّدين", "each stage has a multi-provider fallback chain"))]
    title = T("بنية منصة الوكيل الصوتي متعددة الشركات", "Multi-tenant voice agent architecture")
    desc = T("تصل المكالمات من الهاتف أو الويب إلى غرفة LiveKit، ويُستدعى وكيل لكل مكالمة يحمّل إعدادات الشركة، "
             "ويمر الصوت بتحويل الكلام إلى نص ثم النموذج اللغوي ثم تحويل النص إلى كلام، مع خيار كلام إلى كلام. "
             "ينفّذ الوكيل إجراءات عبر أنظمة الشركة، وبعد المكالمة تُحلَّل وتُقيَّم.",
             "Calls arrive by phone or web into a LiveKit room. An agent is dispatched per call and loads "
             "that company's config. Audio flows through speech-to-text, an LLM with tools and knowledge, "
             "and text-to-speech, with a speech-to-speech option. The agent acts through the company's APIs, "
             "and each call is analysed and evaluated afterwards.")
    return render(f"voice-{lang}", 1000, 384, nodes, edges, title, desc, rtl=ar, notes=notes)


# ---------------------------------------------------------------- muan

def muan(lang):
    ar = lang == "ar"
    T = (lambda a, e: a if ar else e)
    nodes = [
        box("docs", 20, 30, 180, 72, T("الأنظمة واللوائح", "Official procurement"), sub=T("الرسمية للمشتريات", "laws and regulations")),
        box("idx", 240, 30, 170, 72, T("فهرس بحث", "Search index"), sub="ChromaDB"),
        box("q", 20, 178, 180, 72, T("سؤال", "Question"), sub=T("من الموقع أو واتساب", "on the web or WhatsApp")),
        box("ret", 240, 178, 170, 72, T("استرجاع النصوص", "Retrieve the"), sub=T("ذات الصلة", "matching passages")),
        box("llm", 450, 178, 170, 72, T("نموذج لغوي", "LLM writes"), sub=T("يكتب الإجابة", "the answer")),
        box("ans", 660, 170, 170, 88, T("إجابة", "Answer"), "accent", T("مع المادة النظامية\nالتي تستند إليها", "with the article\nit rests on")),
        box("chk", 870, 178, 110, 72, T("يتحقق", "Reader"), sub=T("القارئ من النص", "checks the law")),
    ]
    edges = [
        ([(200, 66), (238, 66)], None, False, None),
        ([(325, 102), (325, 176)], None, False, None),
        ([(200, 214), (238, 214)], None, False, None),
        ([(410, 214), (448, 214)], None, False, None),
        ([(620, 214), (658, 214)], None, False, None),
        ([(830, 214), (868, 214)], None, False, None),
    ]
    title = T("مساعد أنظمة المشتريات: إجابات مع الاستشهاد بالمادة", "Procurement-law assistant: answers that cite the article")
    desc = T("تُفهرس الأنظمة الرسمية، ويُسترجع النص المتعلق بالسؤال، ثم يكتب النموذج الإجابة مع ذكر المادة ليتحقق القارئ منها.",
             "The official regulations are indexed. For each question the matching passages are retrieved, "
             "and the LLM writes an answer that names the article, so the reader can check it against the law.")
    return render(f"muan-{lang}", 1000, 280, nodes, edges, title, desc, rtl=ar)


DIAGRAMS = {f"{name}-{lang}": (fn, lang) for name, fn in
            (("csqe", csqe), ("voice", voice), ("muan", muan)) for lang in ("en", "ar")}

MARK = re.compile(r"(<!-- diagram:([a-z0-9-]+) -->)(.*?)(<!-- /diagram -->)", re.S)


def inject(path):
    text = path.read_text(encoding="utf-8")

    def sub(m):
        fn, lang = DIAGRAMS[m.group(2)]
        return f"{m.group(1)}\n{fn(lang)}\n{m.group(4)}"

    new = MARK.sub(sub, text)
    if new != text:
        path.write_text(new, encoding="utf-8")
        print("updated", path.relative_to(ROOT))


if __name__ == "__main__":
    for p in sorted(ROOT.rglob("*.html")):
        inject(p)
