# Live pin

Read date: 2026-12-30 (EST)

A stranger rebuilds the command line from this file. Where a live doc disagrees with `SPEC.md`, the live doc is the command source. This file records no secrets.

## Machine

| Field | Value |
|---|---|
| `prime` | 0.38.0 |
| `uv` | 0.13.4 |
| Python repo pin | 3.11 |
| Python interpreter | 3.11.15 |
| `verifiers` | `>=0.5.3.dev1`, matching prime-envs. Resolved build on 2026-12-30: `0.5.3.dev21`. |
| Docker Engine | 29.10.2 |
| Solver image digest | `python@sha256:460ebf263e489b10d56154d7e3f4380623a3dbbb28c1c71d49a0a9766864801d` |
| Free disk at pin | 44 GiB |
| GitHub | https://github.com/dsonenine/buy-side-intake |
| Hub username | `dstape` |
| Prime workspace | Personal Account |
| Prime user id | `cmnkzzr7o002ikzpeobvwd5j5` |
| Personal wallet at pin | $50.00 USD, 0 billings, 2026-12-30 |
| Team `onenine` / `onenineio` | Admin access exists. Team wallet $0.00. Unused for this repo. |

Stage 0 disk log remains: 2.8 GiB before reclaim, 29 GiB after cache reclaim, 44 GiB after Claude VM bundle removal.

## Models confirmed on Prime Inference, 2026-12-30

Command: `prime inference models --search <id> --output json`  
Record: `docs/sources/prime-inference-models-2026-12-30.json`

| Arm | Inference id | Status |
|---|---|---|
| Cheap baseline | `deepseek/deepseek-v4.1-flash` | Present. prime-envs default for `uv run eval`. |
| Trainable baseline | `qwen/qwen3.5-9b` | Present. |

Rejected on this date, absent from Prime Inference:

| Candidate | Search result |
|---|---|
| `Qwen/Qwen3-4B-Instruct-2507` | 0 hits |
| `Qwen/Qwen3.5-2B` | 0 hits |

Hosted Training can pull a Hugging Face id that Inference does not serve. Baseline eval uses Inference. The two ids above are the baseline arms. Hosted SFT base is pinned at Stage 12 against the then-current training catalog. The trainable eval arm until that pin is `qwen/qwen3.5-9b`.

## Harness, runtime, sampling

| Knob | Value | Why this pin |
|---|---|---|
| First harness | `null` | Tool-less chat loop. Must be set. Omitted id falls back to `bash`. |
| Second reported harness | `bash` | Reported apart |
| Local runtime | `docker` | Isolated scoring needs a container |
| Published eval runtime | `prime` | Remote sandbox |
| Scoring | `isolated` | Solver dies; grader runs clean |
| `temperature` | `1.0` | Reported evals pin this. Hosted CLI flag `-T`. |
| `top_p` | `0.95` | Reported evals pin this in TOML or `-S` |
| `max_completion_tokens` | `1024` | Same limit as `max_tokens`. Hosted CLI flag `-t`. |
| `group_size` | `8` | `-r 8` on reported evals |
| Smoke | `-n 3 -r 1` | Not a reported number |
| Full eval bar | `>500` rollouts | prime-envs evaluation skill |
| Local eval concurrency | `-c 4` | Sandboxed default for this package |

`uv run eval` default model is `deepseek/deepseek-v4.1-flash`.  
`prime eval run --hosted` default model is `openai/gpt-4.1-mini`, default `-n 5`, default `-r 3`. Every hosted command pins `-m`, `-n`, and `-r`.

## Commands

`uv run eval` runs from a prime-rl checkout with this package installed. The Prime CLI alone provides hosted `prime eval run --hosted`. Local `uv run eval` needs the prime-rl checkout.

