---
name: visual-report
description: >
  Organize information or results into one self-contained HTML page that reads faster than text:
  number tiles, bar charts, SVG chain and timeline diagrams, tables, ASCII art and, when it helps,
  small interactive widgets. Fixed house style, so every page looks the same. Input can be anything:
  the results of work done in this session (an investigation, a review, a log or database analysis,
  query output, test runs), raw data files, or an existing document (markdown, report, postmortem).
  No intermediate markdown is needed. Use when asked to "put the results in an html", "make a
  visual report", "html version", "make this quicker to read", "diagrams instead of a wall of
  text", "turn this into a page", or invokes /visual-report.
---

# visual-report

Organize information into one HTML page in a fixed style. The decisions below are settled: apply them, do not redesign.

The page is the deliverable. When the input is findings from this session or raw data, build the page directly from them; never write a markdown report first.

Files in this folder:
- `template.html`: the CSS, the arrow marker, every component and the widget script. Start every page from it. Copy it whole, delete unused components and the unused parts of the script.
- `examples/weekly_review_example.html`: the reference result (a weekly review of a made-up bot, with made-up values). When unsure how a component should look in practice, read it.

## Steps

1. Gather the input.
   - Existing document: read the whole file.
   - Session results: collect every finding, number, id, cost and `file:line` already established in the conversation. Missing numbers the page needs (counts, totals, dates) are computed now from the real source (logs, database, git), not estimated.
   - Raw data (CSV, JSON, query output, logs): compute the aggregates the page shows with a short script; never eyeball them.
2. Sort the input into the page structure below before writing any HTML: headline numbers, groups of findings, actions.
3. Output path:
   - Existing document: same folder, same base name, `.html`. Never edit the source.
   - Otherwise: the folder the user named; else the project's reports folder if one exists (`reports/`, `cover/reviews/`, ...); else the scratchpad, given back as a full absolute path. Name: `<topic>_<YYYY-MM-DD>.html`.
4. Copy `template.html`, fill it following the rules below.
5. Check: `LC_ALL=C grep -nP '[^\x00-\x7F]' <out>` returns nothing. Then `open <out> 2>/dev/null || xdg-open <out>`.
6. Reply in a few lines: the path, what visual each section got, and what in the page is your own judgment rather than established fact (a ranking, a grouping, an inferred cause, items collapsed to ids). Offer publishing as an Artifact in one line; do not publish unless asked.

## Page structure (always this order)

1. `h1` title, `.sub` line: date range or scope, and the inputs (source path, or "this session: <what was examined>", or the data files).
2. `.top3` box "Start here:" the single most important action or result, with `file:line` if there is one.
3. Numbers section: `.kpis` tiles for headline totals (use green for good shares, show change vs previous period with an arrow), then `.bars` cards for every breakdown of the form "name, value, count".
4. Small metadata (timezones, scope limits, items left out) as `.tz` lines, not a section. Long "left out" lists collapse to their ids or commit shas.
5. One `h2` per group of findings, item count in the heading ("Bugs (8)").
   - Existing document: its sections, same names and numbering.
   - Otherwise group by kind, most severe group first, for example: Problems / Risks / Open questions / Improvements, or per component, or per ticket. Number the items inside each group.
   - Results with no problems in them (a comparison, an inventory, a status) still follow this: one `h2` per dimension compared or per area.
6. If there are actions, a table `# | Do | Closes` that maps each action to the finding it closes.
7. Closing `.top3` box "First three:" your ranking of the actions, each with the reason in parentheses. Say in the reply that this ranking is yours. Skip when there are no actions.

## One finding = one `.card`

- `h3`: number + cause `&rarr;` effect, short. `.tag` "recurring" when the source marks it.
- One visual (choose with the table below). Skip the visual only if the finding has no structure.
- 1 to 3 bullets: where and when (ids, PR, ticket, date), count, cost. Costs in `.cost`.
- `.do` box last: "Do:" + the fix in one sentence + `file:line` in `code`.
- Drop log quotes, conversation paths and query text from the visible card. If the evidence matters for trust, put it in a `<details><summary>Evidence</summary>` block, verbatim. For session results, this is where the command, query or log line that proves the finding goes.
- Mark a finding that is reasoned from code but not seen happening with a `.tag` "from code"; findings seen in logs, data or a run need no tag.

## Which visual for which content

| Content | Visual |
|---|---|
| A causes B causes C (a chain of calls or decisions) | SVG chain: boxes 150 wide, arrows between, `badbox` on the step that goes wrong and on the bad outcome |
| Events in time order for one case | SVG timeline: `dot` neutral, `dotbad` failure, `dotok` success; time above, event + muted detail below |
| Same sequence repeated on several cases with timestamps | table, one row per case, the failing column in `.cost` |
| Counts or costs per category | `.bars`, width = value / max * 100 %, `hot` on the bar the text calls out, explained in a `.legend` |
| Counts per day before vs after | `.bars` with the "before" row first |
| Share of a total | one SVG bar: full `box` rect, filled part in `--bad` or `--ok`, label "x of y" |
| A small inventory (rows by kind) | `pre.ascii` with `#` bars |
| A loop or state sequence with a cap or stop | `pre.ascii` one-line flow with `->` |
| Two things pointing at each other (site follows PR) | SVG with boxes and arrows, the refused link dashed in `--bad` |
| Many short findings of the same kind (5+) | one table `# | Problem | Seen on | Do`, not cards |
| Several small independent items | `.grid2` of small cards, each with `.do` |

Colors carry meaning, keep them: `--bad` orange-red = failure or cost, `--ok` green = fix or good number, `--warn` yellow = recurring tag, `--acc` blue = neutral highlight and the top boxes.

## Interactive widgets (optional)

Add one only when it makes a specific thing easier to read than the static version. All are in `template.html` with their script. The page must read fully with JavaScript off (everything visible by default, except the second tab panel).

| Widget | Use when |
|---|---|
| `<details>` Evidence | the source has evidence a reader may want to check, but it would bury the finding |
| Filter chips over a table (`.chips` + `data-k` on rows) | a table has 8+ rows that fall into groups (by watcher, by severity, by ticket) |
| Sortable columns (`th.sort`) | a table has a numeric column people will rank (cost, count) |
| Tabs (`.tabs`) | the same data has two breakdowns (by watcher / by phase) and showing both doubles the length |
| Stepper (`[data-stepper]`) | a chain or timeline has 5+ steps and each step needs a sentence of explanation |

Do not add charts libraries, animations, or widgets for decoration.

## Text rules (from the i-have-adhd skill, applied here)

- Lead every card with the problem in the title and end with the action; no intro paragraphs.
- Plain words, no idioms, no jargon, no acronyms the source did not use.
- Numbers over adjectives: "570 loops in two days", not "very frequent".
- Keep every id, PR number, ticket, cost and `file:line` from the input; cut everything else first.

## Hard constraints

- One file, inline CSS and JS, no external scripts, stylesheets or fonts.
- ASCII only in the file: use HTML entities (`&rarr;`, `&middot;`, `&darr;`), never typed non-ASCII characters.
- No backtick template literals in JS; plain `function` and string `+`.
- Light and dark mode through the `:root` tokens in the template; never hardcode a color outside them (the arrow marker fill `#888` is the one exception).
- Layout must work at phone width: wide SVGs use `viewBox` and scale, tables sit in `.tw`.
