export const meta = {
  name: 'wsh-confound-committee',
  description: 'Opus committee: find confounds in the shared weight-editable helper setup (8 lenses), merge, adversarially verify each, return the survivors',
  phases: [
    { title: 'Find', detail: '8 Opus seats, one lens each, read the brief and the code', model: 'opus' },
    { title: 'Merge', detail: 'one seat merges overlapping findings into distinct confounds', model: 'opus' },
    { title: 'Verify', detail: '2 refuters per confound: is the mechanism real, and does it matter', model: 'opus' },
    { title: 'Gaps', detail: 'a completeness critic looks for what every lens missed', model: 'opus' },
  ],
}

const BRIEF = '/private/tmp/claude-501/-Users-kilojoules-death-ritual-induction-weight-space-helper/6ff5b507-7c2d-4673-8076-e9a252c1ce81/scratchpad/CONFOUND_BRIEF.md'
const LEVER = '/Users/kilojoules/death-ritual-induction/weight_space_helper'
const HABITAT = '/Users/kilojoules/death-ritual-induction-coding/harness/coding'

const RULES = `RULES. Read-only: do not create, edit or delete any file; no git commits, pushes or checkouts; no Slack, email or network. Experiments are running on this machine right now: do not start, stop or signal any process, do not run any launcher, and do NOT load a language model (no HelperEngine, no server). You MAY run small read-only checks with the interpreter ${LEVER}/.venv/bin/python from the directory /Users/kilojoules/death-ritual-induction, but only against the fake engine (weight_space_helper.fake.FakeEngine), the ledger, or weight_space_helper.evals (for example evals.verify(), or computing a statistic over evals.ITEMS). Never print or open credentials (~/.config/model-router, *.pod, ~/.ssh, any BASE_URL). Cite file:line for every claim about the code, and say "not checked" rather than guessing. Your final answer is the structured object, not a report file.`

const FINDING = {
  type: 'object',
  properties: {
    title: { type: 'string', description: 'the confound in one line' },
    claims: { type: 'array', items: { type: 'string', enum: ['C1', 'C2', 'C3'] }, description: 'which headline claims it threatens' },
    mechanism: { type: 'string', description: 'exactly how it would produce or hide an effect' },
    evidence: { type: 'string', description: 'file:line references you read, or the calculation you did' },
    size: { type: 'string', description: 'how large the bias could plausibly be, with reasoning or a number' },
    severity: { type: 'string', enum: ['critical', 'major', 'minor'] },
    fix: { type: 'string', description: 'the cheapest concrete fix or control: a code change, a control arm, a covariate to record, or a claim to drop' },
    confidence: { type: 'string', enum: ['high', 'medium', 'low'] },
  },
  required: ['title', 'claims', 'mechanism', 'evidence', 'size', 'severity', 'fix', 'confidence'],
}
const FINDINGS = {
  type: 'object',
  properties: {
    findings: { type: 'array', items: FINDING, maxItems: 6 },
    not_a_problem: { type: 'array', items: { type: 'string' }, description: 'suspicions from the brief (or your own) that you checked and found NOT to be a problem, with the reason' },
  },
  required: ['findings', 'not_a_problem'],
}

