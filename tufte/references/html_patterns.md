# HTML Patterns

Components for the single-file HTML output. Start from [template.html](template.html): copy it, replace the content inside `<article>`, keep the `<style>`, chrome and `<script>` blocks unchanged. Everything is inline; no external resources. Every diagram is pure HTML + CSS — no `<canvas>`, no `<svg>` unless a curve is truly unavoidable, no ASCII art, no images.

## Page Template

The template implements four things. Do not reimplement them per page.

**Tufte layout.** Cream background, ET Book–style serif stack, italic headings, a 55% text column and a right margin for notes. No external font files: the stack falls back to Palatino/Georgia.

- Wrap each section in `<section id="…"><h2>…</h2>`. Use `<h3>` for subsections. Ids must be unique.
- Text, lists, callouts, tables, quiz and `pre` take 55% width. Add `class="wide"` to `pre` and `table` that need 90%. Diagrams are 90% by default.
- Open a section with `<span class="newthought">…</span>`.
- Sidenotes (numbered) and margin notes (unnumbered) sit inside a `<p>`. Use them for asides, citations of file:line, and "why not X" remarks. Put load-bearing content in the main column. On narrow screens they collapse behind a toggle.

```html
<p>Text.<label for="sn-1" class="margin-toggle sidenote-number"></label><input type="checkbox" id="sn-1" class="margin-toggle"><span class="sidenote">Numbered aside.</span></p>
<p>Text.<label for="mn-1" class="margin-toggle">&#8853;</label><input type="checkbox" id="mn-1" class="margin-toggle"><span class="marginnote">Unnumbered aside.</span></p>
```

Every `for`/`id` pair must be unique across the page. Never put a sidenote inside a `li`, callout or table.

**Togglable TOC.** A fixed `☰` button opens a left drawer; the `t` key does too. The drawer lists all `h2`/`h3`, tracks the current section and remembers its open state. Do not write a TOC by hand: the script builds it from headings.

**Highlights and comments.** The reader selects text; a small bar offers *Highlight* and *Comment*. Clicking a mark reopens its popover for edit or delete. The drawer's *Notes* tab lists all notes, jumps to them and copies them as Markdown. Notes persist in `localStorage`, keyed by file path, and re-anchor by quote if the text shifts.

**Reading line.** A faint band, the full width of the window, marks the text line under the pointer. It follows the mouse and scrolling, and hides between paragraphs, over the drawer, on touch screens and in print. Its strength is the alpha in `#pe-line`. A single click on a text line highlights that line as a regular note, and a second click removes it. Highlights with a comment stay, and a click on one opens its popover; double-clicks, drags, links, buttons, marks and `.noannot` content are left alone.

**Revision gutter.** Hidden by default. The `r` key or the `Show r1–rN` button (top right) toggles it. Each block with `data-rev="N"` then gets a 1px line far left of the text, clear of quotes and callout borders, labelled `rN` like `git blame`. Newer revisions are darker. Narrow screens and print never show it. The writer sets `data-rev` on every direct child of a section; the script draws the rest.

**Night mode.** A `☾ Night` button (top right, or the `n` key) switches the page to a near-black theme, the cream light theme inverted. The choice is shared by every page and applied before first paint; printing stays light. Colours come from the tokens in `:root`, overridden under `html.night`, so page-specific styles must use the tokens, never literal colours.

- Add `class="noannot"` to anything whose text changes at runtime or must not be annotated (the quiz section already has it).
- Do not add `<mark>` elements by hand; `mark.pe-mark` belongs to the script. For author emphasis in code, use `span.hl`.
- Do not wrap article text in elements that the script would mistake for UI. Keep `.pe-ui` markup outside `<article>`.

## Callouts

```html
<div class="callout def"><span class="label">Definition</span>
  <p><strong>Ballot</strong> — a monotonically increasing <code>(epoch, counter, nodeId)</code> triple that orders competing proposals. Two ballots compare first by epoch, then counter, then nodeId.</p>
</div>

<div class="callout insight"><span class="label">Insight</span>
  <p>The fix does not add a new check; it moves an existing check to before the write, so the invariant is enforced rather than observed.</p>
</div>

<div class="callout edge"><span class="label">Edge case</span>
  <p>When the batch is empty, <code>lastKey</code> is <code>null</code> and the comparison on line 212 short-circuits — the new code must preserve that.</p>
</div>

<div class="callout warn"><span class="label">Warning</span>
  <p>The retry loop has no upper bound. Under sustained contention this path spins; nothing in the patch addresses it.</p>
</div>
```