```bash
# Validate. Gold stages labels inside Task.validate.
uv run vf-validate buy-side-intake --runtime.type docker -n 1 --only-setup
uv run vf-validate buy-side-intake --runtime.type docker -n 1 --only-gold
uv run vf-validate buy-side-intake --runtime.type docker -n 1 --only-noop

# One real rollout. Proves solver-to-grader transfer.
uv run vf-run buy-side-intake -n 1 -r 1 -v \
  --env.agent.harness.id null \
  --env.agent.runtime.type docker

# Smoke. Not a reported number.
uv run eval buy-side-intake -n 3 -r 1 -c 4 --run.name smoke --log.level debug \
  --env.agent.harness.id null \
  --env.agent.runtime.type docker \
  --sampling.temperature 1.0 \
  --sampling.max-tokens 1024

# Reported local baseline. top_p lives in the TOML.
uv run eval @ configs/eval.baseline.toml --run.name baseline-cheap
uv run eval @ configs/eval.heldout.toml --run.name heldout-cheap

# Hub
prime env push
prime env install dstape/buy-side-intake@0.1.0

# Volume for SFT
prime volumes create buy-side-intake --size 50Gi
prime volumes put buy-side-intake ./sft datasets/buy-side-intake-sft

# Hosted eval. -n -1 means all examples.
prime eval run dstape/buy-side-intake@0.1.0 --hosted \
  -m deepseek/deepseek-v4.1-flash -n -1 -r 8 \
  -T 1.0 -t 1024 -S '{"top_p": 0.95}' --follow
prime eval run dstape/buy-side-intake@0.1.0 --hosted \
  -m qwen/qwen3.5-9b -n -1 -r 8 \
  -T 1.0 -t 1024 -S '{"top_p": 0.95}' --follow

# Train and deploy
prime train validate configs/sft.toml
prime train configs/sft.toml --volume buy-side-intake
prime train checkpoints <run-id> --status READY
prime train deploy <run-id> --step <ready-step> --wait
prime inference deploy-checkpoint <run-id> --step <ready-step> --wait
```

Gold calls the staging helper inside `Task.validate`. One `vf-run` proves artifact transfer.

Reported eval TOML shape, written at Stage 8 and Stage 9:

```toml
model = "deepseek/deepseek-v4.1-flash"
group_size = 8

[sampling]
temperature = 1.0
top_p = 0.95
max_completion_tokens = 1024

[env.taskset]
id = "buy-side-intake"
split = "train"

[env.agent.harness]
id = "null"

[env.agent.runtime]
type = "prime"

[env.agent.scoring]
mode = "isolated"
```

The second baseline arm swaps `model` to `qwen/qwen3.5-9b`. Held-out swaps `split` to `heldout`. The bash arm swaps harness id to `bash` and is reported apart.

## Spend gate

Every paid Prime command runs on the personal workspace. Before dispatch: `prime config view` shows Personal Account, and `prime wallet` shows a spendable personal balance.

| Rule | Value |
|---|---|
| Workspace | Personal. Hub slug `dstape/buy-side-intake`. |
| CLI context | `prime switch personal` if a team context is active |
| Paid work starts | After gold and noop pass |
| Smoke | 3 tasks, not a reported number |
| SFT | 1 GPU |
| Checkpoint endpoint | Deleted after held-out |
| RL | Only if the 10–80% gate is true |
| Wallet floor | Recheck `prime wallet` before each paid stage. Stop and report if the planned run would leave the personal wallet unable to finish held-out. |

Team `onenineio` is the wrong billing context for this pin. The DigitalOcean droplet is a CPU host for other work. It is not a Prime sandbox, Hub eval, or SFT GPU.

## SPEC corrections

| # | Live fact | Source |
|---|---|---|
| 1 | `vf-validate` skips harness network restrictions, artifact transfer, and `stage_verifier`. Gold stages labels inside `Task.validate`. | `docs/sources/verifiers-debugging.md` |
| 2 | Hosted SFT: no traces for online-eval rollouts yet. Reported held-out is a separate post-deploy eval. | `docs/sources/hosted-sft.md` |
| 3 | Hub `primeintellect/alphabet-sort` is legacy and incompatible with the current hosted runtime. This package is v1 only. | `docs/sources/hosted-end-to-end-run.md` |
| 4 | Create-and-upload docs still describe v0 `load_environment` / `vf-eval` and mark it deprecated. | `docs/sources/hub-create-and-upload.md` |
| 5 | Hosted eval TOML on some pages still shows v0 `env_id`. Training and `uv run eval` use `env.taskset.id`. | `docs/sources/prime-rl-eval.md`, `docs/sources/hosted-rl.md`, `docs/sources/evaluating-environments.md` |
| 6 | Docs CLI is `vf-validate`. Use `uv run vf-validate`. | `docs/sources/verifiers-debugging.md` |
| 7 | SPEC trainable base `Qwen/Qwen3-4B-Instruct-2507` and walkthrough `Qwen/Qwen3.5-2B` are absent from Prime Inference on 2026-12-30. Pin `qwen/qwen3.5-9b`. Cheap arm `deepseek/deepseek-v4.1-flash` is present. | `docs/sources/prime-inference-models-2026-12-30.json` |
| 8 | Checkpoint deploy requires Prime CLI `>=0.21.0` and an explicit `--step`. | `docs/sources/checkpoint-deployments.md` |

