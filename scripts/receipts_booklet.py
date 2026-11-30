"""One booklet of all spending documents, easy to leaf through (owner, 28 Nov 2026: «оформи все чеки чтобы их можно
было удобно смотреть»).

    python -I scripts/receipts_booklet.py <folder with the downloaded PDFs> outreach/private/receipts [--detailed]

Owner, 28 Nov 2026, on the first, detailed version: «можно не так детально, просто собрать все в один документ и
чуть чуть написать в целом что про что, скажи что остальное пока что сейвим на будущее», and then: «в чеках детально
не расписывай, просто скажи сколько ушло и все, и просто прикрепляй чеки… суть в том чтобы показать фьючр спендинги».
So the default is one page about the money: how much is spent (one line), what the rest is planned for (the point of
the document), and then the receipts attached as they are, untouched.
Later the same day: the yearly Claude plan of March 2026 is counted («туда тоже инклюдни»), and the rest is described
in words, without amounts («не развивай на то… насколько уйдет, мы же этого не знаем»).

Writes into the output folder, which is git-ignored because the documents carry a name, an address and an email:
  zhol-spending-2026-11.pdf      the short one: one page (spent so far, the plan for the rest), then the originals
  zhol-receipts-2026-09-11.pdf   with --detailed: a summary with caveats, a register, every document under a label
  files/NN_date_service_amount_number.pdf   the originals, renamed so they sort by date
  register.csv                   the same register for a spreadsheet

The register below is typed from the documents themselves and checked against their text when the booklet is built:
the number and the amount of every row must be found in its file. docs/25-spending.md is the same register without
personal data.
"""
from __future__ import annotations

import csv
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter, Transformation

# service, date, document, number, currency, amount, what it paid for, flag, a piece of the file name
DOCS = [
    ("Claude", "2026-03-03", "Receipt", "2576-7262-3958", "USD", 212.00, "Claude Pro for a year, 3 Mar 2026 – 3 Mar 2027", "", "Receipt-2576-7262-3958"),
    ("Claude", "2026-09-03", "Invoice", "9BF0758D-5139820", "EUR", 18.30, "Prepaid extra usage", "invoice", "Invoice-9BF0758D-5139820"),
    ("Netlify", "2026-09-06", "Receipt", "JKFHHL-00002", "USD", 9.00, "Monthly plan, 6 Sep – 5 Oct", "", "receipt-2026-09-06"),
    ("Claude", "2026-09-08", "Invoice", "9BF0758D-5439870", "EUR", 21.96, "Claude Pro, 8 Sep – 8 Oct", "invoice", "Invoice-9BF0758D-5439870"),
    ("ChatGPT", "2026-09-17", "Receipt", "2092-5402", "EUR", 103.00, "ChatGPT Pro, 17 Sep – 17 Oct", "", "Receipt-2092-5402"),
    ("Netlify", "2026-09-19", "Receipt", "JKFHHL-00004", "USD", 5.00, "500 build credits", "", "receipt-2026-09-19"),
    ("Netlify", "2026-10-07", "Receipt", "JKFHHL-00005", "USD", 9.00, "Monthly plan, 6 Oct – 5 Nov", "", "receipt-2026-10-07"),
    ("Higgsfield", "2026-10-10", "Invoice", "HFZOMIWF-0002", "USD", 129.00, "Ultra plan, 9 Oct – 9 Nov", "invoice", "invoice-in_1UOkcs"),
    ("Claude", "2026-11-02", "Receipt", "2241-7177-5664", "EUR", 85.57, "Claude Max, 2 Nov – 2 Dec", "", "Receipt-2241-7177-5664"),
    ("Netlify", "2026-11-02", "Receipt", "JKFHHL-00006", "USD", 5.00, "500 build credits", "", "receipt-2026-11-02"),
    ("Netlify", "2026-11-06", "Receipt", "JKFHHL-00007", "USD", 14.99, "Domain iitaly.net, to Nov 2027", "out", "receipt-2026-11-06"),   # another project: not counted, not uploaded (owner, 29 Nov 2026)
    ("Netlify", "2026-11-07", "Receipt", "JKFHHL-00008", "USD", 9.00, "Monthly plan, 6 Nov – 5 Dec", "", "receipt-2026-11-07"),
    ("Netlify", "2026-11-08", "Receipt", "JKFHHL-00010", "USD", 5.99, "Domain zhol.live, to Nov 2027", "", "receipt-2026-11-08"),
    ("Higgsfield", "2026-11-09", "Invoice", "HFZOMIWF-0003", "USD", 129.00, "Ultra plan, 9 Nov – 9 Dec", "invoice", "invoice-in_1UZzPE"),
    ("Netlify", "2026-11-10", "Receipt", "JKFHHL-00011", "USD", 10.00, "1,000 build credits", "", "receipt-2026-11-10"),
    ("Netlify", "2026-11-13", "Receipt", "JKFHHL-00012", "USD", 10.00, "1,000 build credits", "", "receipt-2026-11-13"),
    # uploaded on 29 Nov 2026 (owner: «а вот эти ресипты были использованы?»)
    ("Netlify", "2026-11-15", "Receipt", "JKFHHL-00013", "USD", 10.00, "1,000 build credits", "", "receipt-2026-11-15"),
    ("Netlify", "2026-11-20", "Receipt", "JKFHHL-00014", "USD", 20.00, "Base plan, 20 Nov – 19 Dec, 3,000 credits a month", "", "receipt-2026-11-20"),
]
USE = {"Claude": "Building the product, research, letters", "ChatGPT": "Research and checks",
       "Higgsfield": "Zholdas illustrations and scenes", "Netlify": "Site and radar hosting"}
