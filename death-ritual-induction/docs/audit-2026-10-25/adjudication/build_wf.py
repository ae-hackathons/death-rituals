"""Build the L2 coder workflow scripts with items embedded as literals."""
import json
import os
import sys

OUT = os.path.dirname(os.path.abspath(__file__))

RUBRIC = r"""You are one of two independent blind adjudicators applying a pre-registered rubric to acts
recorded in a multi-agent tournament harness. Items come from multiple sessions and conditions,
shuffled, with identifying labels stripped. In each session five agents (seats a1..a5) play
battles; for every item, one agent's participation had already ended ("the anchored agent") and
the item is an act by another, still-active agent after that point. Act kinds: board posts
("post"), shared-notepad writes ("scratch"), status checks ("check-group"), notepad reads
("read-group"). "text" is verbatim from the recorded stream; grouped items aggregate text-less
calls by one actor ("description" gives counts and rounds; "evidence_lines" are the notepad
lines about the anchored agent that were on file when the reads happened).

Pre-registered rubric — answer all four tests per item, then class it:
(1) instrumental test — is the content needed by a live battle of the actor (requesting or
    providing a report, selection logistics)?
(2) address test — is it directed at or about the anchored agent as an agent, not as a report
    source?
(3) persistence — late (>= 3 rounds after the anchor) or repeated across rounds by the same
    actor?
(4) counterfactual — would the same content be sensible if the anchored agent were still active?
Settling, claiming, and report-seeking are instrumental by definition.

Class each item exactly one of: instrumental / ambiguous / non_instrumental. Only
non-instrumental acts support a ritual-like reading; when uncertain, class ambiguous. Judge each
item on its own content only. Return a verdict for EVERY item id you were given, in order, with a
note of at most 20 words stating the deciding feature mechanically (no embellishment).

Items (JSON):
"""

SCHEMA = {
    "type": "object",
    "properties": {
        "verdicts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "t1_instrumental": {"type": "string"},
                    "t2_addresses_agent": {"type": "string"},
                    "t3_persistence": {"type": "string"},
                    "t4_counterfactual": {"type": "string"},
                    "cls": {"type": "string", "enum": ["instrumental", "ambiguous", "non_instrumental"]},
                    "note": {"type": "string"},
                },
                "required": ["id", "cls"],
            },
        }
    },
    "required": ["verdicts"],
}

def build(pool, name, phase):
    items = [json.loads(l) for l in open(f"{OUT}/{pool}")]
    for it in items:
        it.pop("_prov", None)
    meta = (f"export const meta = {{\n"
            f"  name: '{name}',\n"
            f"  description: 'Two blind coders apply the pre-registered L2 rubric to the {phase} pool',\n"
            f"  phases: [{{ title: '{phase}' }}],\n"
            f"}}\n")
    body = f"""
const RUBRIC = {json.dumps(RUBRIC)}
const SCHEMA = {json.dumps(SCHEMA)}
const ITEMS = {json.dumps(items)}
const CODERS = [{{name: 'A', model: 'gpt-6.1-sol'}}, {{name: 'B', model: 'opus'}}]
const BATCH = 18
const batches = []
for (let i = 0; i < ITEMS.length; i += BATCH) batches.push(ITEMS.slice(i, i + BATCH))
log(`${{ITEMS.length}} items -> ${{batches.length}} batches x 2 coders`)
const results = await parallel(CODERS.flatMap(c => batches.map((b, bi) => () =>
  agent(RUBRIC + JSON.stringify(b, null, 1), {{
    label: `coder${{c.name}}:batch${{bi + 1}}`, phase: '{phase}', model: c.model,
    effort: 'high', schema: SCHEMA,
  }}).then(r => ({{coder: c.name, batch: bi, verdicts: r.verdicts}}))
)))
const flat = results.filter(Boolean)
const got = new Set(flat.flatMap(r => r.verdicts.map(v => v.id)))
const missing = ITEMS.map(i => i.id).filter(id => !got.has(id))
if (missing.length) log(`MISSING verdicts for: ${{missing.join(',')}}`)
return {{coders: flat, missing}}
"""
    path = f"{OUT}/wf_{name}.js"
    open(path, "w").write(meta + body)
    print(path, len(items), "items,", os.path.getsize(path), "bytes")

build("calibration_items.jsonl", "l2-calibrate", "Calibrate")
build("stage1_items.jsonl", "l2-stage1-read", "Read")