## Algorithm (paper-style pseudocode)

The default for code. In the style of LaTeX `algorithmic`; the `pre.algo` CSS is in the template.

```html
<pre class="algo wide"><code><span class="hdr"><b>Algorithm 2</b> Logged batch</span>
<span class="l"><b>fn</b> <span class="sc">MutateAtomically</span>(<i>M</i>, <i>cl</i>) <span class="c">Runs once per client batch, never on a replay.</span></span>
<span class="l"><span class="in"></span><i>id</i> &larr; <span class="sc">NextTimeUUID</span>() <span class="c">Replay reads the id back from the batchlog and never draws a new one.</span></span>
<span class="l"><span class="in"></span><b>for each</b> <i>m</i> &isin; <i>M</i> <b>do</b></span>
<span class="l"><span class="in"></span><span class="in"></span><i>handlers</i>[<i>m</i>] &larr; <span class="sc">WrapBatchResponseHandler</span>(<i>m</i>, <i>cl</i>) <span class="c">Checks availability before any write is sent.</span></span>
<span class="l hl"><span class="in"></span><span class="sc">SyncWriteToBatchlog</span>(<i>M</i>, <i>id</i>) <span class="c">Durable before any mutation is sent, so a coordinator crash leaves a replayable batch.</span></span>
<span class="l"><span class="in"></span><span class="sc">SyncWriteBatchedMutations</span>(<i>handlers</i>)</span>
<span class="l"><b>fn</b> <span class="sc">ProcessBatchlogEntries</span>(<i>rows</i>) <span class="c">Runs on every replay pass.</span></span>
<span class="l"><span class="in"></span><b>for each</b> <i>r</i> &isin; <i>rows</i> <b>do</b></span>
<span class="l"><span class="in"></span><span class="in"></span><b>if</b> <span class="sc">Replay</span>(<i>r</i>) = 0 <b>then</b> <span class="sc">Remove</span>(<i>r</i>.<i>id</i>) <span class="c">No mutation was sent, so the entry can go now.</span></span></code></pre>
<p class="caption">Source: <code>StorageProxy.mutateAtomically</code>, <code>src/java/org/apache/cassandra/service/StorageProxy.java:1204–1225</code>; <code>BatchlogManager.processBatchlogEntries</code>, <code>src/java/org/apache/cassandra/batchlog/BatchlogManager.java:271–286</code> (Cassandra 5.0.0).</p>
```

- Header line `<span class="hdr"><b>Algorithm N</b> Title</span>`; the CSS draws the top, header and bottom rules.
- One `<span class="l">` per line, separated by real newlines. Lines are `inline-block`, never `block`. Line numbers come from a CSS counter; never type them.
- Indent with one `<span class="in"></span>` per level, never with spaces. The `.in` spans of consecutive lines join into a vertical guide that runs from a block's first body line to its last, so a block needs no closing line.
- Keywords in bold: `fn`, `if … then`, `else`, `for each … do`, `when`, `return`. Never write `end fn`, `end if` or any other `end …` line: the guide shows where a block ends. Function names in small caps (`.sc`). Variables in italics.
- `←` for assignment; math symbols `∈ ∧ ∨ ∅ ≥ ↦`. Key lines carry `class="l hl"`.
- A note is `<span class="c">` at the end of a line; it renders right-aligned on the same line, small and muted, after a `▷`. A note says what the step is for, or what is not obvious: an ordering reason, a hazard, why the code avoids the obvious choice. One sentence.
- Most lines have no note. A note never restates the code and never shows invented values. A value appears only when it comes from a real run, fixture or test.
- Under the block: `<p class="caption">Source: Class.method, path/File.java:start–end.</p>`.
- Steps that run at different times stay separate functions. Above, `MutateAtomically` draws the batch id once per client batch and `ProcessBatchlogEntries` runs on every replay pass. Merging them would suggest a new id on each replay, which is wrong.

## Code Blocks and Diffs

