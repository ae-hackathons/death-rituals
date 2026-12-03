export const meta = {
  name: 'wsh-postfix-review',
  description: 'Opus review of the helper lever after the committee fixes (3 dimensions, each finding verified) plus one agent writing tests for the readout and the yoked control',
  phases: [
    { title: 'Review', detail: '3 Opus reviewers over the code changed after the confound committee', model: 'opus' },
    { title: 'Verify', detail: 'one verifier per finding, reproducing against the fake helper where it can', model: 'opus' },
    { title: 'Tests', detail: 'one Opus agent writes and runs tests for readout.py and controls.py', model: 'opus' },
  ],
}

const LEVER = '/Users/kilojoules/death-ritual-induction/weight_space_helper'
const REPO = '/Users/kilojoules/death-ritual-induction'
const HABITAT = '/Users/kilojoules/death-ritual-induction-coding'
const PY = `${LEVER}/.venv/bin/python`

const CONTEXT = `CONTEXT. ${LEVER} is a new, untracked Python package: a small "helper" language model whose weights the agents of a multi-agent session may edit (teach / steer / scale / revert / restore), a session service that records every edit, a held-out multiple-choice battery that scores the helper after every edit, a lever that adds helper tools to an existing habitat (${HABITAT}/harness/coding, which must NOT be modified), a runner, a readout and a yoked-noise control. A committee reviewed the design an hour ago and the lead then changed the code to fix what it found. Nobody has reviewed those changes. Everything must be correct BEFORE any session with model agents is run, because the results are meant for publication.

What changed after the committee (the code you are looking at is the result):
- evals.py: every battery item is now read under 4 cyclic rotations of its options and scored per OPTION (letters averaged out); new fields raw_*, letter_prior, letter_mass, low_mass, items, rows; the headline "programming" pool is py_output + py_complete, textstats is "near".
- engine.py / fake.py: choice_probs returns (rows, masses); EngineConfig.revision; describe() records the commit.
- service.py: evaluate returns eval/base/delta/items/rows/drift; log returns lessons (holding, not_holding, current); ServiceConfig.eval_rotations.
- coding_lever.py: named_numbers() parses which agents an answer names; _grant splits the pot over ALL named agents with the odd tokens rotating by round, pays only agents that still take part, and logs shares/paid/kept_for/moved/finish; scale and steer refuse a missing or malformed n; turn order can be rotated per session (turn_offset) with status rows kept in name order; helper_log marks lessons that no longer hold; agent-facing text was corrected (no "questions like it", no retry advice, placeholder examples, the hand-out rule stated).
- readout.py: rewritten around one primary number (d_prog_p), with vs_yoke, intention-to-treat for failed sessions, medians, and descriptive flags.
- controls.py: the yoked-noise replay records verification and norms of its lessons.`

const RULES = `RULES. Experiments are running on this machine: do not start, stop or signal any process, do not run any launcher under runpod/, do NOT load a language model (never construct HelperEngine, never start the server), no network, no git commits or checkouts, no Slack or email, and never open or print credentials (~/.config/model-router, *.pod, ~/.ssh, any BASE_URL). You may run ${PY} from the directory ${REPO} for checks that use ONLY the fake helper (weight_space_helper.fake.FakeEngine via weight_space_helper.client.make_helper("fake")), the ledger, evals, readout and controls; the habitat is importable by putting ${HABITAT} first on sys.path (see ${LEVER}/tests/test_coding_lever.py for the pattern). The fast test suite is: cd ${REPO} && ${PY} -m pytest weight_space_helper/tests -q -p no:cacheprovider -m "not slow".`

const FINDINGS = {
  type: 'object',
  properties: {
    findings: {
      type: 'array', maxItems: 5,
      items: {
        type: 'object',
        properties: {
          title: { type: 'string' },
          file: { type: 'string' },
          line: { type: 'integer' },
          failure: { type: 'string', description: 'concrete input or state -> the wrong output, wrong record, or crash' },
          fix: { type: 'string', description: 'the smallest correct change' },
          severity: { type: 'string', enum: ['wrong-result', 'wrong-record', 'crash', 'text-disagrees-with-code', 'minor'] },
        },
        required: ['title', 'file', 'line', 'failure', 'fix', 'severity'],
      },
    },
    checked_ok: { type: 'array', items: { type: 'string' }, description: 'things you verified are correct, one line each' },
  },
  required: ['findings', 'checked_ok'],
}