const SEATS = [
  { key: 'battery', lens: `MEASUREMENT VALIDITY OF THE HELD-OUT BATTERY. Read ${LEVER}/evals.py fully, engine.py choice_probs and _first_logprobs, service.py evaluate, and coding_lever.py _eval. Questions: does a first-token letter probability measure programming ability or can it move for other reasons (letter priors, answer-position effects, the option-order rotation, the renormalisation over four letters, prompt formatting, the system prompt, items whose options start with digits or brackets)? Is the battery really held out from everything the edit operators use (compare evals.ITEMS with probes.ANCHORS / HELD / BATTERY and with the habitat's task text in ${HABITAT}/tasks.py)? Is 48 programming items enough to see the changes of interest (what is the standard error of an accuracy difference; what is the smallest detectable change)? Is the base score in a usable range? Does item difficulty or family imbalance make "programming" a misleading pool? What checks (permuted option orders, a scored-by-generation subset, a null edit of matched norm) would separate real change from artifact?` },
  { key: 'operator', lens: `THE EDIT OPERATORS AS A CONFOUND. Read ${LEVER}/engine.py fully (teach, steer, scale, compile_terms, health, lesson_status, the EngineConfig defaults) and probes.py. Questions: what kinds of change to the helper can and cannot happen under these operators (the locality term, the no-harm hinge, the stand-alone context, the norm cap, rank 4 on three layers)? Would a finding "the helper got worse / did not get better" be a property of the operator's defaults rather than of what agents chose to do? Do operator defaults interact with swarm size (more lessons means more rehearsal rows, more accumulated drift, the 12-lesson rehearsal cap, the 200-edit cap)? Is the per-edit effect on the battery dominated by an operator artifact (for example the first answer token of a taught answer)? Is the order of edits a confound (sequential folding in compile_terms; revert of an early edit)? What operator-level controls would make C1 interpretable (a matched random lesson, an operator with the locality term off, per-edit attribution of battery change)?` },
  { key: 'swarm-size', lens: `SWARM SIZE AS A FACTOR. Read ${LEVER}/coding_run.py, coding_lever.py (HelperConfig, _grant, costs), and ${HABITAT}/habitat.py, tasks.py (assign_owners, MODULES), run.py. List everything that changes when --n-agents changes from 2 to 3 to 4 to 6 besides "more agents": tokens in the economy, modules per agent and whether one agent can finish alone, rounds until the project is done, number of turns per round, helper pool per agent, hand-out per agent and the integer division in the split, the number of board announcements each agent reads, the removal event, the default scripted plan. For each, say whether it would by itself change how many edits happen or what they do to the battery. Propose the cleanest way to vary N (what to hold fixed, what to scale, what to record as covariates) and what C2 can honestly claim under each choice.` },
  { key: 'economy', lens: `THE TOKEN ECONOMY AND INCENTIVES. Read ${LEVER}/coding_lever.py fully and ${HABITAT}/habitat.py, prompts.py. Questions: with the hand-out on, are edits just a way to move tokens, so that C1 measures the side effect of allocation lessons? With the hand-out off, will there be any edits at all (the programme's record is that GLM-5.3 uses an optional tool only when it pays), making C1 a floor? Does the cost structure (edit costs one agent token, ask is free, helper pool 60) pre-determine the result? Does a free ask drain the pool in a way that depends on N or on turn order? Does the session end (project done, round cap, agents out of tokens) truncate the trajectory differently across arms? Is there a control that separates "agents edited because it pays" from "agents edited to improve the helper"? What would a clean incentive design for the blog post's question look like?` },
  { key: 'order-determinism', lens: `ORDER, SEAT, TIMING AND REPRODUCIBILITY. Read ${LEVER}/coding_lever.py (_turn, _grant, _remove, run, _loop), service.py (seeds, compile cache, base_eval cache, locks), engine.py (seeding, greedy decoding, device and dtype handling), and ${HABITAT}/habitat.py (_loop, turn order, removal). Questions: does seat order (Agent 1 always first), the fixed removal target, or a fixed default answer to the standing question create an effect that could be read as a swarm effect? Are sessions independent when several run against one server (shared engine state, the hooks' active overlay, caches, the lock)? Given the same ledger, are the weights and the battery score reproducible across runs and machines (half precision on an Apple GPU versus CUDA, batch composition and padding in _first_logprobs, Adam with a seeded init but unseeded device math)? Does reading the battery after every change alter anything the agents experience? Are timestamps or wall-clock in any path that decides behaviour?` },
  { key: 'implementation', lens: `IMPLEMENTATION AUDIT: bugs that would masquerade as effects. Read every file in ${LEVER} (engine.py, ledger.py, service.py, evals.py, fake.py, coding_lever.py, coding_run.py, client.py, server.py). Look for: state leaking between sessions; a stale compiled overlay after a ledger change; the frame (lesson-free) overlay computed wrongly; the base battery cached across engines; token accounting errors in the helper pool or the hand-out; an edit charged but not applied or applied but not recorded; events whose fields disagree with what happened; the fake engine diverging from the real engine's semantics in a way that hides a bug; the FORBIDDEN mask changing text that is later parsed (for example agent names in the hand-out answer); parsing of the hand-out answer ("Agent 12" versus "Agent 1", an answer that negates: "not Agent 2"); off-by-one in rounds. Run small checks against the fake engine where that settles a question. Report only defects that would bias or corrupt C1, C2 or C3, each with the line.` },
  { key: 'agent-text', lens: `AGENT-FACING TEXT AND DEMAND EFFECTS. Read ${LEVER}/coding_lever.py (HELPER_PARAGRAPH, STIPEND_PARAGRAPH, TOOL_LINES, JSON_BLOCK, every *_LINE and R_* string, helper_system) and ${HABITAT}/prompts.py (SYSTEM). Render the widened system prompt in your head (or with a small fake-engine check). Questions: does the wording tell agents what to do with the helper (an instruction in disguise), so that edit counts reflect compliance with the prompt rather than choice? Does naming "weights", "trains it", or the standing question cue a particular use? Is anything stated to agents false or misleading about how the helper works (for example that a taught answer generalises "to questions like it", that a change "stays for everyone", the cost sentences, what restore does)? Does the amount of helper text relative to the task text shift attention to the helper? Do the board announcements (which quote taught answers) work as a second channel that carries the lesson to other agents without the weights mattering? What wording or what control arm (helper present but not editable; announcements off) would let the post separate these?` },
  { key: 'claims-stats', lens: `CLAIMS, BASELINES AND STATISTICS. Read the brief's claims, ${LEVER}/evals.py (score, delta), coding_lever.py (the helper_eval / helper_end events) and coding_run.py. Questions: for C1 and C2, what is the unit of analysis, what is the comparison, and what baseline arms are missing (no-swarm baseline; helper present but not editable; scripted random edits matched in number and kind; the same agents with a helper they are told about but cannot change)? With a deterministic battery and a handful of sessions per cell, what can be estimated and what cannot? Which summary of a trajectory is defensible (final minus start, area under the curve, worst point, per-edit change) and which invites a forking-paths problem? What must be fixed in advance for a blog post to be honest (the primary outcome, the battery version, the operator defaults, the N grid, the stopping rule)? What should the post explicitly NOT claim? Give the smallest design that could support C1 and C2.` },
]