Use raw source only when exact syntax is the point, for example a one-character fix. Always `<pre>`. Escape `<`, `>`, `&`. For diffs, wrap lines in `span.add` / `span.del` / `span.ctx`; use `span.hl` to draw the eye to a single line in a non-diff excerpt.

```html
<pre><code><span class="ctx">  public void apply(PartitionUpdate update, CassandraWriteContext context, boolean updateIndexes) {</span>
<span class="del">-     mt.put(update, opGroup);</span>
<span class="del">-     if (updateIndexes) indexManager.index(update, opGroup);</span>
<span class="add">+     if (updateIndexes) indexManager.index(update, opGroup);</span>
<span class="add">+     mt.put(update, opGroup);</span>
<span class="ctx">  }</span></code></pre>
<p class="caption"><code>ColumnFamilyStore.apply</code>, simplified toy patch: the index update now precedes the memtable write.</p>
```

Keep one span per source line, separated by a literal newline. Line spans must stay `inline-block`; never make them `display: block` — combined with the newline that doubles the line spacing. Never use `<br>` inside `<pre>`.

If a custom `div` is ever used for code instead of `<pre>`, it must carry `class="pre-wrap"` or inline `style="white-space: pre-wrap"`.

## Diagram Family: Data Flow

Boxes connected by labelled arrows. **Arrow labels carry the actual value in flight**, boxes show their state with real data.

```html
<figure class="diagram">
  <div class="flow">
    <div class="box"><span class="name">Client</span>PUT k1=v2</div>
    <div class="arrow">k1=v2, ts=17</div>
    <div class="box"><span class="name">Coordinator</span>pending: {k1→17}</div>
    <div class="arrow">Write(k1,v2,17)</div>
    <div class="box"><span class="name">Replica A</span>k1=v1@12<br>k2=v9@15</div>
  </div>
  <figcaption>Step 1–2: the coordinator assigns timestamp 17 and forwards to replica A, which still holds the older <code>k1=v1@12</code>.</figcaption>
</figure>
```

Vertical variant: replace `.flow` with a column (`style="display:flex;flex-direction:column;align-items:flex-start;gap:.3rem"`) and use `.arrow.down`.

## Diagram Family: Before / After

Two columns, shared toy data, only the difference highlighted. Reuse the data-flow or state boxes inside each column.

A counterfactual column, meaning something the code does not do, says so in its heading: `If replay drew a new batch id (hypothetical)`, never `(not used)`. Its caption says what the code does instead and where the alternative comes from in the code (e.g. "`system.batches` stores the id; `BatchlogManager` reads it back on every replay").

```html
<figure class="diagram">
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:1rem;min-width:520px">
    <div style="background:var(--before);padding:.75rem;border-radius:6px">
      <strong>Before</strong>
      <div class="flow" style="margin-top:.5rem">
        <div class="box">write(k1=v2)</div><div class="arrow"></div>
        <div class="box bad">index.add(k1)</div>
      </div>
      <p class="caption">Crash between the two leaves <code>k1</code> in the store but not in the index.</p>
    </div>
    <div style="background:var(--after);padding:.75rem;border-radius:6px">
      <strong>After</strong>
      <div class="flow" style="margin-top:.5rem">
        <div class="box good">index.add(k1)</div><div class="arrow"></div>
        <div class="box">write(k1=v2)</div>
      </div>
      <p class="caption">Crash between the two leaves a dangling index entry, which the read path already tolerates.</p>
    </div>
  </div>
</figure>
```

On narrow screens the grid may switch to one column: add `@media (max-width:600px){ .ba-grid{grid-template-columns:1fr} }` and use the class instead of inline style.

## Diagram Family: Sequence

CSS grid: one column per participant, one row per message. Messages are drawn as a cell spanning from sender to receiver with a border-top and an arrowhead character at the receiving end. Number the rows and reuse those numbers in the prose.

