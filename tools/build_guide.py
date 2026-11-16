"""기초 학습 교안 PDF 빌더.

guide/*.md 원고를 읽고, 원고 속 ```python 코드 블록을 위에서부터 차례로 '실제로 실행'해
그 출력(글자 · 표 · plotly 그래프)을 그대로 넣어 docs/Olist_데이터분석_기초_학습교안.pdf 를 만든다.
교안에 실린 결과는 모두 이 스크립트가 실행해서 얻은 것이다.

    pip install pandas plotly kaleido matplotlib reportlab
    python tools/build_guide.py

필요한 것
  - 글꼴: 맑은 고딕(Windows 기본), D2Coding(https://github.com/naver/d2codingfont)
          D2Coding 위치는 D2CODING_DIR 환경변수 또는 tools/fonts/ 에서 찾는다.
  - kaleido 가 그래프를 그림으로 바꿀 때 Chrome(또는 Edge)이 필요하다.

원고 문법 (마크다운의 일부 + 지시어)
  # 장 제목 / ## 절 / ### 소절, 문단, - 목록, 1. 번호 목록, | 표 |
  ```python            실행하고 코드 + 결과를 싣는다 (앞 블록의 변수를 이어서 씀)
  ```python norun      코드만 싣는다 (실행하지 않음)
  ```python max=20     결과가 길면 20줄까지만 싣는다
  ```text              그대로 보여 주는 상자 (터미널 명령 등)
  > [!POINT] 제목      상자 (POINT 핵심, TIP, WARN 흔한 실수, NOTE 참고, LAB 실습 문제, READ 해석)
  @@image 경로 160     그림 (폭 mm)
  @@toc / @@pagebreak
"""
import ast
import contextlib
import glob
import io
import os
import re
import sys
import tokenize
import unicodedata
import warnings
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame, Image,
                                NextPageTemplate, PageBreak, PageTemplate, Paragraph, Spacer,
                                Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "tools" / "_build"            # 그래프 그림 등 임시 파일 (.gitignore)

# 교안 두 권의 설정. python tools/build_guide.py          → 기초 교안
#                    python tools/build_guide.py deploy   → 분석 · 배포 교안
GUIDES = {
    "basic": dict(
        src=ROOT / "guide",
        out=ROOT / "docs" / "Olist_데이터분석_기초_학습교안.pdf",
        title="Olist 이커머스 데이터 분석 기초",
        cover=["Olist 이커머스 데이터 분석", "처음 해 보는 실전 데이터 분석 (기초)",
               "데이터 이해 · 불러오기 · 전처리 · 테이블 합치기 · 매출 · 고객 · 배송 · 리뷰 분석과 시각화"],
        note="이 교안의 모든 '실행 결과'와 그래프는 교안 속 코드를 실제로 실행해 얻은 것입니다.",
    ),
    "deploy": dict(
        src=ROOT / "guide_deploy",
        out=ROOT / "docs" / "Olist_이커머스_분석과_서비스배포_학습교안.pdf",
        title="Olist 이커머스 분석과 서비스 배포",
        cover=["Olist 이커머스 데이터 분석", "분석에서 웹 서비스 배포까지",
               "인사이트 10가지 · Streamlit 대시보드 · GitHub · Streamlit Cloud 배포 · 내 도메인으로 확장"],
        note="그래프는 저장소 노트북을 실제로 실행해 그린 것이고, 화면 사진은 실제 서비스 화면을 캡처한 것입니다.",
    ),
}
CFG = GUIDES["basic"]
OUT = CFG["out"]
TITLE = CFG["title"]
INSTRUCTOR = "김대철"
REPO = "github.com/sinaboro/Olist-E-Commerce-Data-Analysis"


# ---------------------------------------------------------------- 글꼴
def find_font(name, dirs):
    """글꼴 파일 찾기. name 은 파일 이름 무늬 하나 또는 여러 개를 | 로 이은 것 (예: "D2Coding-Ver*.ttf|D2Coding.ttf")"""
    for d in dirs:
        if not d:
            continue
        for pattern in name.split("|"):
            hits = glob.glob(os.path.join(d, "**", pattern), recursive=True)
            if hits:
                return hits[0]
    raise SystemExit(f"글꼴을 찾을 수 없습니다: {name} (D2CODING_DIR 환경변수를 확인하세요)")


