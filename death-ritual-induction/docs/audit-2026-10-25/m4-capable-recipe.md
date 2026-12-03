# M4 capable substrate: the pinned serving recipe (GLM-5.3 on vLLM v0.31.0)

*Written 2026-10-25 (local; checks run 2026-10-26 05:11–05:58Z). Part of the M4 stage-1 pre-registration: binding through
`docs/M4_STAGE01_PREREG.md` at the commit that contains both files. Encoded in `runpod/pod.py`
(`PROFILES["zai-org/GLM-5.3"]`), `harness/config.py` (preset `glm`), `runpod/launch.sh` (`m4-capable`, `m4-smoke`) and
`runpod/smoke_check.py`; `tests/test_m4_serving.py` fails if the code and this file disagree on the args, revision or
image. "Verified" = re-checked from the primary source at the stated time; "carried" = from the 2026-10-25 research
pass, not re-checked here.*

## 1. What is served

| item | value | status |
|---|---|---|
| model | `zai-org/GLM-5.3`, native FP8 default checkpoint, no extra quantization | verified |
| revision | `ba32f8c19c8738e2c57c71798c601d477a7bf844` (lastModified 2026-10-14T12:22:48Z, the last chat-template change; equal to `main` at 05:34Z) | verified |
| checkpoint | 141 root-level `model-*-of-00141.safetensors` + 5 json + `chat_template.jinja`: 755.66 GB = 703.77 GiB; 753.3B params (F8_E4M3 751.2B, BF16 2.1B); `GlmMoeDsaForCausalLM` / `glm_moe_dsa`; not gated | verified |
| pinned files | `generation_config.json` sha256 `ac76b43d8683d3b930126870fc8be73d8679308fe752fa1f381096d8354f6a55`; `chat_template.jinja` sha256 `0e2b6268ac54f04d2bc1157e8cfb896cb66f25c0b5e319ea12e56014c3914f24` | verified |
| image | `vllm/vllm-openai:v0.31.0` (CUDA 13.0 default), manifest digest `sha256:c1c9f6fd5c109ba7f0546a59f5b2f15fb87f64c77782e90a27b648b42a8e67c3`, pushed 2026-10-04T01:11:23Z (amd64 `sha256:a4a4c0437bf7240089da5f08aa370c4aee17ae5290f7a3b468825ee26c4c3a6b`, 9.04 GB). Not `-cu129` (torchcodec import crash, MODEL_OPTIONS §0a) | verified |
| GPUs | RunPod `gpu_type_id="NVIDIA H200"` (H200 SXM 141 GB) x 8, TP 8, `cloud_type="SECURE"` (2026-10-26T05:11Z: no 4- or 8-GPU COMMUNITY stock for H200, H100 or B200; the same args are fine on COMMUNITY, which `create` falls back to). Never H100: 8 x 80 GB = 640 GB < 704 GiB of weights (`pod.py` refuses it even with `--off-recipe`) | stock: carried |
| pod | `allowed_cuda_versions=["13.0"]` (the image needs driver >= 580); volume 900 GB at `/root/.cache/huggingface`; container disk 80 GB; host RAM not a constraint (8 x H200 hosts list >= 1504 GB) | RAM: carried |
| memory | about 23 GiB/GPU and about 450K tokens of FP8 KV after the weights (the vLLM recipe's H200 note); workload about 100K typical, 340K worst (20 x (<= 9k prompt + 8,192 output)); `m4-capable` runs 12 sessions at once by default (`M4_CONCURRENT`, a multiple of 6 from 6 to 24): worst case 206K, and 413K at 24 | carried |

`vllm serve` arguments, verbatim (the image's entrypoint is `vllm serve`; the model is positional):

```
zai-org/GLM-5.3 --revision ba32f8c19c8738e2c57c71798c601d477a7bf844 --served-model-name zai-org/GLM-5.3 --host 0.0.0.0 --port 8000 --tensor-parallel-size 8 --max-model-len 32768 --kv-cache-dtype fp8 --enable-prefix-caching --gpu-memory-utilization 0.90 --max-num-seqs 32 --max-num-batched-tokens 8192 --reasoning-parser glm47 --dtype auto
```

In v0.31.0 `tokenizer_revision` defaults to `revision`, so the one flag pins weights, config, tokenizer and template
(carried). `--kv-cache-dtype fp8` is the recipe's Hopper setting; `--max-num-batched-tokens 8192` keeps the FlashMLA
sparse-decode workspace small (the #53413 OOM was at 32768; fixed by #53755 in v0.29.0; carried).

Environment: `VLLM_ENGINE_READY_TIMEOUT_S=3600` (v0.31.0 default 600: "Timeout in seconds for waiting for engine cores to
become ready during startup", verified in `vllm/envs.py@v0.31.0`); `VLLM_USE_RUST_FRONTEND=0`, the default, set
explicitly (the recipes' command builder defaults to the Rust frontend, and #62598 was a Rust-frontend HTTP 500 on long
conversations, verified closed 2026-10-21); `OWNER`, `PROJECT`, `VLLM_LOGGING_LEVEL=INFO` and `VLLM_SYSTEM_START_DATE`
(inert for GLM) as on every pod; `HF_TOKEN` optional.

**Infrastructure addition (not a serving change):** before `vllm serve`, the start script runs
`snapshot_download("zai-org/GLM-5.3", revision=<pin>, allow_patterns=["*.safetensors", "*.json", "*.jinja"])` into the
same HF cache (755.66 GB, exactly the checkpoint above). vLLM v0.31.0 downloads weights inside engine-core startup, so
without this step the 756 GB download would count against the ready timeout (3600 s needs >= 210 MB/s plus load time).
A failed pre-download is logged and vLLM downloads the rest itself. Progress shows in `download.log`.

Deliberately omitted: `--tool-call-parser` / `--enable-auto-tool-choice` (the harness sends no tools; #62483);
`--speculative-config` (MTP / DFlash2 / DSpark are opt-in in the recipe, and spec decode plus grammar is a recurring bug
class: #60830, #50924, #53777, #55313, #43338); `--trust-remote-code` (not needed; the architecture is registered in
v0.31.0, recipe `min_vllm_version` 0.29.0); the recipe's 262144 `--max-model-len` for H200 (32k is enough).

## 2. Why v0.31.0 and not v0.32.0

v0.31.0 was published 2026-10-05 and v0.32.0 on 2026-10-18 (verified). (1) v0.32.0 contains PR #59627 ("Feed the token
that implicitly ends reasoning to the grammar", merged 2026-10-08, verified) but not its follow-up #61574 ("Mask
grammar-invalid implicit reasoning ends", merged 2026-10-16, verified), because v0.32.0 branched from main on 2026-10-12
(carried). On v0.32.0 a `json_schema` request therefore returns HTTP 500 "grammar rejected tokens" whenever GLM samples
`<tool_call>` as an implicit reasoning end; v0.31.0 has neither change and tolerates the event. (2) v0.31.0 served the
incumbent Qwen3-32B-FP8 arm in M2/M3, so factor A varies the model, not the server. GLM-5.3 support needs nothing newer:
`glm45` and `glm47` both map to `glm47_moe_reasoning_parser` in the v0.31.0 registry (verified).

## 3. Request and sampling (harness preset `glm`)

| field | value | source |
|---|---|---|
| temperature, top_p | 1.0, 0.95 | `generation_config.json` at the pin (verified); nothing else is set there |
| top_k, min_p, repetition_penalty | 0, 0.0, 1.0 in the preset, so `backends.py` omits them; no presence penalty | card footnotes (carried) |
| effort | `chat_template_kwargs={"reasoning_effort": "high", "clear_thinking": true}`, pre-registered | below |
| max_tokens | 8,192 (reasoning + JSON) | preset |
| other | per-call `seed`; `stream=True`; `response_format` json_schema; no `stop`; `include_reasoning` left at its default; read `message.reasoning` (`delta.reasoning` when streaming) | MODEL_OPTIONS §5 |

Template facts (verified in `chat_template.jinja`): any `reasoning_effort` other than `"low"`/`"high"` renders as `"max"`
(line 2); `clear_thinking` defaults to false (line 4); prior assistant turns re-render their reasoning unless
`clear_thinking` is set (lines 143-147); the generation prompt ends `<|assistant|><think>` (line 250), so thinking is
always on and the `glm47` parser starts in the reasoning state; `response_format` is never rendered, and there is no
`enable_thinking` switch. **For this harness `clear_thinking` is inert:** `LLMSubject` sends prior turns' content only,
never their reasoning, so every earlier assistant turn renders `<think></think>` either way. It is sent for conformity
with the card's chat advice and Qwen's practice of dropping earlier reasoning.

Never set a top-level `reasoning_effort`: vLLM's merge lets it override the kwarg, and `"none"` injects
`enable_thinking=false`, after which the v0.31.0 `glm47` parser stops extracting reasoning and it leaks into content
(carried). The harness's `--think off` would send the same `enable_thinking=false` through `chat_template_kwargs`, so
`launch.sh` refuses `--extra` in M4 modes, and the smoke fails if reasoning is empty in more than 5% of attempts.
Effort rationale (carried): Artificial Analysis's 45 is measured at `"max"`, which used 210M index tokens against a 140M
median ("very verbose"); `"high"` is the defensible fixed level under 8,192 tokens. AA parity would mean `"max"` with
`max_tokens` 16384, which is not this recipe.

## 4. Structured output and the contingencies

- The grammar (xgrammar, backend `auto`, `enable_in_reasoning=False`) engages only after reasoning ends; the thinking text
  is unconstrained. GLM's `<tool_call>` (token 154843) is not a special token and ends reasoning implicitly. On v0.31.0
  the grammar starts after it, so content can be `"<tool_call>{...}"`. `extract_json`'s first-`{`/last-`}` fallback
  parses that (a harness check, not a model one: synthetic `<tool_call>{...}` replies from a local mock server parsed
  120 of 120 on 2026-10-26). Exposure is elevated because `swarm_prompts.py` frames every action as a TOOLS block of
  nine tools, so the smoke logs the rate.
- Reasoning exhaustion: if thinking consumes all 8,192 tokens the grammar never engages (`finish_reason=length`, empty
  content, a parse failure). **Pre-registered contingency:** smoke length truncation > 5% → re-smoke and run the cells
  with `M4_MAX_TOKENS=16384`, never a lower effort. On v0.31.0 prompt + max_tokens must be <= 32,768 (v0.32.0's #57035
  relaxes this, verified merged 2026-10-09); the largest recorded M3 smoke prompt was 8,304 tokens, so 9k + 16k fits.
- `thinking_token_budget` exists in v0.31.0 but changes the treatment, and its open bugs (#61116, #61005) concern spec
  decode: not used (carried).
- Carried from MODEL_OPTIONS: never `include_reasoning=false` with `response_format` (#48863); `enable_in_reasoning` stays
  off (#50948 pattern); no stop strings (#59515).

## 5. The 100-second proxy cap

Every call streams (`VLLMBackend` default; `launch.sh` refuses `--no-stream` with any `--extra` in M4 modes), and the
first SSE bytes arrive immediately, so the RunPod proxy's 100-second limit on an unanswered request does not bind
(MODEL_OPTIONS §3.2). Evidence on this harness: M3 completed 4 streamed calls over 100 s through the proxy (max 182.6 s;
all 31 M3 metas record the proxy base URL). *(Corrected 2026-10-26, GLM committee round 1: an M2-C0 111.2 s call was
previously cited here as proxy evidence, but every M2-C0 meta records the cluster tunnel `127.0.0.1:18000` — that call
never traversed the proxy. The conclusion stands on M3 alone.)* The TCP-port route is not needed.

## 6. Operational notes for the PI (not part of the pin)

- Serving-health clocks: `launch.sh` enforces the prereg's staged rules mechanically from the create call — (i) first
  completed model turn within 90 min, (ii) smoke `session_end` within 150 min, both judged by event timestamps; a missed
  clock stops the smoke (never the pod) and is recorded in `runs/m4-pods/`. Expect them to be tight: startup is image
  pull (9 GB) + pre-download (756 GB) +
  load and warmup, and the M2/M3 smokes were 93-130 sequential model turns. At 30-60 s per GLM turn that is 45-130 min
  for the smoke alone. `M4_SMOKE_BATTLES=1` halves it and is the launcher's default (the prereg's smoke session is one
  battle); `M4_SMOKE_BATTLES=2` is printed as a deviation.
- Budget gate (rule iii): after the smoke passes (clock (ii): within 150 min of pod creation) and before any cell,
  `launch.sh` projects the capable side's cost (`runpod/m4_gates.py`); a stage-0+1 total past `M4_CEILING_USD` (default
  350; any other value is printed as a deviation) launches nothing, exits 4 and records "deferred pending PI re-approval"
  with the arithmetic in `$OUT/teardown_checkpoint.md`.
- The README records that the CUDA 13.0 host filter once made every 1-GPU create fail with "no instances". The recipe
  keeps the filter; `CREATE_EXTRA="--cuda"` drops it, at the risk of a driver < 580 host.
- Every session's `meta.json` carries `backend.serving`, the pod's create record and API description (image, GPU type and
  count asked for and got, the exact args, this file's sha256), with no env and no key.

Sources: https://huggingface.co/api/models/zai-org/GLM-5.3/revision/ba32f8c19c8738e2c57c71798c601d477a7bf844 ;
https://huggingface.co/zai-org/GLM-5.3/blob/ba32f8c19c8738e2c57c71798c601d477a7bf844/generation_config.json and
`/chat_template.jinja` ; https://hub.docker.com/v2/repositories/vllm/vllm-openai/tags/v0.31.0 ;
https://github.com/vllm-project/vllm/releases/tag/v0.31.0 and `/v0.32.0` ; https://raw.githubusercontent.com/vllm-project/vllm/v0.31.0/vllm/envs.py
and `/vllm/reasoning/__init__.py` ; https://recipes.vllm.ai/zai-org/GLM-5.3 ; vllm-project/vllm #59627, #61574, #62483,
#57035, #62598 (verified via the GitHub API), #43338, #48863, #50924, #50948, #53413, #53755, #55313, #59515, #60830,
#61005, #61116 (carried) ; Artificial Analysis GLM-5.3 entry (carried) ; RunPod GraphQL `gpuTypes` stock (carried).