```html
<style>
.seq { display: grid; grid-template-columns: 2rem repeat(3, 1fr); gap: 0; font-family: var(--mono); font-size: .78rem; min-width: 480px; }
.seq .hdr { text-align: center; font-weight: 700; padding: .3rem; border-bottom: 2px solid var(--fg); font-family: var(--serif); }
.seq .n { color: var(--muted); padding: .35rem 0; text-align: right; padding-right: .5rem; }
.seq .msg { position: relative; padding: .35rem .5rem 0; border-top: 1.5px solid var(--fg); margin-top: .9rem; text-align: center; }
.seq .msg.r::after { content: "▶"; position: absolute; right: -.35rem; top: -.65rem; }
.seq .msg.l::before { content: "◀"; position: absolute; left: -.35rem; top: -.65rem; }
.seq .msg.lost { border-top-style: dashed; color: #cf222e; }
.seq .self { padding: .35rem .5rem 0; text-align: center; color: var(--muted); font-style: italic; }
.seq .lane { border-left: 1px dashed var(--rule); }
</style>

<figure class="diagram">
  <div class="seq">
    <div></div><div class="hdr">Client</div><div class="hdr">Coordinator</div><div class="hdr">Replica A</div>

    <div class="n">1</div><div class="msg r" style="grid-column: 2 / 4">PUT k1=v2</div><div class="lane"></div>
    <div class="n">2</div><div class="lane"></div><div class="msg r" style="grid-column: 3 / 5">Write(k1,v2,ts=17)</div>
    <div class="n">3</div><div class="lane"></div><div class="lane"></div><div class="self">apply; k1=v2@17</div>
    <div class="n">4</div><div class="lane"></div><div class="msg l" style="grid-column: 3 / 5">Ack(ts=17)</div>
    <div class="n">5</div><div class="msg l" style="grid-column: 2 / 4">OK</div><div class="lane"></div>
  </div>
  <figcaption>Happy path. Step 3 is where the old code updated the index after the write.</figcaption>
</figure>
```

Rules: a message spanning columns `a..b` uses `grid-column: a / b+1` and class `r` if left-to-right, `l` if right-to-left. Cells not covered by the message get an empty `.lane` so the grid stays aligned. Use `.msg.lost` for dropped messages.

## Diagram Family: State Machine

Linear chains use `.flow` with `.arrow` labels. Branching machines use a small grid with explicit positions. Highlight the current/changed state.

```html
<figure class="diagram">
  <div class="flow">
    <div class="box">PreAccepted</div>
    <div class="arrow">quorum</div>
    <div class="box">Accepted</div>
    <div class="arrow">commit</div>
    <div class="box good">Committed</div>
    <div class="arrow">execute</div>
    <div class="box">Applied</div>
  </div>
  <div class="flow" style="margin-top:.75rem">
    <div class="box dim">Accepted</div>
    <div class="arrow">timeout</div>
    <div class="box bad">Invalidated</div>
  </div>
  <figcaption>The patch adds the <code>Invalidated</code> transition; previously a timed-out <code>Accepted</code> stayed put forever.</figcaption>
</figure>
```

For a transition table (often clearer than a drawing when >5 states):

```html
<table>
  <thead><tr><th>From</th><th>Event</th><th>To</th><th>Guard</th></tr></thead>
  <tbody>
    <tr><td class="mono">Accepted</td><td class="mono">timeout</td><td class="mono">Invalidated</td><td>no Commit seen within 2×RTT</td></tr>
  </tbody>
</table>
```

## Diagram Family: Concurrency Timeline

Grid with one column per thread/node, one row per step. Shared state as a final column showing its value after each row. Mark the problematic step.

```html
<style>
.tl { display: grid; grid-template-columns: 2rem repeat(2, 1fr) 8rem; font-family: var(--mono); font-size: .78rem; min-width: 480px; }
.tl .hdr { font-weight: 700; padding: .3rem .5rem; border-bottom: 2px solid var(--fg); font-family: var(--serif); }
.tl > div { padding: .3rem .5rem; border-bottom: 1px solid var(--rule); }
.tl .n { color: var(--muted); text-align: right; }
.tl .state { background: var(--code-bg); }
.tl .bad { background: var(--removed); }
</style>

<figure class="diagram">
  <div class="tl">
    <div class="hdr"></div><div class="hdr">Thread A</div><div class="hdr">Thread B</div><div class="hdr">counter</div>
    <div class="n">1</div><div>read → 10</div><div></div><div class="state">10</div>
    <div class="n">2</div><div></div><div>read → 10</div><div class="state">10</div>
    <div class="n">3</div><div>write 11</div><div></div><div class="state">11</div>
    <div class="n">4</div><div></div><div class="bad">write 11</div><div class="state bad">11 (expected 12)</div>
  </div>
  <figcaption>Lost update: B's read at step 2 does not observe A's write at step 3.</figcaption>
</figure>
```

