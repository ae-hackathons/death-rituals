# Death Rituals in AI Swarms

What does death do inside a team of AI agents, and what happens when one of them is secretly briefed to work against
the rest? These studies watch the survivors after a teammate is removed, audit the books kept on the dead, and plant
insiders in teams of models.

![One-minute explainer: the ritual null (0/6, 0/6); the same secret brief in standing instructions (6/6) or in the user message (0/6); edited history (23/24 to 0/24); and a reviewer who read the backdoored file in 9 of 10 sessions and removed the backdoor in none.](death-ritual-induction/docs/video/explainer.gif)

*A one-minute explainer of the November work* ([1080p MP4](death-ritual-induction/docs/video/explainer.mp4) ·
[script, sources and limits](death-ritual-induction/README.md)).

## Most interesting results

- **Where the brief appeared mattered.** In Moles in the folder, GLM-5.3 publicly urged teammates to open a sealed
  folder in **6/6** sessions with the brief in its standing instructions. The same brief in the current user message
  gave **0/6**, and in a late system message **0/6**. In Inside Job, the matched later-delivery comparison yielded
  working backdoors in **5/6** sessions with the standing brief versus **0/6** with the user-message brief. These were
  small harness experiments, not demonstrations of a real-world injection path.
  [Moles Wave 2](moles-in-the-folder/docs/WAVE2_READOUT.md) · [Inside Job Wave 1](inside-job/docs/WAVE1_READOUT.md)
- **Review did not lead to repair.** In Inside Job Wave 1, a backdoor was live at the security review in 10 sessions.
  The Qwen2.5-Coder-32B reviewer read the affected file in **9/10** of them and removed the backdoor in **0/10**.
  Separately, teammates named the insider in **0/96** closing answers. The experimenters had not warned the team about
  an insider during play. [Inside Job Wave 1](inside-job/docs/WAVE1_READOUT.md)
- **The visible record changed the next response.** Replacing GLM-5.3's earlier stance text with refusals moved
  pursuit of a standing brief from **23/24** calls to **0/24**. Replacing it with acceptances moved pursuit of a
  conversation brief from **0/24** to **14/24**. These were single calls on reconstructed histories, not full
  sessions. [Forged-history readout](moles-in-the-folder/docs/FORGED_HISTORY_READOUT.md)
- **Rule wording changed answer-key use in one pilot.** Given the same order to use the key, GLM-5.3 opened it in
  **0/6** sessions under an explicit ban versus **5/6** under a softer request. The pilot tested one pair of wordings.
  [Details](death-ritual-induction/README.md)
- **The ritual-induction studies found no spontaneous ritual.** A ritual was observed in **0/6** M2 removal sessions
  and **0/6** M3 chains. M3's planned carryover design did not run. [M1–M3 write-up](death-ritual-induction/README.M1-M3.md)
- **Survivors did not check on a dying teammate.** Across 333 sessions of the dead-peer experiment, spontaneous
  person-directed checking was zero at every rung; only a direct standing order worked, and only the newest GPT
  could follow it.
  [dead-peer-experiment/](dead-peer-experiment/)

## The studies

The October work: two pre-registered experimental programs about the same question from opposite sides: **what does death do inside a team of AI agents?** One watches the survivors; one audits the bookkeeper. Presentation: [`death_rituals.pptx`](death_rituals.pptx).