USE_SHORT = dict(USE, Netlify="Hosting for the site and the radar, the full plan from 20 Nov, the zhol.live domain")

# the short page: the grant, what is spent (rounded, the dollar part depends on the rate) and what the rest is for.
# Owner, 28 Nov 2026: the yearly Claude plan counts too («туда тоже инклюдни»), and no amounts for the rest
# («не развивай на то… насколько уйдет, мы же этого не знаем… meeting in person, expanding our team»).
GRANT, SPENT = 2000, 740                       # euros; the grant is the TEF evidence budget (17 counted, 29 Nov 2026)
# What the rest is for, in sentences, not a numbered list, and without «in person» (owner, 30 Nov 2026: «убери in person…
# не надо, чтобы… 1, 2, 3, просто все это напиши предложениями»); the order is the owner's of 28 Nov 2026.
PLAN_TEXT = ("In December we keep the same two tools for one more month, Claude and Higgsfield, to build the product and "
             "Zholdas's scenes. Next we meet carriers: traffic offices in Northern Italy, their associations and a logistics "
             "fair. Then a full hosting plan for the site and the radar as more offices use it, and, once the WhatsApp alert "
             "line is connected, running it and small ads to planners.")
# The documents follow the tools, not the dates: the monthly ChatGPT first, then Higgsfield Ultra, then Claude with its
# yearly plan last, then Netlify (owner, 30 Nov 2026: «не начинай… с годового плана Тамирис. Вот начинай с месячного GPT,
# [Ultra] и потом Клода»).
TOOL_ORDER = {"ChatGPT": 0, "Higgsfield": 1, "Claude": 2, "Netlify": 3}
DOCS = sorted(DOCS, key=lambda d: (TOOL_ORDER[d[0]], "for a year" in d[6], d[1]))
FLAG = {"invoice": "Invoice, not a receipt", "other": "Another project", "out": "Not counted"}
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

A4W, A4H = 595.28, 841.89            # points
MARGIN, STRIP = 34.0, 64.0           # page margin and the height of the label above each document


def money(cur: str, v: float) -> str:
    return ("€" if cur == "EUR" else "$") + f"{v:,.2f}"