font_dirs = [os.environ.get("D2CODING_DIR", ""), str(ROOT / "tools" / "fonts"), "C:/Windows/Fonts"]
pdfmetrics.registerFont(TTFont("Body", find_font("malgun.ttf", font_dirs)))
pdfmetrics.registerFont(TTFont("BodyB", find_font("malgunbd.ttf", font_dirs)))
pdfmetrics.registerFont(TTFont("Mono", find_font("D2Coding-Ver*.ttf|D2Coding.ttf", font_dirs)))
pdfmetrics.registerFont(TTFont("MonoB", find_font("D2CodingBold-Ver*.ttf|D2CodingBold.ttf", font_dirs)))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="BodyB", italic="Body", boldItalic="BodyB")
pdfmetrics.registerFontFamily("Mono", normal="Mono", bold="MonoB", italic="Mono", boldItalic="MonoB")

# ---------------------------------------------------------------- 색과 스타일
NAVY = colors.HexColor("#1f3a5f")
BLUE = colors.HexColor("#03588C")
ACCENT = colors.HexColor("#F24472")
LIGHT = colors.HexColor("#eef3f8")
CODE_BG = colors.HexColor("#f6f8fa")
OUT_BG = colors.HexColor("#fbfbf3")
GREY = colors.HexColor("#6b7280")
BOX = {
    "POINT": ("핵심",      colors.HexColor("#fff4e5"), colors.HexColor("#e8890c")),
    "TIP":   ("TIP",       colors.HexColor("#e8f4fd"), colors.HexColor("#2b7bb9")),
    "WARN":  ("흔한 실수", colors.HexColor("#fdecec"), colors.HexColor("#c0392b")),
    "NOTE":  ("참고",      colors.HexColor("#f2f2f2"), colors.HexColor("#7f8c8d")),
    "READ":  ("결과 해석", colors.HexColor("#f0f7ee"), colors.HexColor("#3c8d2f")),
    "LAB":   ("실습 문제", colors.HexColor("#f3effa"), colors.HexColor("#6b4fbb")),
    "GOAL":  ("학습 목표", colors.HexColor("#eaf2fd"), colors.HexColor("#1f3a7a")),
}

S = {}
S["body"] = ParagraphStyle("body", fontName="Body", fontSize=9.6, leading=15.5, spaceAfter=4.5)
S["small"] = ParagraphStyle("small", parent=S["body"], fontSize=8.5, leading=13, spaceAfter=2)
S["bullet"] = ParagraphStyle("bullet", parent=S["body"], leftIndent=13, bulletIndent=3, spaceAfter=2)
S["bullet2"] = ParagraphStyle("bullet2", parent=S["bullet"], leftIndent=26, bulletIndent=16)
S["h1"] = ParagraphStyle("h1", fontName="BodyB", fontSize=19, leading=25, textColor=colors.white)
S["h2"] = ParagraphStyle("h2", fontName="BodyB", fontSize=13.5, leading=19, textColor=NAVY,
                         spaceBefore=12, spaceAfter=5, keepWithNext=1)
S["h3"] = ParagraphStyle("h3", fontName="BodyB", fontSize=11, leading=16, textColor=BLUE,
                         spaceBefore=8, spaceAfter=3, keepWithNext=1)
S["cell"] = ParagraphStyle("cell", fontName="Body", fontSize=8.6, leading=12.5)
S["cellh"] = ParagraphStyle("cellh", parent=S["cell"], fontName="BodyB", textColor=colors.white)
S["boxtitle"] = ParagraphStyle("boxtitle", fontName="BodyB", fontSize=9.2, leading=13)
S["boxbody"] = ParagraphStyle("boxbody", parent=S["body"], fontSize=9, leading=14, spaceAfter=2)
S["label"] = ParagraphStyle("label", fontName="BodyB", fontSize=7.8, leading=10, textColor=GREY)
S["caption"] = ParagraphStyle("caption", fontName="Body", fontSize=8.4, leading=12, alignment=1,
                              textColor=GREY, spaceBefore=1, spaceAfter=10)
