"""Flag AI-writing tells and STYLE.md violations in posts.

    python scripts/lint_prose.py                      # drafts/**/*.md and posts/**/*.md
    python scripts/lint_prose.py drafts/foo.md        # one file
    python scripts/lint_prose.py blog/one-dot-three-bugs/index.html index.html   # visible text of HTML

Prints `path:line: rule: message` and exits 1 if anything is found, 0 if clean, 2 on bad input.

Markdown: front matter, fenced code, inline code, table rows, link targets and bare URLs are not
checked. HTML: only visible text outside <head>, <pre>, <code> and tables is checked.

To keep a sentence that a rule flags (for example because a rewrite would change a claim), put a
comment on its own line above the paragraph, with the reason:

    <!-- lint: allow long-sentence -- splitting it would separate the count from its condition -->

Rules are listed in STYLE.md ("What the lint checks"). The banned phrase list is
scripts/banned_phrases.txt.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from postlib import parse_front_matter  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BANNED_FILE = Path(__file__).resolve().parent / "banned_phrases.txt"

NOT_POSTS = {"readme.md", "plan.md"}  # skipped by the default targets; pass the path to lint them anyway

MAX_SENTENCE_WORDS = 30
MAX_PARAGRAPH_SENTENCES = 6


@dataclass
class Finding:
    path: str
    line: int
    rule: str
    message: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.rule}: {self.message}"


@dataclass
class Block:
    """A paragraph, list item or heading, with a line number for every character."""

    kind: str  # "para" | "heading"
    text: str = ""
    lines: list = field(default_factory=list)  # line number per character of text
    allow: set = field(default_factory=set)

    def add(self, s: str, line: int) -> None:
        if self.text and not self.text.endswith(" ") and not s.startswith(" "):
            self.text += " "
            self.lines.append(line)
        self.text += s
        self.lines.extend([line] * len(s))

    def line_at(self, i: int) -> int:
        if not self.lines:
            return 0
        return self.lines[min(max(i, 0), len(self.lines) - 1)]


# ---------------------------------------------------------------- banned phrases


def load_banned(path: Path = BANNED_FILE):
    rules = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        phrase, _, reason = raw.partition("  # ")
        phrase = phrase.strip()
        reason = reason.strip() or "banned phrase"
        if phrase.startswith("re:"):
            pattern = re.compile(phrase[3:], re.IGNORECASE | re.MULTILINE)
            label = phrase[3:]
        else:
            pattern = re.compile(r"(?<![\w-])" + re.escape(phrase) + r"(?![\w-])", re.IGNORECASE)
            label = phrase
        rules.append((label, pattern, reason))
    return rules


# ---------------------------------------------------------------- markdown -> blocks

ALLOW_RE = re.compile(r"<!--\s*lint:\s*allow\s+([a-z0-9 ,-]+?)(?:\s+--.*?)?\s*-->")
LIST_ITEM_RE = re.compile(r"^(\s*)([-*+]|\d+\.)\s+")


def mask_inline_md(s: str) -> str:
    """Hide what is not prose, keeping string length so line mapping stays right."""
    s = re.sub(r"`[^`]*`", lambda m: "x" * len(m.group(0)), s)
    s = re.sub(r"\]\([^)]*\)", lambda m: "]" + " " * (len(m.group(0)) - 1), s)
    s = re.sub(r"<https?://[^>]*>|https?://\S+", lambda m: "x" * len(m.group(0)), s)
    s = re.sub(r"<!--.*?-->", lambda m: " " * len(m.group(0)), s)
    s = s.replace("’", "'")
    return s


def markdown_blocks(body: str, first_line: int):
    blocks: list[Block] = []
    cur: Block | None = None
    pending_allow: set = set()
    in_fence = False

    def close():
        nonlocal cur
        if cur is not None and cur.text.strip():
            blocks.append(cur)
        cur = None

    for offset, line in enumerate(body.split("\n")):
        n = first_line + offset
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            close()
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m_allow = ALLOW_RE.search(line)
        if m_allow:
            rules = set(re.split(r"[\s,]+", m_allow.group(1).strip()))
            if ALLOW_RE.sub("", line).strip():
                if cur is not None:
                    cur.allow |= rules
                else:
                    pending_allow |= rules
            else:
                close()
                pending_allow |= rules
                continue
        if not stripped:
            close()
            continue
        if stripped.startswith("|"):
            close()
            continue
        if stripped.startswith("#"):
            close()
            h = Block("heading", allow=pending_allow)
            pending_allow = set()
            h.add(mask_inline_md(stripped.lstrip("#").strip()), n)
            blocks.append(h)
            continue
        m_item = LIST_ITEM_RE.match(line)
        if m_item:
            close()
            cur = Block("para", allow=pending_allow)
            pending_allow = set()
            cur.add(mask_inline_md(line[m_item.end():].strip()), n)
            continue
        if stripped.startswith(">"):
            stripped = stripped.lstrip(">").strip()
        if cur is None:
            cur = Block("para", allow=pending_allow)
            pending_allow = set()
        cur.add(mask_inline_md(stripped), n)
    close()
    return blocks


# ---------------------------------------------------------------- html -> blocks


class _HTMLBlocks(HTMLParser):
    BLOCK_TAGS = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "footer", "nav", "blockquote", "dd", "dt"}
    SKIP_TAGS = {"head", "style", "script", "pre", "table", "audio"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks: list[Block] = []
        self.stack: list[Block] = []
        self.skip = 0
        self.in_code = False

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP_TAGS:
            self.skip += 1
            return
        if self.skip:
            return
        line = self.getpos()[0]
        if tag in self.BLOCK_TAGS:
            if tag == "li" and self.stack:
                # Nested list item: close the parent's text so far as its own block.
                self._flush_top()
            self.stack.append(Block("heading" if re.fullmatch(r"h\d", tag) else "para"))
        elif tag == "strong" and self.stack:  # <b> holds a machine's words in the figures, not a claim
            self._raw("**", line)
        elif tag == "code":
            self.in_code = True
        elif tag == "br" and self.stack:
            self._raw(" ", line)

    def _raw(self, s, line):
        top = self.stack[-1]
        top.text += s
        top.lines.extend([line] * len(s))

    def _flush_top(self):
        top = self.stack[-1]
        if top.text.strip():
            self.blocks.append(Block(top.kind, top.text, list(top.lines)))
        top.text, top.lines = "", []

    def handle_endtag(self, tag):
        if tag in self.SKIP_TAGS:
            self.skip = max(0, self.skip - 1)
            return
        if self.skip:
            return
        line = self.getpos()[0]
        if tag in self.BLOCK_TAGS and self.stack:
            b = self.stack.pop()
            if b.text.strip():
                self.blocks.append(b)
        elif tag == "strong" and self.stack:
            self._raw("**", line)
        elif tag == "code":
            self.in_code = False

    def handle_data(self, data):
        if self.skip or not self.stack:
            return
        line = self.getpos()[0]
        if self.in_code:
            data = "x" * len(data)
        data = data.replace("’", "'")
        # Keep a line number per character across newlines inside the data.
        top = self.stack[-1]
        for i, part in enumerate(data.split("\n")):
            if i:
                top.text += " "
                top.lines.append(line + i - 1)
            top.text += part
            top.lines.extend([line + i] * len(part))


def html_blocks(text: str):
    p = _HTMLBlocks()
    p.feed(text)
    p.close()
    out = []
    for b in p.blocks:
        # Collapse whitespace while keeping the character -> line map.
        t, ls, prev_space = "", [], True
        for ch, ln in zip(b.text, b.lines):
            if ch.isspace():
                if prev_space:
                    continue
                ch = " "
            prev_space = ch == " "
            t += ch
            ls.append(ln)
        out.append(Block(b.kind, t.strip(), ls[len(t) - len(t.lstrip()):] or ls))
    return out


# ---------------------------------------------------------------- sentences

ABBREVIATIONS = ("e.g.", "i.e.", "vs.", "etc.", "Dr.", "Mr.", "Ms.", "No.", "Fig.", "cf.", "approx.")
SENT_END_RE = re.compile(r"[.!?][\"')\]*]*(?=\s+[\"'(\[*]?[A-Z0-9ÇĞİÖŞÜ])")


def sentences(text: str):
    """Yield (start, end, sentence) spans."""
    start = 0
    for m in SENT_END_RE.finditer(text):
        end = m.end()
        before = text[start:end]
        if before.endswith(ABBREVIATIONS) or re.search(r"(^|\s)[A-Z]\.$", before):
            continue
        if re.search(r"\d\.$", before) and re.match(r"\s+\d", text[end:]):
            continue
        if re.search(r"[\"'(]\d+\.$", before):  # a quoted ordinal such as "3. Lig"
            continue
        yield start, end, text[start:end].strip()
        start = end
        while start < len(text) and text[start].isspace():
            start += 1
    if text[start:].strip():
        yield start, len(text), text[start:].strip()


def word_count(s: str) -> int:
    return sum(1 for w in s.split() if re.search(r"\w", w))


# ---------------------------------------------------------------- rules

EMOJI_RE = re.compile(
    "[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F900-\U0001F9FF⭐⬆↔-↪️]"
)
DASH_RE = re.compile(r"—|\s--\s|\s–\s")
NOT_JUST_RE = re.compile(r"\bnot (just|only|merely|simply)\b[^.;:]{0,80}?,?\s*\bbut( also)?\b", re.IGNORECASE)
ADJ = r"[A-Za-z-]+(?:ive|ful|less|able|ible|ous|ent|ant|ic|al)"
TRIPLET_RE = re.compile(rf"\b{ADJ},\s+{ADJ},?\s+and\s+{ADJ}\b")
SUMMARY_HEADING_RE = re.compile(
    r"^(conclusions?|summary|in summary|tl;?dr|key takeaways|takeaways|wrapping up|final thoughts|closing thoughts)$",
    re.IGNORECASE,
)
PERCENT_RE = re.compile(r"\d+(?:[.,]\d+)?\s?%")
DENOMINATOR_RE = re.compile(r"\b\d[\d,]*\s+(?:of|out of)\s+(?:the\s+|all\s+)?\d[\d,]*\b|\b\d+\s*/\s*\d+\b")
BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
CONFIDENCE_RE = re.compile(r"\b(?:90|95|99)\s?%\s+(?:confidence|interval|CI|credible|bound)", re.IGNORECASE)


def check_blocks(path: str, blocks, banned, findings: list) -> None:
    def add(block, i, rule, msg):
        if rule in block.allow:
            return
        findings.append(Finding(path, block.line_at(i), rule, msg))

    section_first_para = False
    for b in blocks:
        text = b.text
        if b.kind == "heading":
            plain = text.strip().rstrip(".")
            if plain.endswith("?"):
                add(b, 0, "question-heading", "heading is a question; state what the section shows")
            if SUMMARY_HEADING_RE.match(plain):
                add(b, 0, "summary-section", f"'{plain}' section; end on the limits, not a recap")
            section_first_para = True
        for m in DASH_RE.finditer(text):
            add(b, m.start(), "em-dash", "dash used as punctuation; use a full stop, comma, colon or brackets")
        for m in EMOJI_RE.finditer(text):
            add(b, m.start(), "emoji", f"emoji {m.group(0)!r}")
        for label, pattern, reason in banned:
            for m in pattern.finditer(text):
                add(b, m.start(), "banned", f"'{m.group(0)}': {reason}")
        for m in NOT_JUST_RE.finditer(text):
            add(b, m.start(), "not-just-but", "'not just X but Y'; say Y")
        for m in TRIPLET_RE.finditer(text):
            add(b, m.start(), "triplet", f"'{m.group(0)}': three adjectives for rhythm; keep the one you can back")
        if b.kind == "heading":
            continue

        lead = re.match(r"\s*\*\*.+?\*\*", text)
        for m in BOLD_RE.finditer(text):
            if lead and m.start() == lead.start() + (len(lead.group(0)) - len(lead.group(0).lstrip())):
                continue
            add(b, m.start(), "bold-claim", f"bold inside a sentence ('{m.group(1)[:40]}'); bold only a lead-in label")

        spans = list(sentences(text))
        if section_first_para and spans and spans[0][2].rstrip("*\"')").endswith("?"):
            add(b, spans[0][0], "rhetorical-opener", "section opens with a question; open with the finding")
        section_first_para = False
        if len(spans) > MAX_PARAGRAPH_SENTENCES:
            add(b, 0, "long-paragraph", f"{len(spans)} sentences (max {MAX_PARAGRAPH_SENTENCES})")
        for k, (s, e, sent) in enumerate(spans):
            n = word_count(sent)
            if n > MAX_SENTENCE_WORDS:
                add(b, s, "long-sentence", f"{n} words (max {MAX_SENTENCE_WORDS})")
            for m in PERCENT_RE.finditer(sent):
                if CONFIDENCE_RE.match(sent[m.start():]):
                    continue
                window = " ".join(x[2] for x in spans[max(0, k - 1) : k + 2])
                if not DENOMINATOR_RE.search(window):
                    add(b, s + m.start(), "bare-percent", f"'{m.group(0)}' without an 'N of M' nearby")


def lint_markdown(path: Path, banned) -> list:
    rel = _rel(path)
    findings: list = []
    text = path.read_text(encoding="utf-8")
    meta, body, start, errors = parse_front_matter(text)
    for e in errors:
        findings.append(Finding(rel, 1, "front-matter", e))
    blocks = markdown_blocks(body, start)
    check_blocks(rel, blocks, banned, findings)
    headings = [b.text.strip().lower() for b in blocks if b.kind == "heading"]
    if not any(h.startswith(("limits", "sınırlar")) for h in headings) and not meta.get("no_limits"):
        findings.append(
            Finding(rel, start, "limits-section", "no '## Limits' section and no 'no_limits: <reason>' in front matter")
        )
    if not any(h.startswith(("reproduc", "kendiniz deneyin")) for h in headings) and not meta.get("no_repro"):
        findings.append(
            Finding(rel, start, "repro-section", "no '## Reproduce' section and no 'no_repro: <reason>' in front matter")
        )
    return findings


def lint_html(path: Path, banned) -> list:
    rel = _rel(path)
    findings: list = []
    check_blocks(rel, html_blocks(path.read_text(encoding="utf-8")), banned, findings)
    return findings


def _rel(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return path.as_posix()


def default_targets():
    out = []
    for d in ("drafts", "posts"):
        out += sorted((ROOT / d).rglob("*.md"))
    return [p for p in out if p.name.lower() not in NOT_POSTS]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", type=Path)
    args = ap.parse_args(argv)
    targets = args.paths or default_targets()
    banned = load_banned()
    findings: list = []
    for p in targets:
        if not p.exists():
            print(f"{p}: no such file", file=sys.stderr)
            return 2
        if p.suffix.lower() in (".html", ".htm"):
            findings += lint_html(p, banned)
        elif p.suffix.lower() == ".md":
            findings += lint_markdown(p, banned)
        else:
            print(f"{p}: not .md or .html", file=sys.stderr)
            return 2
    for f in findings:
        print(f)
    if findings:
        print(f"{len(findings)} finding(s) in {len({f.path for f in findings})} file(s)", file=sys.stderr)
        return 1
    print(f"clean: {len(targets)} file(s)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
