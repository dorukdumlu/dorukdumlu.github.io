"""Typesetting for the built pages. Changes no word and no number.

- straight quotes become curly ones,
- a number stays on one line with its unit, a date with its month, "3." with the word it belongs to,
- a table column of numbers is set to the right, and a wide table can stand as rows on a phone,
- a code block knows whether its lines are short enough for the text column.

Code, scripts and drawings are left alone. Used by build_post.py and build_index.py.
"""

from __future__ import annotations

import html
import re

NBSP, JOINER = "\u00a0", "\u2060"  # no-break space, word joiner
UNITS = (
    "TL|lira|kuruş|turns?|calls?|lines|words?|years?|days?|hours?|minutes?|seconds?|sounds?|clips?|answers?|"
    "sentences?|numbers?|digits|characters|letters|bytes|times|points?|people|speakers|of|min|px|dB|"
    "s|ms|kHz|Hz|KB|MB|January|February|March|April|May|June|July|August|September|October|November|December|"
    "Aralık|Oktober"
)
AFTER_ORDINAL = "taksit|[Ll]ig|Ordu|Dünya|Aralık|İngiliz|Oktober|kat|yüzyıl|satır"
# A quote after one of these opens; anywhere else it closes.
BEFORE_OPENING = " \n([—–/→" + NBSP
BLOCKS = set("p li h1 h2 h3 td th div figcaption dd dt small em time tr ul ol pre figure".split())
SKIPPED = ("code", "pre", "script", "style", "svg")
SHORT_CODE = 60  # characters a line; a longer block gets the full width


def _parts(text: str):
    """Yield (piece, tag name or None, inside code or a drawing) for every tag and every piece of text."""
    depth = 0
    for piece in re.split(r"(<[^>]+>)", text):
        if not piece.startswith("<"):
            yield piece, None, bool(depth)
            continue
        m = re.match(r"</?([a-z0-9]+)", piece)
        tag = m.group(1) if m else ""
        if tag in SKIPPED and not piece.endswith("/>"):
            depth += -1 if piece.startswith("</") else 1
        yield piece, tag, bool(depth)


def curl_quotes(text: str) -> str:
    out, before = [], " "
    for piece, tag, skipped in _parts(text):
        if tag is not None:
            if tag in SKIPPED and piece.startswith("</"):
                before = "x"
            if tag in BLOCKS or not piece.startswith("</"):  # a quote right after an opening tag opens
                before = " "
            out.append(piece)
        elif skipped or not piece:
            out.append(piece)
        else:
            done = ""
            for c in html.unescape(piece):
                if c == '"':
                    c = "“" if before in BEFORE_OPENING else "”"
                elif c == "'":
                    c = "‘" if before in BEFORE_OPENING.replace("/", "").replace("→", "") + "“" else "’"
                done += c
                before = c
            out.append(html.escape(done, quote=False))
    return "".join(out)


def bind(text: str) -> str:
    """Put a no-break space where a line must not end."""
    text = re.sub(rf"(\d[%’”\"]?) (?=(?:{UNITS})\b)", rf"\1{NBSP}", text)
    text = re.sub(rf"(\d+{NBSP}of) (?=\d)", rf"\1{NBSP}", text)
    text = re.sub(r"(?<=\d) (?=\d{1,4}(?:\D|$))", NBSP, text)  # 0530 223 45 67
    if re.search(rf"[“\"(]?\d{{1,2}}\. (?:{AFTER_ORDINAL})", text):
        text = re.sub(r"(?<![\d.,])(\d{1,2}\.) (?=[a-zçğıöşüA-ZÇĞİÖŞÜ])", rf"\1{NBSP}", text)
    text = re.sub(r"(?<=\d)–(?=\d)", f"{JOINER}–{JOINER}", text)
    if re.search(r"\d-\d|\b[A-Z]+-\d", text):
        text = re.sub(r"(?<=\w)-(?=\w)", f"-{JOINER}", text)
    return text


# ---------------------------------------------------------------- tables

NUMBER = re.compile(r"[~<>≈+−-]?\d[\d.,%]*(\s*(s|ms|µs|kr|%|of|to|/|–|-|→|\().{0,14})?$")
EMPTY = ("", "not run", "none", "–", "-")
ROLES = {"table": "table", "thead": "rowgroup", "tbody": "rowgroup", "tr": "row", "td": "cell", "th": "columnheader"}


def _plain(cell: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", cell)).strip()


def _table(m: re.Match) -> str:
    text = m.group(0)
    rows = [re.findall(r"<t[dh][^>]*>([\s\S]*?)</t[dh]>", r) for r in re.findall(r"<tr>[\s\S]*?</tr>", text)]
    head, body = rows[0], rows[1:]

    def is_number(k: int) -> bool:
        return all(len(r) > k and (NUMBER.match(_plain(r[k])) or _plain(r[k]) in EMPTY) for r in body)

    numbers = {k for k in range(1, max(map(len, rows))) if body and is_number(k)}
    labels = [html.escape(_plain(h), quote=True) for h in head]
    # On a phone every row stands on its own, with the column names in front of the values.
    stacked = len(head) > 3 and labels[-1] != "Right" or labels[0].startswith("segment(")

    def row(r: re.Match) -> str:
        column = iter(range(99))

        def cell(c: re.Match) -> str:
            k = next(column)
            number = ' class="n"' if k in numbers else ""
            label = f' data-l="{labels[k] if k < len(labels) else ""}"' if c.group(1) == "td" and stacked else ""
            inner = c.group(2)
            if c.group(1) == "td" and stacked and "<" in inner:
                inner = f"<span>{inner}</span>"
            return f"<{c.group(1)}{label}{number}>{inner}</{c.group(1)}>"

        return re.sub(r"<(t[dh])[^>]*>([\s\S]*?)</t[dh]>", cell, r.group(0))

    text = re.sub(r"<tr>[\s\S]*?</tr>", row, text)
    if stacked:
        text = text.replace('class="table"', 'class="table st"', 1)
        for tag, role in ROLES.items():  # display: block takes the meaning of a table away
            text = re.sub(rf"<{tag}(?=[\s>])", f'<{tag} role="{role}"', text)
    return text


def _code(m: re.Match) -> str:
    lines = [html.unescape(re.sub(r"<[^>]+>", "", x)).rstrip() for x in m.group(2).split("\n")]
    size = "s" if max(map(len, lines)) <= SHORT_CODE else "l"
    return f'<pre class="{size}">{m.group(1)}{m.group(2)}</code>'


def typeset(text: str) -> str:
    text = re.sub(r'<div class="table"[^>]*>\s*<table>[\s\S]*?</table>', _table, text)
    text = curl_quotes(text)
    text = "".join(p if tag is not None or skipped else bind(p) for p, tag, skipped in _parts(text))
    text = re.sub(r"<pre>(<code[^>]*>)([\s\S]*?)</code>", _code, text)
    text = re.sub(r'(?<!<pre class="s">)<code>([^<]{1,22})</code>', r'<code class="k">\1</code>', text)  # short code stays on one line
    return text.replace(NBSP, "&nbsp;").replace(JOINER, "&#8288;")