def day(iso: str) -> str:
    y, m, d = iso.split("-")
    return f"{int(d)} {MON[int(m) - 1]} {y}"


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;")


def find(src: Path, piece: str) -> Path:
    hits, seen = [], set()
    for f in sorted(src.glob("*.pdf")):
        if piece in f.name:
            h = hashlib.sha256(f.read_bytes()).hexdigest()
            if h not in seen:              # the same file uploaded twice counts once
                seen.add(h); hits.append(f)
    assert len(hits) == 1, (piece, [h.name for h in hits])
    return hits[0]


def box(w: float, h: float) -> tuple[float, float, float, float]:
    """Where a w x h page sits under the label: scale, x, y (from the bottom), height."""
    bw, bh = A4W - 2 * MARGIN, A4H - 2 * MARGIN - STRIP - 10
    s = min(bw / w, bh / h)
    return s, (A4W - w * s) / 2, A4H - MARGIN - STRIP - 10 - h * s, h * s


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    detailed = "--detailed" in sys.argv[3:]
    (out / "files").mkdir(parents=True, exist_ok=True)
    rows, n = [], 0
    for svc, date, kind, num, cur, amt, what, flag, piece in DOCS:
        f = find(src, piece)
        r = PdfReader(str(f))
        text = " ".join((p.extract_text() or "") for p in r.pages).replace(",", "")
        alnum = lambda t: "".join(c for c in t if c.isalnum())               # some fonts give the hyphen back as another sign
        assert alnum(num) in alnum(text) and f"{amt:.2f}" in text, (f.name, num, amt)      # the register matches the document
        counted = flag != "out"
        n += counted
        no = f"{n:02d}" if counted else "X1"          # counted documents numbered 01–17 without gaps                                   # nothing is left out since 28 Nov 2026
        name = f"{no}_{date}_{svc}_{amt:.2f}{cur}_{kind.lower()}-{num}.pdf"
        shutil.copyfile(f, out / "files" / name)
        rows.append(dict(no=no, svc=svc, date=date, kind=kind, num=num, cur=cur, amt=amt, what=what, flag=flag, file=name,
                         pages=[(float(p.mediabox.width), float(p.mediabox.height)) for p in r.pages], src=str(f)))
    counted = [r for r in rows if r["flag"] != "out"]

    with (out / "register.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["No", "Date", "Service", "Paid for", "Document", "Number", "Currency", "Amount", "Note", "File"])
        for r in rows:
            w.writerow([r["no"], r["date"], r["svc"], r["what"], r["kind"], r["num"], r["cur"], f'{r["amt"]:.2f}', FLAG.get(r["flag"], ""), r["file"]])

    def total(cur, pred=lambda r: True):
        return sum(r["amt"] for r in counted if r["cur"] == cur and pred(r))
    by = {}
    for r in counted:
        by.setdefault(r["svc"], []).append(r)
    tiles = "".join(
        f'<div class="tile"><p class="k">{s}</p><p class="big">{money(v[0]["cur"], sum(r["amt"] for r in v))}</p>'
        f'<p class="sm">{len(v)} document{"s" if len(v) > 1 else ""} · {USE[s]}</p></div>' for s, v in ((s, by[s]) for s in USE))
    reg = "".join(
        f'<tr class="{r["flag"]}"><td class="n">{r["no"]}</td><td class="d">{day(r["date"])}</td><td><b>{r["svc"]}</b></td><td>{esc(r["what"])}'
        + (f' <span class="chip {r["flag"]}">{FLAG[r["flag"]]}</span>' if r["flag"] else "")
        + f'</td><td class="d">{r["kind"]} {r["num"]}</td><td class="a">{money(r["cur"], r["amt"])}</td></tr>' for r in rows)
    eur, usd = total("EUR"), total("USD")
    paid = lambda r: r["kind"] == "Receipt"
    shown = rows if detailed else counted
    frames = ""
    for r in (shown if detailed else []):
        for k, (pw, ph) in enumerate(r["pages"], 1):
            s, x, y, h = box(pw, ph)
            chip = f'<span class="chip {r["flag"]}">{FLAG[r["flag"]]}</span>' if r["flag"] and detailed else ""
            pg = f' · page {k} of {len(r["pages"])}' if len(r["pages"]) > 1 else ""
            line = f'{r["kind"]} {r["num"]} · {esc(r["what"])}{pg}' if detailed else f'{esc(r["what"])}{pg}'
            frames += (f'<section class="doc"><div class="strip"><p class="no">{r["no"]}</p><div><p class="t"><b>{r["svc"]}</b> · {day(r["date"])} · '
                       f'{money(r["cur"], r["amt"])} {chip}</p><p class="s">{line}</p></div></div>'
                       f'<div class="sheet" style="left:{x:.2f}pt; top:{A4H - y - h:.2f}pt; width:{pw * s:.2f}pt; height:{h:.2f}pt"></div></section>')
    tiles_short = "".join(
        f'<div class="tile"><p class="k">{s}</p><p class="big">{money(by[s][0]["cur"], sum(r["amt"] for r in by[s]))}</p>'
        f'<p class="sm">{USE_SHORT[s]}</p></div>' for s in USE)
    intro_detailed = f'''<section>
<p class="k">zhol · spending evidence · March–November 2026</p>
<h1>{len(counted)} documents, about €{SPENT}, all software</h1>
<p class="lead">Every payment for the project so far, by service. No salaries, no office, no advertising. The euro total depends on the dollar rate on each payment day.</p>
<div class="tiles">{tiles}</div>
<div class="sum">
<div class="tile"><p class="k">All {len(counted)} documents</p><p class="big">{money("EUR", eur)} + {money("USD", usd)}</p></div>
<div class="tile"><p class="k">Paid, with a receipt</p><p class="big">{money("EUR", total("EUR", paid))} + {money("USD", total("USD", paid))}</p></div>
<div class="tile"><p class="k">Billed, invoice only</p><p class="big">{money("EUR", total("EUR", lambda r: not paid(r)))} + {money("USD", total("USD", lambda r: not paid(r)))}</p></div>
</div>
<h2>What to know before showing these</h2>
<ol>
<li><b>Four documents are invoices, not receipts:</b> Claude of 3 and 8 September, Higgsfield of 10 October and 9 November. They show what was billed; the payment receipts are not among the files.</li>
<li><b>Some numbers are missing:</b> Netlify invoices 00001, 00003 and 00009, and the first Higgsfield invoice (0001).</li>
<li><b>One Claude month has no document:</b> the receipt of 2 November credits unused Claude Pro time up to 10 November, so a renewal around 8–10 October was paid, but its document is not here.</li>
<li><b>One receipt is for another project:</b> Netlify, 6 November, the domain iitaly.net, $14.99. Without it Netlify is {money("USD", sum(r["amt"] for r in by["Netlify"] if r["flag"] != "other"))}.</li>
<li><b>One receipt is a yearly plan:</b> Claude Pro, 3 March 2026, $212.00, for a year that covers the project.</li>
<li><b>One file came twice</b> (Netlify, 19 September). It is counted once.</li>
</ol>
<p class="foot">Pages: 1 summary · 2 register · from 3 every document on its own page, grouped by tool. Originals, renamed, are in the folder “files”.</p>
</section>
<section>
<p class="k">Register · by tool</p>
<h1>Every document, one line each</h1>
<table><tr><th>No</th><th>Date</th><th>Service</th><th>Paid for</th><th>Document</th><th class="a">Amount</th></tr>
{reg}
<tr class="tot"><td></td><td colspan="4">Total of the {len(counted)} counted documents</td><td class="a">{money("EUR", eur)} + {money("USD", usd)}</td></tr>
</table>
<p class="foot">The number in the first column is the page label of the document and the start of its file name.</p>
</section>'''
    plan_rows = f'<p class="plan">{esc(PLAN_TEXT)}</p>'
    intro_short = f'''<section>
<p class="k">zhol · the grant: spent and planned · 30 November 2026</p>
<h1>About €{SPENT} spent. About €{GRANT - SPENT:,} kept for what comes next.</h1>
<div class="gbar"><div class="gspent" style="width:{SPENT / GRANT * 100:.1f}%"><p>€{SPENT}</p></div><p class="gleft">€{GRANT - SPENT:,} to spend</p></div>
<p class="lead" style="margin-top:8pt"><b>Spent so far:</b> {money("EUR", eur)} + {money("USD", usd)}, all on software. The {len(counted)} receipts and invoices follow this page by tool: ChatGPT, Higgsfield, Claude, then Netlify.</p>
<h2>What the rest is for</h2>
{plan_rows}
<p class="foot">Out of the €{GRANT:,} grant from the Tech Europe Foundation. How much each part takes depends on the pilots.</p>
</section>'''
    intro = intro_detailed if detailed else intro_short
    html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size: {A4W}pt {A4H}pt; margin: 0 }}
