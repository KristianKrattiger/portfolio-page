"""Minimal stdlib-only Markdown to HTML renderer for research write-ups on krattiger.dev.

Supports YAML frontmatter, headings (h2-h4), paragraphs, blockquotes, unordered/ordered lists,
GFM pipe tables, horizontal rules, images (<figure>), and inline strong/em/code/links.
Zero external dependencies.
"""
from __future__ import annotations

import html
import re

e = html.escape

_INLINE_CODE_RE = re.compile(r"`([^`]+)`")
_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
_BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
_ITALIC_RE = re.compile(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)")
_IMG_RE = re.compile(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$")
_OL_RE = re.compile(r"^\s*\d+\.\s+(.*)$")
_UL_RE = re.compile(r"^\s*[-*]\s+(.*)$")
_TABLE_SEP_RE = re.compile(r"^\s*\|?(?:\s*:?-{3,}:?\s*\|)+\s*:?-{3,}:?\s*\|?\s*$")


def parse_frontmatter(raw: str) -> tuple[dict, str]:
    """Parse simple YAML frontmatter (title, date, summary, tags list)."""
    lines = raw.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, raw
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return {}, raw
    meta: dict = {}
    cur_list_key: str | None = None
    for ln in lines[1:end]:
        s = ln.strip()
        if not s:
            continue
        if s.startswith("- ") and cur_list_key:
            meta[cur_list_key].append(s[2:].strip().strip('"').strip("'"))
            continue
        cur_list_key = None
        if ":" in s:
            k, _, v = s.partition(":")
            k = k.strip()
            v = v.strip()
            if not v:
                meta[k] = []
                cur_list_key = k
            else:
                if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
                    v = v[1:-1]
                meta[k] = v
    body = "\n".join(lines[end + 1 :]).lstrip("\n")
    return meta, body


def _slugify(text: str, seen: set[str]) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "sec"
    cand = base
    n = 2
    while cand in seen:
        cand = f"{base}-{n}"
        n += 1
    seen.add(cand)
    return cand


def _render_inline(text: str, link_rewrites: dict[str, str] | None = None) -> str:
    """Render inline code, links, bold, and italic safely with HTML escaping."""
    # Protect inline code first so markdown syntax inside backticks is never parsed.
    code_slots: list[str] = []

    def _sub_code(m: re.Match) -> str:
        idx = len(code_slots)
        code_slots.append(f"<code>{e(m.group(1))}</code>")
        return f"\x00CODE{idx}\x00"

    work = _INLINE_CODE_RE.sub(_sub_code, text)

    # Protect markdown links next (preserving inner inline code/bold/italic).
    link_slots: list[str] = []

    def _sub_link(m: re.Match) -> str:
        idx = len(link_slots)
        label_raw = m.group(1)
        href = m.group(2).strip()
        if link_rewrites and href in link_rewrites:
            href = link_rewrites[href]
        rel_attr = ' rel="noreferrer"' if href.startswith(("http://", "https://")) else ""
        label_html = _format_emphasis(e(label_raw))
        link_slots.append(f'<a href="{e(href)}"{rel_attr}>{label_html}</a>')
        return f"\x00LINK{idx}\x00"

    work = _LINK_RE.sub(_sub_link, work)
    work = _format_emphasis(e(work))

    for idx, html_snip in enumerate(link_slots):
        work = work.replace(f"\x00LINK{idx}\x00", html_snip)
    for idx, html_snip in enumerate(code_slots):
        work = work.replace(f"\x00CODE{idx}\x00", html_snip)
    return work


def _format_emphasis(escaped: str) -> str:
    out = _BOLD_RE.sub(r"<strong>\1</strong>", escaped)
    out = _ITALIC_RE.sub(r"<em>\1</em>", out)
    return out


def _split_table_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def render_markdown(
    body: str,
    *,
    img_prefix: str = "",
    link_rewrites: dict[str, str] | None = None,
) -> tuple[str, list[tuple[str, str]]]:
    """Convert Markdown body to clean HTML plus a list of (id, heading_text) TOC entries."""
    lines = body.splitlines()
    n = len(lines)
    i = 0
    out: list[str] = []
    toc: list[tuple[str, str]] = []
    seen_ids: set[str] = {"main", "top", "toc"}

    while i < n:
        ln = lines[i]
        s = ln.strip()
        if not s:
            i += 1
            continue

        # Horizontal rule
        if s in ("---", "***", "___"):
            out.append("<hr>")
            i += 1
            continue

        # Headings (##, ###, ####)
        if s.startswith("#"):
            m = re.match(r"^(#{1,4})\s+(.*)$", s)
            if m:
                lvl = min(4, max(2, len(m.group(1))))
                raw_h = m.group(2).strip()
                plain_h = re.sub(r"[`*_]", "", raw_h)
                hid = _slugify(plain_h, seen_ids)
                if lvl == 2:
                    toc.append((hid, plain_h))
                cls = ' class="band"' if lvl == 2 else ""
                out.append(f'<h{lvl}{cls} id="{hid}">{_render_inline(raw_h, link_rewrites)}</h{lvl}>')
                i += 1
                continue

        # Standalone image -> <figure>
        m_img = _IMG_RE.match(s)
        if m_img:
            alt = m_img.group(1).strip()
            src = m_img.group(2).strip()
            if src.startswith("./figures/"):
                src = img_prefix + src[len("./figures/") :]
            out.append(
                f'<figure class="writeup-fig">'
                f'<img src="{e(src)}" alt="{e(alt)}">'
                f'<figcaption>{e(alt)}</figcaption>'
                f"</figure>"
            )
            i += 1
            continue

        # Blockquote
        if s.startswith(">"):
            bq_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(lines[i].strip()[1:].lstrip())
                i += 1
            # Join lines, honoring double-space breaks
            parts = []
            cur: list[str] = []
            for bl in bq_lines:
                if not bl:
                    if cur:
                        parts.append("<p>" + _render_inline(" ".join(cur), link_rewrites) + "</p>")
                        cur = []
                else:
                    cur.append(bl)
            if cur:
                parts.append("<p>" + _render_inline(" ".join(cur), link_rewrites) + "</p>")
            out.append(f'<blockquote class="verdict-box">{"".join(parts)}</blockquote>')
            continue

        # GFM table
        if "|" in s and i + 1 < n and _TABLE_SEP_RE.match(lines[i + 1]):
            headers = _split_table_row(s)
            i += 2
            rows: list[list[str]] = []
            while i < n and lines[i].strip() and "|" in lines[i]:
                rows.append(_split_table_row(lines[i]))
                i += 1
            ths = "".join(f'<th scope="col">{_render_inline(h, link_rewrites)}</th>' for h in headers)
            trs = []
            for r in rows:
                tds = "".join(f"<td>{_render_inline(c, link_rewrites)}</td>" for c in r)
                trs.append(f"<tr>{tds}</tr>")
            out.append(
                '<div class="scroll" role="region" aria-label="Data table" tabindex="0">'
                f'<table><thead><tr>{ths}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>'
            )
            continue

        # Unordered list
        if _UL_RE.match(ln):
            items: list[str] = []
            while i < n and _UL_RE.match(lines[i]):
                items.append(_UL_RE.match(lines[i]).group(1).strip())
                i += 1
            lis = "".join(f"<li>{_render_inline(it, link_rewrites)}</li>" for it in items)
            out.append(f'<ul class="writeup-list">{lis}</ul>')
            continue

        # Ordered list
        if _OL_RE.match(ln):
            items = []
            while i < n and _OL_RE.match(lines[i]):
                items.append(_OL_RE.match(lines[i]).group(1).strip())
                i += 1
            lis = "".join(f"<li>{_render_inline(it, link_rewrites)}</li>" for it in items)
            out.append(f'<ol class="writeup-list">{lis}</ol>')
            continue

        # Paragraph (accumulate until blank line or block starter)
        para_lines = [s]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith(("#", ">"))
                or nxt in ("---", "***", "___")
                or _IMG_RE.match(nxt)
                or _UL_RE.match(lines[i])
                or _OL_RE.match(lines[i])
                or ("|" in nxt and i + 1 < n and _TABLE_SEP_RE.match(lines[i + 1]))
            ):
                break
            para_lines.append(nxt)
            i += 1
        out.append(f'<p>{_render_inline(" ".join(para_lines), link_rewrites)}</p>')

    return "\n".join(out), toc
