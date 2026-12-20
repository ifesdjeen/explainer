---
name: patch-explainer
version: "2.3.0"
description: Deep explanation of a code change, class, or subsystem, written in the style of Kleppmann / Petrov (Database Internals). Covers before/after, data and control flow, state transitions, assumptions, failure modes, with long-form prose and concrete toy data. Default output is Markdown text in the reply. Produces a self-contained HTML page (CSS diagrams, callouts, interactive quiz) only when the user explicitly asks for HTML, a page, a file, or a visualization. Use when asked to explain a patch/diff/branch/PR, how a class or subsystem works, or produce an onboarding-quality write-up. Triggers on "explain this patch/diff/PR/change", "how does X work", "show me the flow", "write up this change"; HTML mode triggers on "visualize this", "make a page", "as HTML".
---

# Patch Explainer

Explain a code change (or an existing class/subsystem) deeply enough that a reader could review it, and clearly enough that a newcomer could follow it.

## Output Mode

- **Text (default).** Markdown, returned inline in the reply. No file is written. Use this unless the user asks otherwise.
- **HTML (on demand only).** A single self-contained HTML page, written to `$PR_EXPLAINER_OUTPUT` if set, else `/tmp`. Select this mode only when the user explicitly asks for HTML, a page, a file, a visualization, or a quiz. Never infer HTML mode from the size or complexity of the change. If in doubt, produce text.