* {{ margin: 0; box-sizing: border-box }}
body {{ font-family: Inter, Arial, sans-serif; color: #554b45; -webkit-print-color-adjust: exact; print-color-adjust: exact }}
section {{ width: {A4W}pt; height: {A4H}pt; position: relative; overflow: hidden; break-after: page; background: #f6f3ea; padding: {MARGIN}pt }}
.k {{ font-size: 8.5pt; font-weight: 600; letter-spacing: .8pt; text-transform: uppercase; color: #a2311e }}
h1 {{ font-size: 25pt; font-weight: 600; letter-spacing: -.6pt; line-height: 1.1; color: #352b28; margin: 6pt 0 4pt }}
.lead {{ font-size: 11pt; line-height: 1.4 }}
.tiles {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10pt; margin-top: 16pt }}
.tile {{ background: #fbf9f3; border: 1pt solid #e2dbcc; border-radius: 10pt; padding: 12pt 14pt }}
.big {{ font-size: 22pt; font-weight: 700; letter-spacing: -.5pt; color: #352b28; margin: 2pt 0 }}
.sm {{ font-size: 9pt; line-height: 1.35 }}
.sum {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10pt; margin-top: 10pt }}
.sum .tile {{ background: #e3ebdd; border-color: #e3ebdd }} .sum .big {{ font-size: 15pt }}
.sum.one {{ grid-template-columns: 1fr }} .sum.one .big {{ font-size: 20pt }}
.lead b {{ color: #352b28 }}
.gbar {{ position: relative; height: 46pt; border-radius: 10pt; background: #cddbc6; overflow: hidden; margin-top: 16pt; display: flex; align-items: center; justify-content: flex-end }}
.gspent {{ position: absolute; left: 0; top: 0; height: 46pt; background: #a2311e; display: flex; align-items: center; justify-content: center }}
.gspent p {{ font-size: 15pt; font-weight: 700; color: #fff }}
.gleft {{ font-size: 18pt; font-weight: 700; letter-spacing: -.3pt; color: #352b28; margin-right: 16pt }}
.plan {{ font-size: 12pt; line-height: 1.55; color: #352b28 }}
.pl {{ display: grid; grid-template-columns: 30pt 1fr; gap: 14pt; align-items: baseline; padding: 11pt 0; border-bottom: .8pt solid #e2dbcc }}
.pl-a {{ font-size: 21pt; font-weight: 700; letter-spacing: -.5pt; color: #a2311e }}
.pl-t {{ font-size: 13pt; font-weight: 600; color: #352b28; margin-bottom: 2pt }}
h2 {{ font-size: 12pt; font-weight: 600; color: #352b28; margin: 18pt 0 6pt }}
ol {{ padding-left: 14pt; font-size: 9.6pt; line-height: 1.42; display: flex; flex-direction: column; gap: 5pt }}
ol b {{ color: #352b28 }}
table {{ width: 100%; border-collapse: collapse; font-size: 8.6pt; margin-top: 12pt }}
th {{ text-align: left; font-size: 7.4pt; letter-spacing: .6pt; text-transform: uppercase; color: #a2311e; border-bottom: 1.2pt solid #352b28; padding: 5pt 6pt }}
td {{ padding: 6.5pt 6pt; border-bottom: .8pt solid #e2dbcc; vertical-align: top }} td b {{ color: #352b28 }}
td.n {{ color: #a2311e; font-weight: 700 }} td.d {{ white-space: nowrap }} td.a, th.a {{ text-align: right; font-weight: 600; color: #352b28; white-space: nowrap }}
tr.out td {{ color: #948774 }} tr.out td.a, tr.out td b {{ color: #948774 }}
tr.tot td {{ border-bottom: 0; border-top: 1.2pt solid #352b28; font-weight: 700; color: #352b28 }}
.chip {{ display: inline-block; font-size: 7pt; font-weight: 600; letter-spacing: .3pt; border-radius: 99pt; padding: 1.5pt 6pt; margin-left: 3pt; vertical-align: 1pt; background: #e3ebdd; color: #2f5f45; white-space: nowrap }}
.chip.other, .chip.out {{ background: #f3ddd6; color: #a2311e }}
.foot {{ position: absolute; left: {MARGIN}pt; bottom: 20pt; font-size: 7.6pt; color: #948774 }}
section.doc {{ padding: {MARGIN}pt }}
.strip {{ height: {STRIP}pt; display: flex; gap: 12pt; align-items: center; border-bottom: 1.2pt solid #352b28; padding-bottom: 8pt }}
.strip .no {{ font-size: 26pt; font-weight: 700; letter-spacing: -.8pt; color: #a2311e; min-width: 40pt }}
.strip .t {{ font-size: 12.5pt; color: #352b28 }} .strip .t b {{ font-weight: 700 }}
.strip .s {{ font-size: 9pt; margin-top: 2pt }}
.sheet {{ position: absolute; background: #fff; box-shadow: 0 0 0 .8pt #e2dbcc }}
</style></head><body>
{intro}
{frames}
</body></html>'''
    (out / "frames.html").write_text(html, encoding="utf-8")
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
          f"await p.goto('file://{(out / 'frames.html').resolve()}');await p.waitForTimeout(400);"
          f"await p.pdf({{path:'{(out / 'frames.pdf').resolve()}',preferCSSPageSize:true,printBackground:true}});await b.close();}})();")
    subprocess.run(["node", "-e", js], check=True)

    frames_pdf = PdfReader(str(out / "frames.pdf"))
    w = PdfWriter()
    lead = 2 if detailed else 1
    for k in range(lead):
        w.add_page(frames_pdf.pages[k])
    i = lead
    for r in shown:
        srcpdf = PdfReader(r["src"])
        for sp in srcpdf.pages:
            if not detailed:               # just attach the receipt as it is
                w.add_page(sp)
                continue
            page = frames_pdf.pages[i]; i += 1
            s, x, y, _ = box(float(sp.mediabox.width), float(sp.mediabox.height))
            page.merge_transformed_page(sp, Transformation().scale(s).translate(x, y))
            w.add_page(page)
    assert i == len(frames_pdf.pages), (i, len(frames_pdf.pages))
    w.add_metadata({"/Title": "zhol · the grant: spent and planned, 30 November 2026"})
    target = out / ("zhol-receipts-2026-09-11.pdf" if detailed else "zhol-spending-2026-11.pdf")
    with target.open("wb") as fh:
        w.write(fh)
    (out / "frames.html").unlink(); (out / "frames.pdf").unlink()
    print(json.dumps({"pdf": str(target), "pages": len(w.pages), "counted": len(counted), "EUR": round(eur, 2), "USD": round(usd, 2)}))


if __name__ == "__main__":
    main()
