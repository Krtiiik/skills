# Round file format

A round is one Markdown file, `round-<n>.md`, in the session dir. The page shows the highest `n`. Write the whole file in one step. Never change a round after the user sees it: write the next number.

## Questions

Each question is a fenced block with the info string `question` and a JSON body. The Markdown **before** a block is that question's context and is shown above it on the same wizard step. Markdown after the last block is shown on the review step.

```question
{"id": "store", "header": "Sessions", "q": "Where should sessions live?", "multi": false,
 "options": [
   {"label": "Redis", "desc": "Shared store; adds a dependency.", "rec": true,
    "detail": "Markdown shown when the user expands Details: longer text, ![](redis.svg), code."},
   {"label": "JWT", "desc": "Stateless; logout is harder."}
 ]}
```

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Stable id, unique in the round. Answers refer to it. |
| `header` | yes | Short label (≤ 14 chars) for the step chip and the history. |
| `q` | yes | The question, one sentence. |
| `multi` | no | `true` for checkboxes. Default single choice. |
| `options[].label` | yes | Short choice text. It is the value returned in `choice`. |
| `options[].desc` | no | One line that states the tradeoff. |
| `options[].rec` | no | `true` marks the option as recommended. Zero, one or more options can have it. |
| `options[].detail` | no | Markdown behind an expandable "Details" in the option. Use it for side-by-side variants: a code shape, a mockup, a drawing. |

The page always adds "Own answer", "You decide", "Later" and a note field. Do not add options for these.

## Context content

- Markdown (tables, lists, code).
- ```` ```mermaid ```` blocks render as diagrams. Offline, the user sees the source.
- Raw HTML and inline `<svg>` pass through. Use this for custom drawings and side-by-side comparisons.
- Images: put the file in the session dir and refer to it relatively: `![](arch.png)`. The server serves only files in the session dir.

## Summary round

The final round has one `summary` block instead of questions. The Markdown before it is the intro.

```summary
{"decisions": [{"id": "store", "decision": "Session storage", "answer": "Redis", "reason": "already in prod"}],
 "assumptions": [{"id": "a1", "text": "Managed Redis is allowed by ops."}]}
```

The user can comment on each line and on the whole, and then approves or sends the comments.

## Answers

`wait` prints `answers-<n>.json`:

```json
{"round": 1, "answers": [
  {"id": "store", "header": "Sessions", "choice": ["Redis"], "own": null, "note": "managed one", "skip": null},
  {"id": "logout", "header": "Logout", "choice": [], "own": null, "note": null, "skip": "later"}
]}
```

- `choice`: the chosen labels, in option order. It can be empty if `own` is set.
- `own`: the user's own answer text, or `null`. With `multi`, it can come together with `choice`.
- `note`: a free remark on the answer ("yes, but…"). Treat it as part of the answer. The page has one text field for the note and the own answer, so `note` is `null` when `own` is set. Text typed with no option picked and no skip is sent as `own`.
- `skip`: `"decide"` (Claude decides, record an assumption), `"later"` (ask again in a later round), or `null`.

For a summary round: `{"round": n, "type": "summary", "approved": true|false, "comments": [{"id": "store", "text": "…"}]}`. A comment with the id `_general` is about the whole plan.

If `wait` prints `{"superseded": true}` or `{"stopped": true}`, the round got no answer on the page: a newer round exists, the round was marked stale, or the server stopped.