Both modes share the same analysis and section order. They differ only in rendering; see [Output](#output).

Two halves, fused:

- **Substance** — the analysis discipline: before/after behaviour, data and control flow, state transitions, invariants, assumptions, failure modes. See [analysis_framework.md](references/analysis_framework.md).
- **Form** — long-form prose in the register of Kleppmann's *Designing Data-Intensive Applications* and Petrov's *Database Internals*; diagrams carrying concrete example data; callouts. See [writing_style.md](references/writing_style.md). For HTML mode, see the `tufte` skill and its [html_patterns.md](../tufte/references/html_patterns.md).

## Workflow

1. **Scope the input.** Diff, branch, PR, commit range, or a class/subsystem name. For diffs: `git diff`, `git log -p`, or the PR body. For existing code: read the class and its immediate collaborators.
   - If the subsystem has several modes or paths (for example a read path and a write path), cover one path per page. Ask which path if the request does not say. Name the other paths in one out-of-scope sentence in Background.
   - If a variant shares the path but changes the payload (for example upsert vs append), say so plainly. Name what the page does not explain, such as how the variant builds its payload and how the receiver resolves it. Then cover it, or offer a subsection.
2. **Explore the surroundings.** Read callers, callees, tests, and the data structures the change touches. The Background section is built from this; do not skip it. Aim to answer: what invariants did the surrounding code already rely on?
   - Then read what sits outside the code: linked issues, recently closed bugs in the touched files, design docs, RFC "future work" and "known limitations" sections, incident reports. A prior incident turns a speculative failure mode into a concrete one. Skip this silently when none exist.
3. **Classify the change** (bug fix / feature / refactor / optimisation / cleanup) and locate the *one* mechanism that matters. Everything else in the patch orbits it.
4. **Pick 1–3 diagram families** that can be reused throughout. The same toy dataset should flow through Background, Intuition and Code — a reader who understood the picture once should recognise it every time it reappears. In text mode, diagrams are Markdown tables or numbered step lists; in HTML mode, see `../tufte/references/html_patterns.md`.
5. **Construct toy data.** Small, concrete, named. Three rows, two nodes, one key — enough to show the interesting case and the boundary case. Real values in every diagram; never `<data>` placeholders. Identifiers are short and readable: `N1` for a node, `K1` for a key, never a realistic UUID. Where the toy data is introduced, say once what real identifiers look like ("real ids are UUIDs; this page writes them as N1 and K1").
6. **Write the sections** in the order below. Prose first, then diagrams, then code. Transitions matter: each section should end by motivating the next.
7. **HTML mode only: write the quiz.** Five medium-difficulty multiple-choice questions that require having understood the mechanism, not having memorised identifiers.
8. **Run the checklist** for the selected mode (below). Text mode: return the Markdown inline. HTML mode: write the file and print its path.

## Principles

  * Lead with the problem, not the solution
  * Precision over cleverness
  * Simplicity and straightforwardness over cleverness
  * If you ever feel compelled to write a sentence with an emdash, simplify it
  * Write for the skeptical reader, not the friendly one
  * Keep a clear structure and a short summary; document should save person time
  * No asessment, opinion or verdict: describe what patch does, stick to facts only

## Page Structure

One document, one heading per section, no tabs. Three paragraphs max per section. HTML mode adds a togglable table of contents and a quiz at the end; text mode has neither.
Sections, in order:

### 1. Summary
Two or three sentences. What changed, why, and the single most important consequence. A reviewer pressed for time should be able to stop here.

### 2. Background
Two layers, clearly labelled so the experienced reader can skip the first:

- **Foundations** — the subsystem as it exists before the change, explained for someone who has never seen this codebase. Define every term on first use. Introduce the toy data and the first diagram here. When two components talk over several channels, list every channel: who hosts it, who opens it, what it carries, and its proto or file path. Then state which channel the page covers, by name.
- **Directly relevant context** — the specific code paths, data structures, invariants and prior behaviour that the change depends on or alters. This is where "before" lives.

Out-of-scope paths and payload variants from step 1 are named here, in one sentence each.

### 3. Intuition
The essence of the change, without the code. Walk the toy data through the old path and the new path side by side. Use the before/after diagram family. State the invariant that was broken or the cost that was paid, and how the change repairs it. A reader should finish this section able to predict what the code does.

### 4. Code Walkthrough
Group changes by mechanism, not by file. Order from the core change outward: the central modification first, then the plumbing that enables it, then tests, then incidental cleanup (which may be a single sentence). For each group: a short prose lead-in, then paper-style pseudocode with a source reference (`Class.method`, `path/File.java:start–end`), then commentary on the non-obvious lines. Show raw source or a diff only when exact syntax is the point, for example a one-character fix. Skip boilerplate, getters, and mechanical renames.

### 5. Assumptions and Invariants
What must hold for the change to be correct. For each: why the assumption exists, where in the code it is relied upon, and what breaks if it is violated. One callout per invariant (HTML: definition callout; text: bold label followed by the statement). When a comment, doc, or design note claims a guarantee the code does not enforce, record the mismatch here. Naming what the doc claims and what the code does is a fact, not a verdict.

### 6. Failure Modes and Edge Cases
What can go wrong, per step of the new path. Boundary conditions, partial failure, ordering. If the change introduces new risk, say so plainly. Where a failure mode is subtle, show it with the same diagram family and toy data.

Run two prompt lists before writing:

- **Timing:** the event arriving mid-failover, mid-config-reload, or mid-leadership-change; a health check passing just before the process dies; two writers on the same key.
- **Partial failure:** process down but sidecar up; disk slow but alive; connection pool exhausted while health reports fine; unreachable by some peers only.

### 7. Key Insights
Three to five bullets: the finding a reviewer must not miss, residual risks, and — only if warranted — recommendations. Optionally, one bullet or sidenote on the obvious alternative design and why the code does not use it (for example reordering vs strict contiguity). No separate section for it.

### 8. Quiz *(HTML mode only)*
Five interactive multiple-choice questions. Clicking an option reveals correct/incorrect and a one- or two-sentence explanation referencing the relevant section. Medium difficulty: answerable by someone who understood Intuition and Code Walkthrough; not answerable by pattern-matching identifiers; no trick questions.

For **existing code** (class/subsystem rather than a patch), replace "before/after" framing with "without/with this component" and replace Code Walkthrough with *Key Workflows*: trace two or three central paths through the code, each as pseudocode with a source reference.

- **Intuition for existing code.** With no before/after, contrast the real mechanism with the obvious alternative. Show why the alternative fails on the toy data. Label the alternative as hypothetical in its heading, and say what the code does instead.
- **Key Workflows for "how does X hand over / when does X happen" questions.** Include a field-by-field table of what crosses the boundary (request fields, schema metadata keys) with toy values; a trigger table (event | condition | what is sent); and the exact storage paths or keys each side writes (e.g. `data/{keyspace}/{table}-{tableId}/oa-{gen}-big-Data.db`, `commitlog/CommitLog-8-{segmentId}.log`).

## Output

### Text mode (default)

- Markdown, returned inline. No file, no TOC, no quiz.
- `##` per section, same order as above.
- Diagrams become Markdown tables (state, before/after, data layout) or numbered step lists (timelines, control flow). Toy data still appears in every diagram; never placeholders.
- Pseudocode in a fenced block with no language tag: numbered lines, `←` for assignment, `▷` notes only where a step's purpose or a hazard is not obvious; never invented values. The source reference goes on the line below the block.
- Raw code and diffs in fenced blocks with a language tag (`diff` for diffs).
- Callouts are a bold label on its own line (`**Invariant:**`, `**Edge case:**`, `**Warning:**`, `**Definition:**`) followed by the statement.
- No ASCII-art box diagrams; if a relationship cannot be shown as a table or list, describe it in prose.

### HTML mode (on demand)

- **One self-contained HTML file** with inline CSS and JS. No external resources.
- **Location:** the directory `$PR_EXPLAINER_OUTPUT` if set, else `/tmp`. Filename prefixed with today's date: `<dir>/YYYY-MM-DD-explanation-<slug>.html`. Print the path when done.
- **Responsive** — readable on a phone: fluid widths, `max-width` on prose, diagrams that wrap or scroll horizontally.
- **Diagrams are HTML/CSS**, never ASCII art, never `<img>`. Lists are `<ul>`/`<ol>`. Tabular data is `<table>`.
- **Pseudocode in `pre.algo`** (see `../tufte/references/html_patterns.md`). Raw code only when exact syntax is the point.
- **Code in `<pre>`.** Any custom block that holds code or a diff must have `white-space: pre` or `pre-wrap`. Per-line spans are `inline-block`, never `block`; no `<br>` inside `<pre>`.
- **Callouts** for definitions, invariants, edge cases, and warnings — four visually distinct classes, used consistently.
- **Tufte layout** from the `tufte` skill, [template.html](../tufte/references/template.html): copy it, replace the `<article>` content, keep style, chrome and script unchanged.
- **Revision ids, TOC, highlights, reading line, night mode:** as the `tufte` skill describes. Follow its rules; never remove or rewrite the chrome.
- **Quiz** at the end.

## Revising a page

- Follow the revision rules of the `tufte` skill: every added or rewritten block gets the next `data-rev`.
- Back up the current file before each edit (`cp page.html page.html.bak`).
- Edit the copy in `$PR_EXPLAINER_OUTPUT`. Keep no second copy in `/tmp`.
- Before editing, check the file has not changed since the last write (compare mtime or hash). If it has, ask the user before overwriting.
- After restructuring, tell the user that highlights on removed text show as "detached" in the Notes tab, because notes re-anchor by quote.
- Run `python3 -I ../tufte/scripts/check_page.py <page> ../tufte/references/template.html` before saving.

## Prioritisation

Spend words on: the critical path, high-risk code (error handling, resource lifecycle), non-obvious logic, and the contracts between components. Compress or omit: boilerplate, mechanical renames, standard patterns applied correctly, trivial low-risk edits.

## Checklist

### Text mode

- Output is Markdown inline; no file was written.
- Every table or step list contains real example values — no placeholders.
- The same toy data appears in Background, Intuition and at least one later section.
- Every code block is pseudocode with a source reference below it, unless exact syntax is the point.
- Pseudocode blocks have no language tag; every other fenced block has one.
- No first-person singular; no filler openers; every section ends by handing off to the next.
- No TOC, no quiz.

### HTML mode

Scan the HTML source before writing it:

- `python3 -I ../tufte/scripts/check_page.py <page> ../tufte/references/template.html` passes.
- Every code block is `pre.algo` pseudocode with a `Source:` caption, unless exact syntax is the point.
- Algorithm line numbers are CSS-generated, not typed.
- Every `<pre>` or code container has `white-space: pre` / `pre-wrap` in its CSS.
- No `display: block` on `pre .add/.del/.ctx/.hl`; no `<br>` inside `<pre>`.
- Every diagram contains real example values — no placeholders.
- The same toy data appears in Background, Intuition and at least one later section.
- Page starts from `../tufte/references/template.html`; no `{{placeholders}}` remain.
- Every `<section>` has a unique `id`; TOC drawer, selection bar, comment popover and annotation script are intact.
- Sidenotes and margin notes sit in `<p>` and have unique `for`/`id` pairs.
- Quiz JS handles all five questions; each option has feedback text.
- No first-person singular; no filler openers; every section ends by handing off to the next.
- File path begins with today's date and lives outside the repo.
