"""Pre-save checks for a Tufte HTML page built from references/template.html.

Usage: python3 -I scripts/check_page.py PAGE.html references/template.html
Prints one line per problem and exits 1 if there are any.
"""
import re
import sys
from collections import Counter
from html.parser import HTMLParser

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
NOT_PROSE = {"script", "style", "pre", "code"}


class Checker(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.errors, self.ids = [], [], Counter()
        self.quiz = []  # buttons with data-fb, one entry per .quiz-q
        self.section = None  # id of the open <section>

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids[a["id"]] += 1
        if tag == "br" and "pre" in self.stack:
            self.errors.append(f"line {self.getpos()[0]}: <br> inside <pre>")
        if "quiz-q" in (a.get("class") or "").split():
            self.quiz.append(0)
        if tag == "button" and "data-fb" in a and self.quiz:
            self.quiz[-1] += 1
        if self.stack[-1:] == ["section"] and tag not in ("h2", "h3") and self.section != "quiz" \
                and not (a.get("data-rev") or "").isdigit():
            self.errors.append(f"line {self.getpos()[0]}: <{tag}> in a section has no data-rev=\"N\"")
        if tag == "section":
            self.section = a.get("id")
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"line {self.getpos()[0]}: </{tag}> closes <{self.stack[-1] if self.stack else 'nothing'}>")
            if tag in self.stack:  # resync so one slip does not cascade
                while self.stack.pop() != tag:
                    pass
            return
        self.stack.pop()

    def handle_data(self, data):
        if "—" in data and not NOT_PROSE & set(self.stack):
            self.errors.append(f"line {self.getpos()[0]}: em dash in prose: {data.strip()[:60]!r}")


def main(page_path, template_path):
    page = open(page_path, encoding="utf-8").read()
    template = open(template_path, encoding="utf-8").read()
    c = Checker()
    c.feed(page)
    c.close()
    errors = c.errors
    if c.stack:
        errors.append(f"unclosed tags at end: {c.stack}")
    errors += [f"duplicate id {i!r} ({n}x)" for i, n in c.ids.items() if n > 1]
    if any(n != 4 for n in c.quiz):
        errors.append(f"quiz: want 4 button[data-fb] per .quiz-q, got {c.quiz}")
    for s in ("{{", "<!--"):
        if s in page:
            errors.append(f"{s!r} found at line {page[:page.index(s)].count(chr(10)) + 1}")
    # rsplit: the template's header comment also mentions </article>. Pages drop template comments.
    chrome = re.sub(r"<!--.*?-->\n?", "", template.rsplit("</article>", 1)[1], flags=re.S)
    if "</article>" not in page or page.rsplit("</article>", 1)[1] != chrome:
        errors.append("chrome after </article> differs from template")
    for e in errors:
        print(e)
    return 1 if errors else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
