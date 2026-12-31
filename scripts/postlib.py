"""Shared helpers: read a markdown post with its front matter.

Front matter is a small subset of YAML, parsed here so the scripts need no YAML package:

    ---
    title: Two Whisper models agreeing is not a label on phone audio
    date: 2026-12-08
    slug: phone-asr-agreement
    status: draft            # draft | published
    lang: tr                 # optional: a post in Turkish, on a page in Turkish. Without it the post is English.
    translation: phone-asr   # optional: slug of the same post in the other language. Each names the other.
    summary: One or two plain sentences, shown under the title.
    description: Optional, at most 160 characters, for search results. Defaults to summary.
    related_prs:
      - seslen-tr/turkce-normalize#4
    blocked:
      - Doruk checks the client contract.
    part: Text to speech     # where in the pipeline it goes wrong, shown beside the summary and in the lists
    went_in: [person] onu | that one        # what the machine was given, and a gloss; for the lists
    came_out: [wrong] 10 | ten              # what came back
    picture: /assets/sound/x.webp 0 .5      # home page only: the sound that went in, and the part of its picture
    hear: /assets/audio/x.wav | 5 | 0 2.1 | Hear it | what it was heard as    # home page only: file, seconds, part
    caption: One letter, two bytes          # home page only: a line where there is nothing to hear
    related:                 # optional, slugs of the posts to read next
      - tts-numbers
    ---

`went_in` and `came_out` may start with flags: [person] for words somebody said, [wrong] to print the whole of it
in pink, [en] when it is not Turkish. They may hold HTML; <i class="x"> marks only the wrong part.

Scalars are `key: value`. Lists are `key:` followed by `  - item` lines. A `#` starts a comment
only at the start of a line or after whitespace.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

LIST_KEYS = {"related_prs", "blocked", "notes", "related"}
REQUIRED = ("title", "date", "slug", "status", "summary")
STATUSES = ("draft", "published")
LANGS = ("en", "tr")


@dataclass
class Post:
    path: Path
    meta: dict
    body: str
    body_start_line: int  # 1-based line number of the first body line
    errors: list = field(default_factory=list)

    @property
    def publishable(self) -> bool:
        return not self.errors and self.meta.get("status") == "published" and not self.meta.get("blocked")


def _strip_comment(value: str) -> str:
    return re.split(r"\s#", value, maxsplit=1)[0].rstrip()


def parse_front_matter(text: str):
    """Return (meta, body, body_start_line, errors)."""
    lines = text.replace("\r\n", "\n").split("\n")
    if not lines or lines[0].strip() != "---":
        return {}, text.replace("\r\n", "\n"), 1, ["missing front matter (first line must be ---)"]
    meta: dict = {}
    errors: list = []
    current_list = None
    for i in range(1, len(lines)):
        line = lines[i]
        if line.strip() == "---":
            body = "\n".join(lines[i + 1 :])
            for key in REQUIRED:
                if not meta.get(key):
                    errors.append(f"front matter: missing '{key}'")
            if meta.get("status") and meta["status"] not in STATUSES:
                errors.append(f"front matter: status must be one of {STATUSES}")
            if meta.get("lang", "en") not in LANGS:
                errors.append(f"front matter: lang must be one of {LANGS}")
            if meta.get("slug") and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", meta["slug"]):
                errors.append("front matter: slug must be lower-case words joined by '-'")
            if meta.get("translation") and meta["translation"] == meta.get("slug"):
                errors.append("front matter: translation must be another post")
            if meta.get("date") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", meta["date"]):
                errors.append("front matter: date must be YYYY-MM-DD")
            return meta, body, i + 2, errors
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m_item = re.match(r"^\s+-\s+(.*)$", line)
        if m_item and current_list is not None:
            meta[current_list].append(_strip_comment(m_item.group(1)))
            continue
        m_key = re.match(r"^([a-z_]+):\s*(.*)$", line)
        if not m_key:
            errors.append(f"front matter line {i + 1}: cannot parse {line!r}")
            continue
        key, value = m_key.group(1), _strip_comment(m_key.group(2))
        if key in LIST_KEYS:
            meta[key] = []
            current_list = key
            if value and value != "[]":
                errors.append(f"front matter: '{key}' must be a list of '  - item' lines")
        else:
            meta[key] = value
            current_list = None
    return meta, "", len(lines) + 1, ["front matter is not closed with ---"]


def read_post(path: Path) -> Post:
    text = path.read_text(encoding="utf-8")
    meta, body, start, errors = parse_front_matter(text)
    return Post(path=path, meta=meta, body=body, body_start_line=start, errors=errors)