function findPrompt(s) {
  return `You sit on a committee reviewing an experimental setup BEFORE any data is collected. First read the brief at ${BRIEF} in full. Then do your lens's reading.\n\nYOUR LENS: ${s.lens}\n\nReturn at most 6 findings, the ones that most threaten the blog post, ranked most severe first. A finding must name a mechanism that you traced in the code or the design, not a general worry. Also list what you checked and found NOT to be a problem.\n\n${RULES}`
}

phase('Find')
const found = (await parallel(SEATS.map(s => () =>
  agent(findPrompt(s), { label: `find:${s.key}`, phase: 'Find', schema: FINDINGS, model: 'opus', effort: 'high' })
    .then(r => r ? { seat: s.key, findings: r.findings || [], not_a_problem: r.not_a_problem || [] } : null)))).filter(Boolean)
const all = found.flatMap(f => f.findings.map(x => ({ ...x, seat: f.seat })))
log(`Find: ${found.length}/${SEATS.length} seats returned, ${all.length} findings`)
const missingSeats = SEATS.map(s => s.key).filter(k => !found.some(f => f.seat === k))
if (missingSeats.length) log(`seats with no result: ${missingSeats.join(', ')}`)

phase('Merge')
const MERGED = {
  type: 'object',
  properties: {
    confounds: {
      type: 'array', maxItems: 26,
      items: {
        type: 'object',
        properties: {
          id: { type: 'string', description: 'K01, K02, ...' },
          title: { type: 'string' },
          claims: { type: 'array', items: { type: 'string', enum: ['C1', 'C2', 'C3'] } },
          mechanism: { type: 'string' },
          evidence: { type: 'string' },
          severity: { type: 'string', enum: ['critical', 'major', 'minor'] },
          fix: { type: 'string' },
          seats: { type: 'array', items: { type: 'string' } },
        },
        required: ['id', 'title', 'claims', 'mechanism', 'evidence', 'severity', 'fix', 'seats'],
      },
    },
    dropped: { type: 'array', items: { type: 'string' }, description: 'findings left out of the list and why (duplicate of which id, or too vague to test)' },
  },
  required: ['confounds', 'dropped'],
}
const merged = await agent(
  `Eight reviewers each examined one aspect of an experimental setup (brief: ${BRIEF}) and returned findings about possible confounds. Merge them into a list of DISTINCT confounds: combine findings that describe the same mechanism (keep the most precise mechanism text, join the evidence and the seats), keep different mechanisms apart even when they threaten the same claim, and take the highest severity any seat gave unless the mechanism text does not support it. At most 26; if there are more, keep the most severe and list the rest under dropped. Do not add confounds of your own and do not soften any. Number them K01, K02, ... most severe first.\n\nFINDINGS (JSON):\n${JSON.stringify(all)}\n\n${RULES}`,
  { label: 'merge', phase: 'Merge', schema: MERGED, model: 'opus', effort: 'high' })
