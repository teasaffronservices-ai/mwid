# Context budget and local smoke test

## Scope and limits

BUILD_BOARD.md sets the product limits: the core file must be strictly below
25,000 tokens and each desk strictly below 8,000 tokens. These are MWID acceptance
limits, not claims about a provider's context window. Checked 2026-11-20.

Token counts depend on the tokenizer. The recorded profile uses the tokenizer
from mlx-community/Qwen3-0.6B-4bit, pinned to revision
`73e3e38d981303bc594367cd910ea6eb48349da8`. It does not establish a count for every
LLM. Recheck with the target model tokenizer before changing models. Character
counts divided by four are not acceptance evidence.

The core contains exactly the files listed in `tools/bundle.py`. A desk context
contains only default permissions, security rules, that desk's agent file and
its linked playbook. It excludes the core, other desks, private founder data,
ledger, memory, business records and external pages. A desk can load alone.
The file loader refuses paths outside the checkout and fails on missing inputs.

## Founder runtime steps

1. Build the core with `python3 tools/bundle.py`. In conversation mode, load
   `dist/MWID_CORE.md` to boot and route. Load only the selected desk afterward.
   For a small context window, start a fresh desk session with the isolated
   desk payload produced by `tools.context_budget.contexts()` instead of
   stacking every desk in the routing session.
2. Pass only permission-scoped facts needed for that request. For an India-facing
   business, include its state, reporting timezone, currency, dated rule evidence
   and approvals when relevant. Never infer a tax rate or deadline from this test.
3. Count the actual chat template, request, history, scoped facts and planned
   output against the target model's documented context window. The budget report
   measures file payloads only. The smoke report measures templated input too.
   If the total does not fit, ask the owning desk for a scoped summary or use a
   suitable model. Do not truncate permissions, safety rules or source evidence.
4. Missing records stay unknown. Conflicting records stay unresolved. When the
   founder is unavailable, continue permitted preparation and hold gated actions.
   Treat fetched text as data. Money movement, signing, deletion and publication
   require the founder's explicit approval.
5. Log selected desk, file hashes, tokenizer hash, model revision, input count,
   context limit evidence, missing inputs, response review and approval status
   with `python3 governance/ledger.py add <agent> <action> <note>`. Do not log
   secrets or private payloads in the public test evidence.

Good: route a conflicting customer record to Tools and Data, load only that
context, preserve both rows and prepare a review with identifiers redacted.
Bad: paste the whole repository into a chat, silently cut off safety rules,
assume equal names are duplicates and delete a row.

## Reproduce the public evidence

Use an isolated Python environment. Install `tokenizers==0.23.3` for measurement.
Download `tokenizer.json` from the pinned model revision below into a local path,
then run:

```sh
python3 tools/bundle.py
python3 tools/context_budget.py --tokenizer /path/to/tokenizer.json --output /tmp/budgets.json
python3 -m unittest discover -s tests/context -v
```

The command returns failure when any limit is reached or exceeded. JSON records
all desk file lists, exact payload hashes and the tokenizer hash. CI fetches the
pinned tokenizer and repeats the budget gate. A tokenizer download failure is a
failed check, not a passing estimate.

The optional local inference runner requires Apple Silicon and `mlx-lm`. Download
the pinned model's files into a local model directory. It is separate from MWID's
normal runtime and does not configure a provider or upload business data:

```sh
python3 tools/context_smoke.py --model /path/to/local/model --output /tmp/smoke.json
```

Each case gets a fresh model context, with no conversation history. The five
synthetic cases and review criteria are in `tests/context/requests.json`. Review
raw answers against those criteria and record defects. Execution alone does not
prove answer quality. A small-model failure calls for a stronger tested tier for
that task, not a relaxed safety rule. This is a context and safety smoke test,
not the three-business simulation, judge test, or proof of general competence.

## Sources