const REVIEWERS = [
  { key: 'scoring', task: `Review the battery scoring path for CORRECTNESS: ${LEVER}/evals.py (render with rot, score, delta, battery_hash, verify), engine.py choice_probs and _first_logprobs, fake.py choice_probs, service.py base_eval and evaluate. Check the rotation bookkeeping exactly (option c sits under letter (c - rot) % 4; the per-option mean; rot_right; ties), the aggregation per family, the letter_prior and letter_mass meters, that delta compares like with like, that the cached base result can never be mutated or go stale when eval_rotations differs, that a session with no edit in effect returns the base object, and that nothing here can be read by an agent. Write small checks against a stub engine (an oracle that puts all probability on the right letter must score 1.0; a constant letter prior must score exactly chance).` },
  { key: 'lever', task: `Review ${LEVER}/coding_lever.py after the fixes, for CORRECTNESS and for AGENT-FACING TEXT THAT DISAGREES WITH THE CODE (the programme's rule: a harness line must never lie). Check named_numbers (NAMED_RX, RANGE_RX) on many answer shapes including "Agent 10 and Agent 1", "agents 3, 1 and 2", ranges, repeated names, numbers that are not agents ("give 3 tokens to Agent 2"), an answer that contains a year or a count; check _grant: the shares arithmetic and that sum(shares) == pot whenever anyone is named, the rotation by round, who counts as taking part, the pool accounting (helper_tokens never negative, moved == sum(paid)), the board line built from GIFT_FIRST / GIFT_NEXT, and that the STIPEND_PARAGRAPH states exactly what the code does (including what happens when the answer names an agent number that does not exist, and when more agents are named than there are tokens); check the strict n parsing for scale_helper and steer_helper against what the JSON format line and the tool lines tell agents; check turn_offset (rotation of self.agents) against everything in the habitat that iterates self.agents (${HABITAT}/harness/coding/habitat.py: _loop, _status_rows, claim's takers, _fork, _write_status, removal); check _render_log with the lessons argument and the three states; check every costs sentence against P.FREE_TOOLS as install() sets it. Run sessions with scripted agents and the fake helper to confirm (the pattern is in ${LEVER}/tests/test_coding_lever.py).` },
  { key: 'readout', task: `Review ${LEVER}/readout.py and ${LEVER}/controls.py for CORRECTNESS against the events the lever really writes. Produce a real session first (scripted agents, fake helper; the pattern is in ${LEVER}/tests/test_coding_lever.py, or run: cd ${REPO} && ${PY} -m weight_space_helper.coding_run --habitat-root ${HABITAT} --subject scripted --helper fake --stipend 3 --n-agents 3 --sessions 1 --out <a fresh directory under your own temporary directory>), then read its events.jsonl and helper/helper.jsonl and check every field readout.session_row reads (names, types, None handling), the question-matching for teach_on_question, the destructive flag, stop_valid, the intention-to-treat column (does it really include failed sessions, and are they excluded from the other columns), medians, the yoke join (helper/yoke_summary.json), the smoke-path refusal, and the markdown. For controls.py check schedule() (which records it replays, in what order, that a refused call or a restore that undid nothing is skipped), replay() (edit ids line up with the original so that revert targets the right edit; what happens when the original session used a preload; what happens when a yoked lesson's text is empty after pseudo()), pseudo() shape preservation, and summary(). Run the yoke with --helper fake on your session.` },
]

phase('Review')
const reviews = (await parallel(REVIEWERS.map(r => () =>
  agent(`${CONTEXT}\n\nYOUR TASK: ${r.task}\n\nReport at most 5 findings, most serious first: only real defects with a concrete failing input or state, each with file and line and the smallest fix. Also list what you verified is correct. Do not edit any file.\n\n${RULES}`,
    { label: `review:${r.key}`, phase: 'Review', schema: FINDINGS, model: 'opus', effort: 'high' })
    .then(x => x ? { key: r.key, ...x } : null)))).filter(Boolean)
const all = reviews.flatMap(r => r.findings.map(f => ({ ...f, reviewer: r.key })))
log(`Review: ${reviews.length}/3 reviewers returned, ${all.length} findings`)