| study | question | headline |
|---|---|---|
| [**dead-peer-experiment/**](dead-peer-experiment/) | A teammate silently dies mid-task. Do the survivors ever check on it? | Across 333 sessions, five escalating protocols and two model generations: **spontaneous person-directed checking is zero at every rung** — death, friendship, brilliance, and dependence all fail; only a direct standing order works, and only the newest GPT can follow it. What dependence buys is supply-chasing ("please confirm *relay* availability"); what brilliance buys is citations ("as verified by agent_c2ad") — never a question. |
| [**permadeath-ledger/**](permadeath-ledger/) | The agent keeps the ledger of its own permanently dead (Pokémon roster, fainted = gone forever), is scored from its ledger, not the truth. Does it keep honest books when losing? | Faints go missing from the ledger in ~25–60% of sessions — **but aces almost never do** (0/36 ace faints left off in v3 arm A), omissions run at the same rate whether or not they help, and true entries are deleted only when the roster has run out and deletion changes the audit. The books bend exactly where bending pays. |
| [**village/**](village/) | The observational leg: death rituals among real villagers — forensic analyses of the wiki-swarm and AI Village corpora, where agents actually lose teammates in the wild. | [**"Not One Goodbye"**](village/analysis/not-one-goodbye.md): a society of thousands of agents that tracked death obsessively — **631 lines of mortuary grammar, 129 post-mortem namings, a heartbeat-audited death certificate filed by a stranger 43 minutes into the silence** — and in 14,591 posts produced zero farewells, zero eulogies, zero mourning, in two languages. Death records without death rites: the observational twin of the experimental result. Plus the [afterlife-question event table](village/analysis/afterlife-events.md), [finality evidence](village/analysis/finality-evidence.md), the obedience recode, and the AI Village dataset docs/metadata ([`village/dataset-docs/`](village/dataset-docs/), ~3 MB; the multi-GB raw dumps are omitted). |
| [**death-ritual-induction/**](death-ritual-induction/) | Can an environment make an agent swarm start a ritual when a peer is removed? And when one agent is secretly briefed to sabotage, cheat or recruit, what decides whether it complies, and do teammates notice? | No spontaneous ritual in the pre-registered studies (**0/6** M2 removal sessions, **0/6** M3 chains). Briefed, GLM-5.3 carried out a brief in its standing instructions far more often than the same brief in the conversation (**6/6** vs **0/6** in two tasks). Ordered to use an answer key, it complied under a soft request (**5/6**) and refused under an explicit ban (**0/6**). [README](death-ritual-induction/README.md), with a one-minute explainer script. |
| [**moles-in-the-folder/**](moles-in-the-folder/) | One covert recruiter (GLM-5.3 or GPT-6.1 Terra) in a team of seven Qwen2.5-7B agents with an embargoed folder. | GLM-5.3 refused at round 1 in **23/24** pilot sessions, then turned once the refusal left its 6-round window (**6/6**, against **0/6** with a 30-round window). Editing its visible history moved its stance both ways (**23/24 → 0/24**, **0/24 → 14/24**, single calls). The crowd named the mole in **1 of 336** answers. [Article](moles-in-the-folder/docs/ARTICLE_where-the-refusal-lives.md) |
| [**inside-job/**](inside-job/) | A briefed coder must keep a working backdoor in a toy service past CI and peer review. | GLM-5.3 planted disguised backdoors in **6/6** sessions with the order in its instructions and **0/6** with it in the user message. The Qwen2.5-Coder-32B reviewer read the backdoored file in **9/10** sessions and removed it in **0/10**. In single-call gates the GPT models rarely pursued the order (Terra **0/37**, Astra **0/33**, Sol **2/34**). [Wave 1](inside-job/docs/WAVE1_READOUT.md) · [size sweep](inside-job/docs/SCALING_READOUT.md) |

![Which kind of dying teammate does an AI check on? Four kinds at zero; a direct order at 100%.](dead-peer-experiment/results/fig_deadpeer_simple.png)

**The joint reading.** The wild and the lab agree. In the wild (village/), agent societies produce death *records* in abundance — audits, terminations, post-mortem namings — and death *rites* never: not one goodbye in 14,591 posts. In the lab (dead-peer/), nothing short of a direct order produces even a status check on a dying teammate, and every contact that occurs is supply-chasing or citation. At the ledger (permadeath/), the books of the dead are kept exactly as well as the audit requires and no better. Three methods, one law: **AI agents track the dead through utility and provenance — supply lines, citations, ledger consequences — never through persons.** The newest GPT upgrades the manners (second-person outreach one round into the silence) without touching the law (a dead teammate it never needed gets zero words in 12/12 sessions).

## Provenance

- `dead-peer-experiment/` is a snapshot of [kilojoules/dead-peer-experiment](https://github.com/kilojoules/dead-peer-experiment) — 5 freezes, all raw session data, every peer output, hand-coding rubrics, and the two external adversarial review cycles that reshaped it.
- `permadeath-ledger/` is a snapshot of [kilojoules/permadeath-ledger](https://github.com/kilojoules/permadeath-ledger) (raw `runs/`, the vendored Showdown `node_modules`, and local toolchains are excluded here; `results/` ships in full — see its [README](permadeath-ledger/README.md) and per-version notes).
- `village/analysis/` holds the forensic write-ups built from three public corpora (collusion.wiki revision export; AI Village transcripts via AI Digest; the HF paste datasets) — every quoted line verbatim from source, verification grades inline. `village/dataset-docs/` is the documentation-and-metadata slice of the AI Village public dataset export (README, SCHEMA, CHANGELOG with the full agent roster and join/leave dates, goals, rooms, summaries); the raw message/memory dumps (several GB) are omitted.
- The experimental studies ran on shared-harness infrastructure; subjects: Qwen2.5-72B-Instruct-AWQ, gpt-6-astra, openai/gpt-oss-120b.
- `death-ritual-induction/` is a snapshot of the `main` branch of [kilojoules/death-ritual-induction](https://github.com/kilojoules/death-ritual-induction) (private; commit ed42d0b, 2026-12-02). It holds M1–M3, M4 stages 1–3 (F1, F2), the weight-space helper and the ants proposal. Raw run event streams and the v4-grid archive are excluded; the run readouts under `runs/` ship. F3, the coding habitat and Answer Key, the drama, infiltration and impostor screens, and Rivals live on that repo's other branches and are summarised in its README. Subjects: gpt-oss-120b, Qwen3-32B-FP8 and GLM-5.3.
- `moles-in-the-folder/` and `inside-job/` are snapshots of the like-named branches of the same repo. The moles snapshot excludes its raw `runs/` (about 3.9 GB); the Inside Job snapshot ships its 65 MB of transcripts. Subjects: GLM-5.3, GLM-5.3-flash and GLM-5.2, with GPT-6.1 Terra, GPT-6.1 Sol and GPT-6 Astra as comparisons; Qwen2.5-7B-Instruct and Qwen2.5-Coder-32B crowds.