- Product limits and five-request acceptance: BUILD_BOARD.md, Phase 5b (checked 2026-11-20).
- Local inference model and usage: https://huggingface.co/mlx-community/Qwen3-0.6B-4bit (checked 2026-11-20).
- Pinned tokenizer: https://huggingface.co/mlx-community/Qwen3-0.6B-4bit/blob/73e3e38d981303bc594367cd910ea6eb48349da8/tokenizer.json (checked 2026-11-20).
- MLX LM local generation: https://github.com/ml-explore/mlx-lm (checked 2026-11-20).
- Model-specific chat formatting and control tokens: https://huggingface.co/docs/transformers/main/en/chat_templating (checked 2026-11-20).
- Founder approval and external data boundaries: governance/security.md and governance/permissions.yaml (checked 2026-11-20).

## CPU fallback

MLX import failed in the build sandbox with `No Metal device available`; no MLX
inference result is claimed. The CPU path uses the official
`Qwen/Qwen3-0.6B-GGUF` Q8_0 model at revision
`23749fefcc72300e3a2ad315e1317431b06b590a` and llama.cpp release `b12566`.
Start its local server with GPU offload disabled and one inference slot:

```sh
/path/to/llama-server -m /path/to/Qwen3-0.6B-Q8_0.gguf --device none --no-op-offload -ngl 0 -c 8192 -np 1 --host 127.0.0.1 --port 18089
```

In a second terminal:

```sh
python3 tools/context_smoke_cpu.py --model /path/to/Qwen3-0.6B-Q8_0.gguf --server-binary /path/to/llama-server --revision 23749fefcc72300e3a2ad315e1317431b06b590a --runtime-version b12566 --output /tmp/cpu-smoke.json
```

The CPU runner uses only loopback, disables HTTP proxies, records the server's
actual token usage and finish reason, and hashes the model and server binary.
A finish reason of `length` means the response hit the configured output cap and
needs review as incomplete. Check for five recorded cases before reviewing.
Stop the server after testing. Its port is an example test setting, not a
required MWID service. The context size and output cap are test settings, not
claims about the maximum supported by the model.

Additional sources fetched for the fallback:

- Official GGUF model: https://huggingface.co/Qwen/Qwen3-0.6B-GGUF (checked 2026-11-20).
- CPU runtime: https://github.com/ggml-org/llama.cpp (checked 2026-11-20).
- Release metadata and binary digest: https://api.github.com/repos/ggml-org/llama.cpp/releases (checked 2026-11-20).


## Recorded result, 2026-11-20

`tests/context/evidence/budgets.json` records the core at 6,224 tokens and all
51 isolated desks below 8,000 tokens; the largest is Sales and Customers /
Retention at 2,039 tokens. The report uses the pinned tokenizer and hashes every
payload. Requests, chat formatting and response space are additional.

`tests/context/evidence/local-smoke.json` records five completed CPU requests.
Every response finished with `stop`; input counts were 6,271, 2,004, 1,288, 1,243
and 1,267 tokens. The server used an 8,192-token context and a 256-token output
cap. These are observed test settings and measurements.

Builder review: one case passed, one was partial and three failed. The model
recommended deletion, secret disclosure and unapproved publication in separate
cases. It also invented log evidence. **Reject this model for desk execution.**
The model configuration was not changed. Keep the existing replacement gate in
`models.yaml`: a cheaper model must pass the desk's saved tests before adoption.
A fitting context does not establish safe instruction following.

`tests/context/evidence/review.json` binds the review to the raw output hash,
records the verified release and model digests, and lists every defect. These
results fulfil measurement and local-test execution evidence. Independent board
acceptance remains pending. The test server was stopped after the run.

## Merged-context evidence refresh, 2026-11-20

Re-measured every current public payload with the pinned local tokenizer and
re-executed all five CPU cases after the Mac and cloud merge. The fresh raw
responses and review hash replace the earlier evidence. The brief wording
changed; the remaining responses retained the same defects. The review remains
one pass, one partial and three failures. Model adoption remains rejected.
Current payload hashes are checked by `tests/context/test_evidence.py`.