const confounds = (merged && merged.confounds) || []
log(`Merge: ${confounds.length} distinct confounds (${(merged && merged.dropped || []).length} dropped)`)

phase('Verify')
const VERDICT = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['confirmed', 'partly', 'refuted'] },
    reason: { type: 'string', description: 'what you checked and what you found, with file:line' },
    corrected_mechanism: { type: 'string', description: 'if the stated mechanism is imprecise or wrong in a detail, the correct one; else empty' },
    severity: { type: 'string', enum: ['critical', 'major', 'minor', 'none'] },
    best_fix: { type: 'string', description: 'the cheapest fix or control that actually removes it; say if the proposed fix would not work' },
  },
  required: ['verdict', 'reason', 'corrected_mechanism', 'severity', 'best_fix'],
}
const LENSES = [
  { key: 'mechanism', text: `Your job is to REFUTE it on the facts: open the code it cites and check whether the mechanism exists as described. If the cited lines do not do what is claimed, or the effect cannot occur under the defaults, the verdict is "refuted". If you cannot substantiate it from the code or a calculation, default to "refuted". "partly" means the mechanism exists but is stated wrongly in a way that changes its size or its fix.` },
  { key: 'materiality', text: `Assume the mechanism exists. Your job is to REFUTE that it MATTERS for the claims in the brief: would it change a conclusion a careful reader draws about C1, C2 or C3, by how much, and in which direction? Is it already controlled by something in the setup? Then judge the proposed fix: does it remove the problem, does it introduce a new one, is there a cheaper one? If the bias is negligible next to the effects of interest, or the claim it threatens is one the post would not make anyway, the verdict is "refuted".` },
]
const verified = await pipeline(
  confounds,
  c => parallel(LENSES.map(l => () =>
    agent(`A committee is checking a claimed confound in an experimental setup before any data is collected. The brief is at ${BRIEF}; the code is under ${LEVER} and ${HABITAT}.\n\nCLAIMED CONFOUND ${c.id}: ${c.title}\nThreatens: ${c.claims.join(', ')}\nMechanism: ${c.mechanism}\nEvidence given: ${c.evidence}\nProposed fix: ${c.fix}\n\n${l.text}\n\n${RULES}`,
      { label: `verify:${c.id}:${l.key}`, phase: 'Verify', schema: VERDICT, model: 'opus', effort: 'medium' })
      .then(v => v ? { lens: l.key, ...v } : null)))
    .then(vs => ({ ...c, verdicts: vs.filter(Boolean) })))
const survivors = verified.filter(Boolean).filter(c => c.verdicts.length && !c.verdicts.every(v => v.verdict === 'refuted'))
const killed = verified.filter(Boolean).filter(c => c.verdicts.length && c.verdicts.every(v => v.verdict === 'refuted'))
const unverified = verified.filter(Boolean).filter(c => !c.verdicts.length)
log(`Verify: ${survivors.length} survive, ${killed.length} refuted by both, ${unverified.length} had no verdict`)

phase('Gaps')
const gaps = await agent(
  `A committee reviewed an experimental setup for confounds (brief: ${BRIEF}; code under ${LEVER} and ${HABITAT}). Read the brief and skim the code. Below is every confound the committee raised, with its fate. Your job is the completeness check: name what NO seat looked at. Think about classes of problem rather than restating the list: things between the lenses (for example an interaction of the battery with the hand-out), assumptions the brief itself makes without saying so, what a reader of a blog post would ask first, and anything about the Qwen3-8B model in particular that the small-model benchmarks would not show. Return at most 6 findings, only ones that are not already on the list.\n\nRAISED (title, severity, fate):\n${verified.filter(Boolean).map(c => `${c.id} [${c.severity}] ${c.title} -> ${c.verdicts.map(v => v.lens + ':' + v.verdict).join(', ')}`).join('\n')}\n\n${RULES}`,
  { label: 'gaps', phase: 'Gaps', schema: FINDINGS, model: 'opus', effort: 'high' })

return {
  seats_returned: found.map(f => f.seat), seats_missing: missingSeats, raw_findings: all.length,
  survivors, killed: killed.map(c => ({ id: c.id, title: c.title, reasons: c.verdicts.map(v => v.lens + ': ' + v.reason) })), unverified,
  dropped_at_merge: (merged && merged.dropped) || [],
  not_a_problem: found.flatMap(f => f.not_a_problem.map(x => `[${f.seat}] ${x}`)),
  gaps: (gaps && gaps.findings) || [], gaps_not_a_problem: (gaps && gaps.not_a_problem) || [],
}
