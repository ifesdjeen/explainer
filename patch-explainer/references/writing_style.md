# Writing Style: Kleppmann / Petrov

The target register is the one shared by *Designing Data-Intensive Applications* and *Database Internals*: technical prose written in classic style — the author knows the subject, presents it to an equal, and the prose is a clear window onto the mechanism rather than a performance about it.

## Stance

- **Reader as peer.** Explain thoroughly, never condescend. Depth is delivered by building from fundamentals, not by simplifying the conclusion.
- **Impersonal voice.** No first-person singular. "The coordinator retries" rather than "I think the coordinator retries". Second person is fine sparingly ("consider what happens if…").
- **Truth-stating.** Sentences assert what the code does and why. Hedging only where genuine uncertainty exists, and then the uncertainty is named precisely ("whether this holds under partition depends on…").
- **No hype, no filler.** Nothing is "powerful", "elegant", "robust", or "simply". No "let's dive in", no "in this section we will". Start with the substance.

## Structure of an Explanation (Kleppmann)

1. **Open with the problem, not the solution.** Why would anyone need this? What goes wrong without it? Kleppmann introduces replication by describing what breaks when a single node fails, before naming any algorithm.
2. **Concrete before abstract.** Introduce a small example — a few named rows, two nodes, one request — and walk it through. Only then generalise. The toy data is chosen so the interesting case and the boundary case are both visible.
3. **One idea per paragraph, one mechanism per section.** A paragraph that introduces two new terms is two paragraphs.
4. **Name the trade-off.** Every design choice cost something. State what was given up and why the trade was reasonable in this context.
5. **Smooth handoffs.** The last sentence of a section raises the question the next section answers. "This works as long as replicas apply writes in the same order — which raises the question of how that order is established."
6. **Recap sparingly.** A one-sentence restatement at the end of a long section is acceptable; a bullet-list "summary" after every section is not.

## Precision of Mechanism (Petrov)

1. **Define on first use.** Every term with a codebase-specific or field-specific meaning gets a definition callout the first time it appears. Later uses assume it.
2. **Layers, bottom-up.** Data layout → operations on it → the protocol that coordinates the operations → the guarantee that results. A reader should never need a concept that has not yet been introduced.
3. **Numbered steps for algorithms.** When describing a path through the code, number the steps and keep the numbers stable across prose and diagram so that "step 3" means the same thing everywhere.
4. **State the invariant explicitly.** "At all times, `committed ≤ applied ≤ written`" — then show which step could violate it and why it does not.
5. **Values, not variables, in examples.** "Key `k1` maps to `v2` at timestamp 17" rather than "the key maps to the value at the timestamp". Toy identifiers are short: `N1` for a node, `K1` for a key, not `5b1e0c2a-9d47-…`. Say once, where the toy data is introduced, what real identifiers look like ("real ids are UUIDs; this page writes them as N1 and K1"). Long ids make diagrams and prose hard to read.
6. **Distinguish what the code does from what the code intends.** When a comment or PR description claims a property, verify it against the code and report any gap in Failure Modes.

## Worked Example

[example_explainer.md](example_explainer.md) is a trimmed excerpt from *Database Internals* on LSM deletes and merge-iteration. What to notice:

- Opens with what breaks (deleting from the memtable resurrects `v1`), then names the fix (tombstone).
- Toy data is two tables and two keys; the "after" diagram reuses the "before" layout so only the change is visible.
- The walk-through shows values at every step, then recaps as three numbered steps, then gives the complexity.
- The invariant ("the queue still holds the smallest elements from all iterators") is stated and then used to justify a claim.
- Definition callouts on first use of *priority queue* and *upsert*; a Warning callout for table starvation.

[example_bootstrap.md](example_bootstrap.md) is the bootstrap and decommission section of Cassandra's CEP-21. What to notice:

- Four numbered steps stated up front; every later paragraph and diagram refers to them by number.
- One diagram shape (read and write placements side by side) repeated after each step, so the reader only looks for what changed.
- Toy ring: three nodes, three tokens, RF=2. The new node X lands between two existing tokens so a split is visible.
- The counterintuitive step (keep writing to A after reads stop) gets an Insight callout that explains the why, not the what.
- Names the known gap (C keeps unowned data on disk) and the failure case (interruption mid-sequence) before closing.
- Decommission reuses the bootstrap example's end state as its start state.

## Sentence-Level

- Prefer the active voice with a concrete subject: "The scheduler drops the message" not "the message is dropped".
- Prefer the present tense for describing code behaviour.
- Short sentences for facts, longer sentences for reasoning. Vary the rhythm.
- Avoid nominalisations: "retries" not "performs a retry operation".
- Use "because", "so that", "which means" to make causal chains visible.
- Parenthetical asides only for genuinely optional detail; otherwise promote to a sentence or a callout.

## Stand-alone Passages

Each paragraph must make sense without the paragraphs before it, because readers quote, highlight and ask about single passages.

- Name things instead of writing "it", "this" or "the second channel".
- Spell out acronyms on first use in each section, and in any passage likely to be quoted.
- Scope claims to a system, path or version: "in the v2 write path…", not "here…".
- Avoid connectors that only work in sequence, such as "therefore" or "as noted".

## Callouts

Use four kinds, consistently styled. Text mode: a bold label on its own line followed by the statement. HTML mode: see `../tufte/references/html_patterns.md`.

| Kind | Use for |
|---|---|
| **Definition** | A term on first use; an invariant stated formally |
| **Insight** | The non-obvious idea the reader should carry away from a section |
| **Edge case** | A boundary condition or unusual input the reader might not think of |
| **Warning** | A residual risk, an unverified assumption, or a place the change could bite |

One or two callouts per section. If everything is called out, nothing is. A callout holds at most about three sentences; move the rest into prose. Definition callouts that state several related terms are the one exception.

## Diagrams in Prose

- Introduce every diagram with a sentence saying what to look at. Follow it with a sentence saying what it shows. The diagram is evidence for a claim made in prose, not a replacement for the claim.
- Reuse the same diagram family and the same toy data throughout. When the "after" diagram appears, the reader should already know the layout from the "before" diagram and need only look at what moved.
- Label edges with the actual message or value carried, not with the type.
- A counterfactual, meaning something the code does not do, says so in its heading: "If replay drew a new batch id (hypothetical)", never "(not used)", which reads like a real or old code path. The same diagram says what the code does instead and where the alternative comes from in the code (e.g. "`system.batches` stores the id; `BatchlogManager` reads it back on every replay").

## Quiz Questions (HTML mode only)

- Test understanding of *mechanism* and *consequence*: "If step 4 were skipped, which invariant would be violated?" — not "what is the name of the new method?"
- Wrong options should be plausible misreadings, not obviously absurd.
- Feedback for a wrong answer names the misconception and points to the section that corrects it.
- Feedback for a right answer adds one detail that deepens the point.

## Anti-patterns

- Paraphrasing the diff line by line.
- Diagrams that show types and arrows but no data.
- "Background" that summarises the README instead of the invariants the change depends on.
- Failure Modes that list generic categories ("network failure", "null pointer") without tying each to a specific step in this change.
- Quiz questions answerable by scanning identifiers in the Code section.