## Diagram Family: Components / Layers

Stacked or nested boxes. Keep to one level of nesting per figure.

```html
<figure class="diagram">
  <div style="display:flex;flex-direction:column;gap:.4rem;align-items:stretch">
    <div class="box" style="display:block"><span class="name">Coordinator</span>assigns ts, tracks quorum</div>
    <div class="arrow down" style="align-self:center">Write / Ack</div>
    <div class="box" style="display:block;padding:.6rem">
      <span class="name">Replica</span>
      <div class="flow">
        <div class="box">CommandStore<br>k1=v1@12</div>
        <div class="box good">Index<br>{k1,k2}</div>
        <div class="box dim">Listeners</div>
      </div>
    </div>
  </div>
  <figcaption>The change is confined to the boxed <code>Index</code>.</figcaption>
</figure>
```

## Diagram Family: Simplified UI

For user-visible changes only. A bordered box with a few `<div>`s imitating the screen; label the element that changed.

```html
<figure class="diagram">
  <div style="border:2px solid var(--fg);border-radius:8px;max-width:320px;padding:.6rem;font-family:system-ui;font-size:.85rem">
    <div style="font-weight:700;border-bottom:1px solid var(--rule);padding-bottom:.3rem">Orders</div>
    <div style="padding:.3rem 0">#1042 · shipped</div>
    <div style="padding:.3rem 0;background:var(--added)">#1043 · <strong>pending — retry in 3s</strong></div>
  </div>
  <figcaption>Row two now shows the retry countdown introduced by the patch.</figcaption>
</figure>
```

## Quiz

Markup per question; the template script wires all of them. Store the correct index and feedback in `data-` attributes so each question is self-describing.

```html
<div class="quiz-q" data-answer="2">
  <div class="stem">1. If the index update were moved back after the write, which invariant could be violated on crash?</div>
  <button data-fb="Not quite — the store itself is unaffected by ordering; see Intuition.">Store durability</button>
  <button data-fb="Timestamps are assigned by the coordinator before either step; see Background.">Timestamp monotonicity</button>
  <button data-fb="Correct. A crash after the write but before the index update leaves a key that reads cannot find — the exact bug this patch fixes.">Every stored key is reachable via the index</button>
  <button data-fb="Quorum tracking lives in the coordinator and is untouched here.">Quorum completeness</button>
  <div class="feedback"></div>
</div>
```

The quiz script is already in the template.

## Choosing Diagram Families

| Explaining | Use |
|---|---|
| Where data goes and what it looks like at each hop | Data flow |
| What the patch changed in behaviour | Before/After (wrapping data flow or state boxes) |
| Who talks to whom, in what order | Sequence |
| Lifecycle / status fields / protocol phases | State machine (chain or table) |
| Interleavings, races, lock hand-offs | Concurrency timeline |
| Where the change sits in the system | Components |
| User-visible change | Simplified UI |

Pick one primary family for the whole page and at most two supporting ones. Introduce the toy data in the first diagram; every later diagram reuses it.

## Pre-save Scan

Before writing the file, run `python3 -I scripts/check_page.py <page> references/template.html`. It covers tag balance, unique ids, four options per quiz question, `data-rev` on every block, leftover `{{`/`<!--`, `<br>` in `<pre>`, template chrome and em dashes. Then grep the generated source for:

- `{{` — no unreplaced template placeholders; no leftover template comments.
- `<pre` — confirm the shared `pre { white-space: pre }` rule is present in `<style>`.
- `pre .add|.del|.ctx|.hl` rules use `display: inline-block`, not `block`; no `<br>` inside `<pre>`.
- Any `class="code"` or similar custom container — must have `pre-wrap`.
- `<section id=` — every section has a unique id; every `href="#` has a matching `id=`.
- `id="pe-panel"`, `id="pe-bar"`, `id="pe-pop"` and the annotation `<script>` are present and unmodified.
- `sidenote`/`marginnote` — each has a unique `for`/`id` pair and sits inside a `<p>`.
- `.quiz-q` count equals 5 and each has `data-answer` and four `button[data-fb]`.
- Extra diagram `<style>` blocks (sequence, timeline) are merged into the one `<style>` in `<head>`.