New on this read:

| # | Live fact | Source |
|---|---|---|
| 9 | Hosted SFT dispatch is `prime train <config> --volume <name>`. | `docs/sources/hosted-sft.md`, `prime train --help` |
| 10 | `mode` requires Prime CLI `>=0.20.1`. This machine has 0.38.0. | `docs/sources/hosted-sft.md` |
| 11 | End-to-end band remains roughly 10–80% baseline reward. | `docs/sources/hosted-end-to-end-run.md` |
| 12 | Evaluating Environments still walks through v0 `vf-eval`, `env_id`, and `prime eval push`. v1 local eval is `uv run eval`. v1 hosted eval is `prime eval run --hosted`. | `docs/sources/evaluating-environments.md` |
| 13 | Hosted eval `env_args` are still described as passed to `load_environment()`. This package uses the v1 taskset split field. | `docs/sources/hosted-evaluations.md` |
| 14 | Omitted harness id falls back to `bash`. First baseline pins `null`. | `docs/sources/prime-envs-evaluation-skill.md` |
| 15 | `prime eval run --hosted` defaults to `openai/gpt-4.1-mini`, `-n 5`, `-r 3`. Every hosted command pins model, examples, and rollouts. | `docs/sources/evaluating-environments.md`, `prime eval run --help` |
| 16 | Evaluating Environments still lists `Qwen/Qwen3-4B-Instruct-2507` as a self-hosted vLLM example. Prime Inference availability is the listing in `prime-inference-models-2026-12-30.json`. | `docs/sources/evaluating-environments.md` |
| 17 | prime-rl eval TOML example uses `max_completion_tokens = 2048`. Hosted RL walkthrough uses `512`. This pin uses `1024`. | `docs/sources/prime-rl-eval.md`, `docs/sources/hosted-rl.md` |
| 18 | `max_tokens` and `max_completion_tokens` name the same limit. Resolved sampling is recorded on each trace. | `docs/sources/prime-rl-configuration.md` |

## Sources

| File | URL |
|---|---|
| `docs/sources/role-forward-deployed-rl.md` | https://www.primeintellect.ai/careers/af2f419f-6596-4805-8e83-9cee5016aa1a |
| `docs/sources/docs-llms.txt` | https://docs.primeintellect.ai/llms.txt |
| `docs/sources/verifiers-building-environments.md` | https://docs.primeintellect.ai/verifiers/building-environments.md |
| `docs/sources/verifiers-debugging.md` | https://docs.primeintellect.ai/verifiers/debugging.md |
| `docs/sources/verifiers-getting-started.md` | https://docs.primeintellect.ai/verifiers/getting_started.md |
| `docs/sources/prime-rl-eval.md` | https://docs.primeintellect.ai/prime-rl/eval.md |
| `docs/sources/prime-rl-configuration.md` | https://docs.primeintellect.ai/prime-rl/configuration.md |
| `docs/sources/hosted-sft.md` | https://docs.primeintellect.ai/hosted-training/hosted-sft.md |
| `docs/sources/hosted-rl.md` | https://docs.primeintellect.ai/hosted-training/hosted-rl.md |
| `docs/sources/hosted-training-models.md` | https://docs.primeintellect.ai/hosted-training/models.md |
| `docs/sources/hosted-end-to-end-run.md` | https://docs.primeintellect.ai/hosted-training/end-to-end-run.md |
| `docs/sources/checkpoint-deployments.md` | https://docs.primeintellect.ai/inference/checkpoint-deployments.md |
| `docs/sources/hub-create-and-upload.md` | https://docs.primeintellect.ai/tutorials-environments/create.md |
| `docs/sources/hub-install.md` | https://docs.primeintellect.ai/tutorials-environments/install.md |
| `docs/sources/evaluating-environments.md` | https://docs.primeintellect.ai/tutorials-environments/evaluating.md |
| `docs/sources/hosted-evaluations.md` | https://docs.primeintellect.ai/tutorials-environments/hosted-evaluations.md |
| `docs/sources/hosted-volumes.md` | https://docs.primeintellect.ai/hosted-training/volumes.md |
| `docs/sources/prime-envs-evaluation-skill.md` | https://github.com/PrimeIntellect-ai/prime-envs/blob/main/skills/evaluation/SKILL.md |
| `docs/sources/prime-inference-models-2026-12-30.json` | `prime inference models` on 2026-12-30 |