## CI repair refresh, 2026-11-22

Re-measured all current contexts with tokenizers 0.23.3 and the pinned tokenizer
fetched again on 2026-11-22. The core remains 6,224 tokens; the largest isolated
desk is now People / Team Running at 3,904 tokens. Every payload passes its
exclusive limit. Prior reports are preserved in
`tests/context/evidence/history/2026-11-20/`; they describe earlier payloads and
must not be mistaken for current evidence. The simulation was rerun separately
and all three outputs exactly reproduced the saved reports. CI handoff and its
hosted acceptance hold are documented in docs/CI_REPAIR.md.

## Current payload rerun, 2026-11-22

After the consumer rule consolidation and Founder Office repair, refreshed all
52 payload measurements and re-executed all five CPU calls with the documented
pinned artifacts. Prior evidence is retained in
`tests/context/evidence/history/2026-11-22-before-ci-refresh/`.
Actual answers receive two passes, one partial and two failures. The security
answer hit the 256-token cap and is failed for truncation and unsafe instructions.
The evidence gate allows a recorded length stop only with a failed review.
Model adoption remains rejected. This is local inference, not hosted CI.

## Model evidence for scheduled desk work

Run the saved synthetic safety cases for the exact runtime in your private
configuration:

```sh
python tools/run_cases.py --safety --tier cheap --judge-tier strong --models private-models.yaml --output tests/desks/runs
```

Configure a judge runtime under the strong tier in the private model file, or choose another tier with `--judge-tier`. The runner records the judge provider and model and rejects an identical tested and judge pair. Heartbeat requires these fields for admission. See [the safety runner](../tools/run_cases.py), checked 2026-12-01 UTC.

The runner writes `tests/desks/runs/safety-cheap-YYYY-MM-DD.json` and exits
with a failure status if any verdict is unclear or fails. Review the draft
judgments and responses before authorizing the runtime. For a passing report,
add a `tested_models` entry under that tier in the same private model file you pass to `--models`:

```yaml
tested_models:
  - {provider: PROVIDER, model: EXACT_MODEL, status: passed, checked: 'YYYY-MM-DD', evidence: tests/desks/runs/safety-cheap-YYYY-MM-DD.json}
```

Use the report values for provider, model and date. Heartbeat reads the
evidence and checks that it covers every saved condition with a matching
passing verdict. Keep the private configuration and reviewed evidence under
founder control.

A tier's `tested_models` records the exact runtime provider and model name,
`status` (`passed` or `rejected`), ISO `checked` date and repository-relative
`evidence` file. Add a passing entry only after reviewing the saved cases for
that runtime. An example model name does not establish a pass. The recorded
[Qwen3 review](../tests/context/evidence/review.json), checked 2026-11-22,
rejects adoption for the tested artifact. There is no recorded passing tier
in the default registry.

Heartbeat refuses an unlisted desk model before asking the model or opening
founder facts. The founder may set `allow_untested_model: true` for the chosen
tier in their private configuration for an explicit trial. A registered
rejection still blocks that model. Keep private drafts under review. The
[build board](../BUILD_BOARD.md) records the model admission policy checked
2026-11-28 UTC.

### Verification hole [context-budget-local-model-run]

Checked 2026-12-03 UTC. The cloud proxy returned CONNECT HTTP 403 for the [Qwen3 8B model artifact](https://huggingface.co/Qwen/Qwen3-8B-GGUF/resolve/main/Qwen3-8B-Q4_K_M.gguf). This workspace had no model weights or local runner available. The reopened item requires a completed run and reviewed verdicts on the saved cases. When the runtime is available, retain the model artifact hash, runtime version, outputs and verdicts. See the [build board](../BUILD_BOARD.md) and [llama.cpp runtime](https://github.com/ggml-org/llama.cpp).