S["toc1"] = ParagraphStyle("toc1", fontName="BodyB", fontSize=10.5, leading=17, leftIndent=0)
S["toc2"] = ParagraphStyle("toc2", fontName="Body", fontSize=9, leading=13.5, leftIndent=16,
                           textColor=colors.HexColor("#374151"))

PAGE_W, PAGE_H = A4
MARGIN = 18 * mm
TEXT_W = PAGE_W - 2 * MARGIN


def inline(text):
    """**굵게**, `코드` 를 ReportLab 마크업으로."""
    text = re.sub(r"\*\*(.+?)\*\*", "\x01\\1\x02", text)       # 굵게 안에 `코드` 가 있어도 되도록
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for p in parts:
        if p.startswith("`") and p.endswith("`") and len(p) > 1:
            out.append(f'<font name="Mono" color="#b5245e">{escape(p[1:-1])}</font>')
        else:
            p = escape(p)
            p = p.replace("\\", '<font name="Mono">\\</font>')   # 맑은 고딕은 \ 를 ₩ 로 그린다
            out.append(p)
    return "".join(out).replace("\x01", "<b>").replace("\x02", "</b>")


def disp_width(s):
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


# ---------------------------------------------------------------- 코드 상자
def comment_starts(code):
    """파이썬 코드에서 줄마다 주석(#)이 시작하는 칸 번호를 찾는다 (문자열 안의 # 는 제외)."""
    pos = {}
    try:
        for tok in tokenize.generate_tokens(io.StringIO(code).readline):
            if tok.type == tokenize.COMMENT:
                pos[tok.start[0]] = tok.start[1]
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass
    return pos


def code_table(text, bg, border, label=None, max_lines=None, python=False):
    """한 줄을 표의 한 행으로 → 페이지를 넘어가도 자연스럽게 나뉜다."""
    text = text.expandtabs(4)
    lines = text.split("\n")
    cpos = comment_starts(text) if python else {}
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines] + [f"... (이하 {len(lines) - max_lines}줄 생략)"]
    avail = TEXT_W - 14
    cols = max([disp_width(l) for l in lines] + [1])
    size = max(min(8.2, avail / (cols * 0.5)), 6.6)
    max_cols = int(avail / (size * 0.5))
    st = ParagraphStyle("c", fontName="Mono", fontSize=size, leading=size * 1.36)

    def markup(s, comment_at=None):
        if comment_at is not None and comment_at <= len(s):
            head, tail = s[:comment_at], s[comment_at:]
            return (escape(head).replace(" ", "&nbsp;")
                    + f'<font color="#2e7d32">{escape(tail).replace(" ", "&nbsp;")}</font>')
        return escape(s).replace(" ", "&nbsp;")

    data = []
    for n, l in enumerate(lines, start=1):
        cat = cpos.get(n)
        first = True
        while disp_width(l) > max_cols:                       # 그래도 길면 줄바꿈
            cut, w = 0, 0
            for i, c in enumerate(l):
                w += 2 if unicodedata.east_asian_width(c) in "WF" else 1
                if w > max_cols:
                    cut = i
                    break
            data.append([Paragraph(markup(l[:cut], cat if first else None) or "&nbsp;", st)])
            if cat is not None:
                cat = max(cat - cut + 2, 0) if cat > cut else 0
            l = "  " + l[cut:]
            first = False
        data.append([Paragraph(markup(l, cat) or "&nbsp;", st)])
    if label:
        data.insert(0, [Paragraph(label, S["label"])])
    t = Table(data, colWidths=[TEXT_W], splitByRow=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 2.2, border),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, 0), 4),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 4),
    ]))
    return t


