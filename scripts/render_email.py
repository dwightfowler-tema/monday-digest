#!/usr/bin/env python3
"""Turn a digest's Markdown into the two email bodies.

Usage: python3 scripts/render_email.py digests/YYYY-MM-DD.md
Writes email-html.out (formatted, for htmlBody) and email-text.out
(plain text with no Markdown, for body) in the current directory.
Only uses the Python standard library. Handles the digest format in
DIGEST.md: # and ## headings, "- " bullets, **bold**, `code`, [text](url).
"""
import html
import re
import sys

LINK = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
BOLD = re.compile(r"\*\*(.+?)\*\*")
CODE = re.compile(r"`([^`]+)`")
BARE_URL = re.compile(r"(?<![\"'=>])(https?://[^\s<)]+)")


def inline_html(text):
    parts, last = [], 0
    for m in LINK.finditer(text):
        parts.append(("t", text[last:m.start()]))
        parts.append(("a", m.group(1), m.group(2)))
        last = m.end()
    parts.append(("t", text[last:]))
    out = []
    for p in parts:
        if p[0] == "a":
            label = html.escape(p[1])
            out.append(f'<a href="{html.escape(p[2], quote=True)}" style="color:#1a5fb4">{label}</a>')
        else:
            s = html.escape(p[1], quote=False)
            s = BOLD.sub(r"<b>\1</b>", s)
            s = CODE.sub(r'<code style="background:#f2f2f2;padding:0 3px">\1</code>', s)
            s = BARE_URL.sub(r'<a href="\1" style="color:#1a5fb4">\1</a>', s)
            out.append(s)
    return "".join(out)


def inline_text(text):
    text = LINK.sub(r"\1: \2", text)
    text = BOLD.sub(r"\1", text)
    return CODE.sub(r"\1", text)


def render(md):
    h, t, in_list = [], [], False
    for raw in md.splitlines():
        line = raw.rstrip()
        bullet = line.startswith("- ")
        if in_list and not bullet:
            h.append("</ul>")
            in_list = False
        if not line:
            t.append("")
            continue
        if line.startswith("## "):
            title = line[3:]
            h.append(f'<h2 style="font-size:17px;margin:20px 0 6px;border-bottom:1px solid #ddd">{inline_html(title)}</h2>')
            t += [inline_text(title).upper()]
        elif line.startswith("# "):
            title = line[2:]
            h.append(f'<h1 style="font-size:21px;margin:0 0 4px">{inline_html(title)}</h1>')
            t += [inline_text(title), "=" * len(inline_text(title))]
        elif bullet:
            if not in_list:
                h.append('<ul style="padding-left:20px;margin:6px 0">')
                in_list = True
            h.append(f'<li style="margin:0 0 8px">{inline_html(line[2:])}</li>')
            t.append("* " + inline_text(line[2:]))
        else:
            h.append(f'<p style="margin:4px 0;color:#555">{inline_html(line)}</p>')
            t.append(inline_text(line))
    if in_list:
        h.append("</ul>")
    body = "\n".join(h)
    page = ('<div style="font-family:Arial,Helvetica,sans-serif;font-size:15px;'
            'line-height:1.45;color:#222;max-width:720px">\n' + body + "\n</div>\n")
    return page, "\n".join(t).strip() + "\n"


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: render_email.py digests/YYYY-MM-DD.md")
    with open(sys.argv[1], encoding="utf-8") as f:
        page, text = render(f.read())
    with open("email-html.out", "w", encoding="utf-8") as f:
        f.write(page)
    with open("email-text.out", "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote email-html.out ({len(page)} chars) and email-text.out ({len(text)} chars)")


if __name__ == "__main__":
    main()