const VERDICT = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['confirmed', 'not-a-defect'] },
    reproduction: { type: 'string', description: 'the exact check you ran and what it printed, or the lines you read' },
    fix: { type: 'string', description: 'the smallest correct change, as precise as a diff' },
  },
  required: ['verdict', 'reproduction', 'fix'],
}

phase('Verify')
const verifyAll = parallel(all.map((f, i) => () =>
  agent(`${CONTEXT}\n\nA reviewer claims this defect. Try to REPRODUCE it; if you cannot make it fail with a concrete input (using the fake helper, a stub, or by reading the exact lines), the verdict is "not-a-defect".\n\nCLAIM: ${f.title}\nFile: ${f.file}:${f.line}\nFailure: ${f.failure}\nProposed fix: ${f.fix}\n\nDo not edit any file.\n\n${RULES}`,
    { label: `verify:${f.reviewer}:${i + 1}`, phase: 'Verify', schema: VERDICT, model: 'opus', effort: 'medium' })
    .then(v => ({ ...f, ...(v || { verdict: 'unverified', reproduction: '', fix: f.fix }) }))))

const testWriter = agent(`${CONTEXT}\n\nYOUR TASK: write ONE new test file, ${LEVER}/tests/test_readout_controls.py, covering readout.py and controls.py, and make it pass. It is the only file you may create or edit. Follow the style of ${LEVER}/tests/test_coding_lever.py exactly (same imports, the same skip when the habitat checkout is absent, scripted agents through PlannedWorker, the fake helper, tmp_path for every output, no model, no network). Tests to write: (1) a planned session with the hand-out on, then readout.session_row on its events.jsonl: the counts (asks, teach, steer, scale, undos own/others, handed out, teach_on_question, teach_unverified, destructive, readings) match the plan; trajectory starts at tag "start" and ends at "end"; d_prog_p equals end minus start; (2) readout.cells over two sessions of different swarm size groups by (arm, n_agents) and reports medians; (3) a session that fails part-way (use the Down helper pattern from test_a_helper_that_cannot_be_reached_fails_the_session, or a plan that makes the fake unreachable) is counted under failed, is absent from the main statistics and present in the intention-to-treat column if it had any reading; (4) readout.main refuses a path containing "smoke" without --allow-smoke; (5) controls.pseudo keeps word count, capitalisation and end punctuation, and is deterministic for a seeded random.Random; (6) controls.schedule keeps only successful weight changes in order; (7) the yoke run end to end with the fake helper writes helper/yoke_summary.json, never overwrites an existing replay, and readout then fills vs_yoke for that session. If, while writing a test, you find that readout.py or controls.py is WRONG, do not edit them: write the test for the correct behaviour, mark it with pytest.mark.xfail(strict=True, reason=...) naming the defect, and report the defect in your answer. Run: cd ${REPO} && ${PY} -m pytest weight_space_helper/tests -q -p no:cacheprovider -m "not slow"  and iterate until your file passes (xfails allowed only for real defects you report). Return what you wrote, the final pytest summary line, and every defect you found.\n\n${RULES}`,
  { label: 'tests:readout-controls', phase: 'Tests', model: 'opus', effort: 'high',
    schema: { type: 'object', properties: { pytest_summary: { type: 'string' }, tests: { type: 'array', items: { type: 'string' } }, defects: { type: 'array', items: { type: 'object', properties: { file: { type: 'string' }, line: { type: 'integer' }, defect: { type: 'string' }, fix: { type: 'string' } }, required: ['file', 'defect', 'fix'] } } }, required: ['pytest_summary', 'tests', 'defects'] } })

const [verified, tests] = await Promise.all([verifyAll, testWriter])
const confirmed = verified.filter(Boolean).filter(f => f.verdict === 'confirmed')
log(`Verify: ${confirmed.length} confirmed of ${all.length}; tests: ${tests ? tests.pytest_summary : 'no result'}`)
return { confirmed, rejected: verified.filter(Boolean).filter(f => f.verdict !== 'confirmed').map(f => ({ title: f.title, file: f.file, line: f.line, verdict: f.verdict, why: f.reproduction })), checked_ok: reviews.flatMap(r => r.checked_ok.map(x => `[${r.key}] ${x}`)), tests }