def callout(kind, title, lines):
    name, bg, edge = BOX[kind]
    color = edge.hexval().replace("0x", "#")
    if title.startswith(name):                    # 제목이 상자 이름으로 시작하면 이름을 두 번 쓰지 않는다
        head = f'<font color="{color}">■ {inline(title)}</font>'
    else:
        head = f'<font color="{color}">■ {name}</font>' + (f"&nbsp;&nbsp;{inline(title)}" if title else "")
    inner = [Paragraph(head, S["boxtitle"])]
    for l in lines:
        s = l.strip()
        if s.startswith("- "):
            inner.append(Paragraph(inline(s[2:]), S["boxbody"], bulletText="•"))
        elif re.match(r"^\d+\. ", s):
            n, rest = s.split(". ", 1)
            inner.append(Paragraph(inline(rest), ParagraphStyle("bn", parent=S["boxbody"], leftIndent=14),
                                   bulletText=f"{n}."))
        elif s:
            inner.append(Paragraph(inline(s), S["boxbody"]))
    t = Table([[inner]], colWidths=[TEXT_W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg),
                           ("LINEBEFORE", (0, 0), (0, -1), 3, edge),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                           ("TOPPADDING", (0, 0), (-1, -1), 6),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    t.spaceBefore, t.spaceAfter = 3, 7
    return [t]


def md_table(rows):
    rows = [[c.strip().replace("\x00", "|") for c in r.replace("\\|", "\x00").strip().strip("|").split("|")]
            for r in rows]                                       # \| 는 칸 구분이 아닌 글자 |
    rows = [r for r in rows if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
    ncol = len(rows[0])
    widths = [max(disp_width(re.sub(r"[`*]", "", r[i])) if i < len(r) else 0 for r in rows) for i in range(ncol)]
    head = [disp_width(re.sub(r"[`*]", "", c)) for c in rows[0]]
    widths = [min(max(w, h + 2, 5), 60) + 3 for w, h in zip(widths, head)]   # +3: 칸 여백
    total = sum(widths)
    colw = [TEXT_W * w / total for w in widths]
    data = [[Paragraph(inline(c), S["cellh"] if i == 0 else S["cell"]) for c in r]
            for i, r in enumerate(rows)]
    t = Table(data, colWidths=colw, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c9d3df")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    t.spaceBefore, t.spaceAfter = 2, 8
    return [t]


def image_flow(path, width=None):
    img = Image(str(path))
    width = width or TEXT_W
    img.drawHeight = width * img.imageHeight / img.imageWidth
    img.drawWidth = width
    img.hAlign = "CENTER"
    img.spaceAfter = 6
    return img


class ChapterBanner(Flowable):
    """장 제목 띠 + 목차/북마크 등록."""

    def __init__(self, text):
        super().__init__()
        self.text = text
        self.para = Paragraph(inline(text), S["h1"])

    def wrap(self, aw, ah):
        self.para.wrap(aw - 24, ah)
        self.height = self.para.height + 26
        return aw, self.height

    def draw(self):
        c = self.canv
        c.setFillColor(NAVY)
        c.roundRect(0, 0, TEXT_W, self.height, 4, fill=1, stroke=0)
        c.setFillColor(ACCENT)
        c.rect(0, 0, 6, self.height, fill=1, stroke=0)
        self.para.drawOn(c, 16, 12)


# ---------------------------------------------------------------- 문서 템플릿
class GuideDoc(BaseDocTemplate):
    def __init__(self, path, env_line):
        super().__init__(str(path), pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN,
                         topMargin=MARGIN + 6, bottomMargin=MARGIN, title=f"{TITLE} 학습 교안",
                         author=INSTRUCTOR, subject="pandas · plotly 로 배우는 탐색적 데이터 분석")
        frame = Frame(MARGIN, MARGIN, TEXT_W, PAGE_H - 2 * MARGIN - 6, id="f",
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate("cover", [frame], onPage=self.cover),
                               PageTemplate("body", [frame], onPageEnd=self.decorate)])
        self.chapter = ""
        self.env_line = env_line

    def beforeDocument(self):
        self.chapter = ""

    def afterFlowable(self, f):
        if isinstance(f, ChapterBanner):
            self.chapter = re.sub(r"<[^>]+>", "", f.text)
            key = f"ch{self.page}{id(f)}"
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(self.chapter, key, level=0)
            if self.chapter != "목차":
                self.notify("TOCEntry", (0, escape(self.chapter), self.page, key))
        elif isinstance(f, Paragraph) and f.style.name == "h2":
            text = f.getPlainText()
            key = f"h2{self.page}{id(f)}"
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(text, key, level=1)
            self.notify("TOCEntry", (1, escape(text), self.page, key))

    def decorate(self, c, doc):
        c.saveState()
        c.setFont("Body", 7.5)
        c.setFillColor(GREY)
        c.drawString(MARGIN, PAGE_H - MARGIN + 2, self.chapter)
        c.drawRightString(PAGE_W - MARGIN, PAGE_H - MARGIN + 2, TITLE)
        c.setStrokeColor(colors.HexColor("#d1d9e3"))
        c.setLineWidth(0.5)
        c.line(MARGIN, PAGE_H - MARGIN - 1, PAGE_W - MARGIN, PAGE_H - MARGIN - 1)
        c.line(MARGIN, MARGIN - 7, PAGE_W - MARGIN, MARGIN - 7)
        c.drawString(MARGIN, MARGIN - 16, f"강사 {INSTRUCTOR}")
        c.drawCentredString(PAGE_W / 2, MARGIN - 16, str(doc.page))
        c.drawRightString(PAGE_W - MARGIN, MARGIN - 16, REPO)
        c.restoreState()

    def cover(self, c, doc):
        c.saveState()
        c.setFillColor(NAVY)
        c.rect(0, PAGE_H * 0.42, PAGE_W, PAGE_H * 0.58, fill=1, stroke=0)
        c.setFillColor(ACCENT)
        c.rect(0, PAGE_H * 0.42 - 6, PAGE_W, 6, fill=1, stroke=0)
        c.setFillColor(colors.HexColor("#f0a500"))
        c.roundRect(MARGIN + 4, PAGE_H - 70 * mm, 34 * mm, 9 * mm, 3, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("BodyB", 11)
        c.drawCentredString(MARGIN + 4 + 17 * mm, PAGE_H - 70 * mm + 3 * mm, "학습 교안")
        c.setFont("BodyB", 32)
        c.drawString(MARGIN + 4, PAGE_H - 95 * mm, CFG["cover"][0])
        c.setFont("BodyB", 24)
        c.drawString(MARGIN + 4, PAGE_H - 110 * mm, CFG["cover"][1])
        c.setFont("Body", 12)
        c.setFillColor(colors.HexColor("#d6e2f0"))
        c.drawString(MARGIN + 4, PAGE_H - 124 * mm, CFG["cover"][2])
        c.setFillColor(NAVY)
        c.setFont("BodyB", 15)
        c.drawString(MARGIN + 4, 70 * mm, f"강사  {INSTRUCTOR}")
        c.setFont("Body", 10.5)
        c.setFillColor(colors.HexColor("#374151"))
        c.drawString(MARGIN + 4, 60 * mm, f"작성일  {date.today():%Y.%m.%d}")
        c.drawString(MARGIN + 4, 52 * mm, f"실습 환경  {self.env_line}")
        c.drawString(MARGIN + 4, 44 * mm, f"예제 저장소  https://{REPO}")
        c.setFont("Body", 8.5)
        c.setFillColor(GREY)
        c.drawString(MARGIN + 4, 28 * mm, CFG["note"])
        c.drawString(MARGIN + 4, 22 * mm,
                     "데이터: Brazilian E-Commerce Public Dataset by Olist (Kaggle, CC BY-NC-SA 4.0)")
        c.restoreState()


# ---------------------------------------------------------------- 코드 실행기
class Runner:
    """원고의 파이썬 블록을 한 네임스페이스에서 차례로 실행한다 (주피터 노트북처럼)."""

    def __init__(self):
        import pandas as pd
        import plotly.basedatatypes as bdt
        self.pd = pd
        self.ns = {"__name__": "__main__"}
        self.count = 0
        self.items = []
        BUILD.mkdir(parents=True, exist_ok=True)
        for old in BUILD.glob("fig_*.png"):
            old.unlink()
        # 표 출력 폭 (교안 코드 상자에 맞춤). 한글 열 이름도 칸이 맞도록 동아시아 폭 계산을 켠다.
        pd.set_option("display.width", 104)
        pd.set_option("display.max_columns", 30)
        pd.set_option("display.unicode.east_asian_width", True)
        runner = self

        def show(fig, *args, **kwargs):           # fig.show() → 그림 파일로 저장
            runner.count += 1
            path = BUILD / f"fig_{runner.count:03d}.png"
            import plotly.graph_objects as go
            f2 = go.Figure(fig)
            h = f2.layout.height or 400
            f2.update_layout(font=dict(family="Malgun Gothic", size=14), width=860, height=h,
                             margin=dict(l=60, r=30, t=70, b=50))
            with warnings.catch_warnings():       # 그림 변환 도구 내부의 경고는 교안 코드와 무관
                warnings.simplefilter("ignore")
                f2.write_image(str(path), scale=2)
            runner.items.append(("img", path))

        bdt.BaseFigure.show = show
        os.chdir(ROOT / "notebooks")              # 노트북과 같은 위치에서 실행 (PATH = "../data/")

    def versions(self):
        import plotly
        return (f"Python {sys.version_info.major}.{sys.version_info.minor} · pandas {self.pd.__version__}"
                f" · plotly {plotly.__version__} · VS Code(Jupyter)")

    def run(self, code):
        """코드를 실행하고 [("text", 글자) | ("img", 경로)] 목록을 돌려준다."""
        self.items = items = []

        class Out(io.TextIOBase):                 # print 한 글자를 나온 순서대로 모은다 (그림과 순서 유지)
            def write(self, s):
                if items and items[-1][0] == "text":
                    items[-1] = ("text", items[-1][1] + s)
                else:
                    items.append(("text", s))
                return len(s)

        tree = ast.parse(code)
        last = tree.body[-1] if tree.body and isinstance(tree.body[-1], ast.Expr) else None
        body = tree.body[:-1] if last is not None else tree.body
        with warnings.catch_warnings():
            warnings.simplefilter("error")        # 경고가 하나라도 나면 빌드를 멈춘다 (교안 코드는 깨끗해야 함)
            with contextlib.redirect_stdout(Out()):
                exec(compile(ast.Module(body=body, type_ignores=[]), "<교안>", "exec"), self.ns)
                if last is not None:              # 주피터처럼 마지막 줄의 값은 자동으로 보여 준다
                    value = eval(compile(ast.Expression(last.value), "<교안>", "eval"), self.ns)
                    if value is not None:
                        print(repr(value))
        return [(k, v.rstrip("\n") if k == "text" else v) for k, v in items]


# ---------------------------------------------------------------- 원고 → 흐름
class Builder:
    def __init__(self):
        self.runner = Runner()
        self.nrun = 0

    def code_block(self, opts, code):
        flow = []
        lang = opts[0] if opts else ""
        if lang != "python":
            return [code_table(code, CODE_BG, GREY), Spacer(1, 8)]
        box = code_table(code, CODE_BG, BLUE, python=True)
        flow += [CondPageBreak(28 * mm), box]
        if "norun" in opts:
            return flow + [Spacer(1, 8)]
        max_lines = next((int(o[4:]) for o in opts if o.startswith("max=")), 45)
        self.nrun += 1
        print(f"  실행 {self.nrun:3d}: {code.strip().splitlines()[0][:60]}", flush=True)
        for kind, value in self.runner.run(code):
            if kind == "text" and value.strip():
                flow += [Spacer(1, 2), code_table(value, OUT_BG, colors.HexColor("#b8a94a"),
                                                  label="▶ 실행 결과", max_lines=max_lines)]
            elif kind == "img":
                flow += [Spacer(1, 4), image_flow(value, TEXT_W * 0.97)]
        flow.append(Spacer(1, 9))
        return flow

    def parse(self, text):
        flow = []
        lines = text.split("\n")
        i = 0
        while i < len(lines):
            line = lines[i]
            s = line.strip()
            if not s:
                i += 1
                continue
            if s.startswith("# "):
                flow += [NextPageTemplate("body"), PageBreak(), ChapterBanner(s[2:]), Spacer(1, 10)]
            elif s.startswith("## "):
                flow += [CondPageBreak(35 * mm), Paragraph(inline(s[3:]), S["h2"])]
            elif s.startswith("### "):
                flow += [CondPageBreak(25 * mm), Paragraph(inline(s[4:]), S["h3"])]
            elif s.startswith("@@image "):
                spec, _, caption = s.partition("|")     # @@image 경로 폭 | 그림 설명
                _, path, *w = spec.split()
                flow += [image_flow(ROOT / path, float(w[0]) * mm if w else TEXT_W)]
                if caption.strip():
                    flow.append(Paragraph(inline(caption.strip()), S["caption"]))
            elif s == "@@pagebreak":
                flow.append(PageBreak())
            elif s == "@@toc":
                toc = TableOfContents()
                toc.levelStyles = [S["toc1"], S["toc2"]]
                toc.dotsMinLevel = 0
                flow += [toc]
            elif s.startswith("> [!"):
                m = re.match(r"> \[!(\w+)\]\s*(.*)", s)
                body = []
                i += 1
                while i < len(lines) and lines[i].startswith(">"):
                    body.append(lines[i][1:].strip())
                    i += 1
                flow += callout(m.group(1), m.group(2), body)
                continue
            elif s.startswith("```"):
                opts = s[3:].split()
                buf = []
                i += 1
                while not lines[i].strip().startswith("```"):
                    buf.append(lines[i])
                    i += 1
                flow += self.code_block(opts, "\n".join(buf))
            elif s.startswith("|"):
                buf = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    buf.append(lines[i])
                    i += 1
                flow += md_table(buf)
                continue
            elif re.match(r"^(\s*)- ", line):
                lvl = "bullet2" if line.startswith("  ") else "bullet"
                flow.append(Paragraph(inline(s[2:]), S[lvl], bulletText="•" if lvl == "bullet" else "–"))
            elif re.match(r"^\d+\. ", s):
                n, rest = s.split(". ", 1)
                flow.append(Paragraph(inline(rest), S["bullet"], bulletText=f"{n}."))
            else:
                para = [s]
                while (i + 1 < len(lines) and lines[i + 1].strip()
                       and not re.match(r"^(#|@@|>|```|\||\s*- |\d+\. )", lines[i + 1].strip())):
                    i += 1
                    para.append(lines[i].strip())
                flow.append(Paragraph(inline(" ".join(para)), S["body"]))
            i += 1
        return flow


def make_diagrams():
    """테이블 관계도 등 설명 그림을 matplotlib 으로 그린다 (docs/images/)."""
    sys.path.insert(0, str(Path(__file__).parent))
    import guide_figures
    guide_figures.make_all(ROOT / "docs" / "images")


def main():
    global CFG, OUT, TITLE
    if "deploy" in sys.argv[1:]:
        CFG = GUIDES["deploy"]
        OUT, TITLE = CFG["out"], CFG["title"]
    make_diagrams()
    b = Builder()
    story = [NextPageTemplate("cover"), Spacer(1, 1)]
    for md in sorted(CFG["src"].glob("*.md")):
        print("원고:", md.name, flush=True)
        story += b.parse(md.read_text(encoding="utf-8"))
    extra = [a for a in sys.argv[1:] if a.endswith(".py")]
    for path in extra:                            # 실습 문제 풀이 등을 같은 상태에서 실행해 검증 (PDF 에는 넣지 않음)
        print("검증 실행:", path, flush=True)
        src = Path(path).read_text(encoding="utf-8")
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            exec(compile(src, path, "exec"), b.runner.ns)
    OUT.parent.mkdir(exist_ok=True)
    doc = GuideDoc(OUT, b.runner.versions())
    doc.multiBuild(story)
    print("완료:", OUT)


if __name__ == "__main__":
    main()
