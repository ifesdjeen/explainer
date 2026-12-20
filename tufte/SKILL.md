---
name: tufte
description: Render a document (a spec, an explanation, a report, notes) as one self-contained Tufte-style HTML page with a TOC drawer, highlights and comments, a reading line, night mode and a revision gutter. Use when asked to render, publish or show a document as HTML, or when another skill (patch-explainer) asks for an HTML page.
---

# Tufte HTML page

One self-contained HTML file: inline CSS and JS, no external resources. The page keeps the document's own structure; this skill gives the form, not the content.

## Build

1. Copy [template.html](references/template.html). Replace `{{title}}` and the content between `<article>` and `</article>`. Delete the template's comments. Keep `<style>` and everything after `</article>` byte for byte.
2. One `<section id="...">` per top-level part of the document, each with an `<h2>`; subsections use `<h3>`. Ids are unique. The TOC is built from the headings; never write one by hand.
3. Map the document's parts to components from [html_patterns.md](references/html_patterns.md): prose in `<p>`, lists in `<ul>`/`<ol>`, tables in `<table>`, code in `<pre>`, pseudocode in `pre.algo`, callouts (`def`, `insight`, `edge`, `warn`), sidenotes inside `<p>`, diagrams in HTML and CSS. No ASCII-art boxes, no images.
4. Set revision ids (below) on every block.
5. Run `python3 -I scripts/check_page.py <page> references/template.html`. Fix every line it prints.
6. Save as `YYYY-MM-DD-<slug>.html`. Print the path.

## Revision ids

- Every direct child of a `<section>`, except `h2`/`h3` and a section with id `quiz`, carries `data-rev="N"`.
- N is the page revision that last wrote the block: `1` on the first write.
- A revision takes the highest N on the page plus one and sets it on every block it adds or rewrites. Untouched blocks keep theirs.
- The reader toggles the revision gutter with `r` or its button: a hairline far left of each block, labelled `rN`, newer darker. Hidden by default.

## Revising a page

- Back up the file first: `cp page.html page.html.bak`.
- If the file changed since the last write, ask before overwriting.
- After restructuring, tell the user that notes on removed text show as "detached" in the Notes tab, because notes re-anchor by quote.

## Chrome the template gives

The TOC drawer (`☰` or `t`), highlights and comments (persisted per file, exportable as Markdown), the reading line (any input with hover), night mode (`☾` or `n`) and the revision gutter (`r` or its button). Never remove or rewrite them.
