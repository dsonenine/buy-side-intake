Source: https://docs.primeintellect.ai/hosted-training/hosted-rl.md
Read date: 2026-12-30
Fetch: live curl on the build day

---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://docs.primeintellect.ai/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://docs.primeintellect.ai/llms.txt
> Use this file to discover all available pages before exploring further.

# Hosted RL (Beta)

> On-demand full-parameter RL training on dedicated clusters

Hosted Training updates every parameter of the model. Your run gets its own trainer, inference, and orchestrator pods, sized by the `[deployment]` section in your config. See [How many GPUs a run uses](#how-many-gpus-a-run-uses).

Runs dispatch **on-demand** — no reserved cluster required — and are [billed per GPU-hour](https://docs.primeintellect.ai/hosted-training/billing.md) for as long as the pods are running.

## Before you start

When the run starts, the cluster fetches the model through its Hugging Face mirror. The fetch adds billable time. Both RL and Hosted SFT support `/volume/...` model paths with `--volume`; see [Volume-hosted models](https://docs.primeintellect.ai/hosted-training/volume-models.md).

To see every GPU type you can dispatch on, with its current `$/GPU-hr` and availability for on-demand capacity:

```bash theme={null}
prime train gpus
```

Dispatch is admitted against your wallet, so you also need on-demand enabled, a spendable balance, and a run that fits your per-run GPU cap — see [Billing](https://docs.primeintellect.ai/hosted-training/billing.md).

Two platform limits apply by default:

| Limit | Default |
| - | - |
| GPUs per run (trainer + inference, counted from `[deployment]`) | 64, or your per-run GPU cap if lower |
| Queued runs per user | 10 |

Reach out if your campaign needs more than that.

## Config

Hosted Training runs use the native [prime-rl](https://github.com/PrimeIntellect-ai/prime-rl) config schema unchanged, with no platform-specific fields. Size the run with a `[deployment]` section (see [How many GPUs a run uses](#how-many-gpus-a-run-uses)).

Set prime-rl's top-level `mode` to name the run kind: `mode = "rl"` here, `mode = "sft"` for [Hosted SFT](https://docs.primeintellect.ai/hosted-training/hosted-sft.md). `prime train` reads it to pick the run kind. A config without `mode` still runs: the CLI infers the kind from the config's blocks and prints a warning to add `mode`; that fallback will be removed. `mode` needs CLI v0.20.1 or newer.

Minimal single-node example (1 trainer GPU + 1 inference GPU):

```toml theme={null}
mode = "rl"
name = "reverse-text-hosted"
max_steps = 100
seq_len = 2048

[model]
name = "PrimeIntellect/Qwen3-0.6B-Reverse-Text-SFT"

[deployment]
num_train_gpus = 1
num_infer_gpus = 1

[trainer.optim]
lr = 3e-6

[orchestrator]
batch_size = 64

[orchestrator.train]
group_size = 8

[orchestrator.train.sampling]
max_completion_tokens = 512

[[orchestrator.train.source]]
name = "reverse-text"

[orchestrator.train.source.env.taskset]
id = "reverse-text"

[orchestrator.train.source.env.agent.harness]
id = "null"

[orchestrator.train.source.env.agent.runtime]
type = "subprocess"

# This fine-tune's name misses the renderer map's exact match, so select explicitly.
[orchestrator.renderer]
name = "prime-qwen3"

[inference]
```

Multi-node example (2 train nodes + 2 inference nodes, each a full 8-GPU node, 32 GPUs in total):

```toml theme={null}
mode = "rl"
name = "qwen30b-math"
seq_len = 32768

[model]
name = "Qwen/Qwen3-30B-A3B-Thinking-2507"

[deployment]
type = "multi_node"                # required — `single_node` is the default variant
num_train_nodes = 2
num_infer_nodes = 2                # per inference replica; set it explicitly

[trainer.model]
attn = "flash_attention_3"
ep = 8                             # expert parallel (MoE)

[trainer.optim]
type = "adamw"
lr = 1e-6

[orchestrator]
batch_size = 512
max_off_policy_steps = 8

[orchestrator.concurrency]
max_inflight = 1024                # ceiling on in-flight episodes

[orchestrator.train.sampling]
max_completion_tokens = 32768

[[orchestrator.train.source]]
name = "math"

[orchestrator.train.source.env.taskset]
id = "i3_math"

[orchestrator.train.source.env.agent.harness]
id = "null"

[orchestrator.train.source.env.agent.runtime]
type = "subprocess"

[inference.vllm]
tensor_parallel_size = 8           # tensor parallel inside each inference replica
```

> [!NOTE]
>
> Training and eval environments are arrays of `source` tables, each carrying a nested `env` block (`env.taskset`, `env.agent.harness`, `env.agent.runtime`). The older flat `[[orchestrator.train.env]]` shape with an `id` field was removed from prime-rl, and a config that uses it fails the run. See [Environments](https://docs.primeintellect.ai/prime-rl/configuration.md#environments) for the current shape.

> [!TIP]
>
> Multi-node runs broadcast weights over NCCL by default and auto-discover the cluster's RDMA devices — no extra config needed.

See the [prime-rl docs](https://docs.primeintellect.ai/prime-rl/configuration.md) and [config examples](https://github.com/PrimeIntellect-ai/prime-rl/tree/main/configs) for the full schema.

### How many GPUs a run uses

Your config is sent to the cluster as is. The number of GPUs the run uses, and is [billed](https://docs.primeintellect.ai/hosted-training/billing.md) for, comes from its `[deployment]` section: the same section prime-rl reads when you run it locally or on SLURM. `--gpu-type` picks the GPU type, not the count.

`single_node` is the default, and applies when the config has no `[deployment]` section. The run uses one node:

* Trainer: `num_train_gpus` (default 1).
* Inference: `num_infer_gpus`. It defaults to 1 for RL and to 0 for SFT and pretraining.

`num_train_gpus + num_infer_gpus` must fit in `gpus_per_node` (default 8). A config with no `[deployment]` uses 2 GPUs for RL, and 1 GPU for SFT or pretraining.

```toml theme={null}
[deployment]
num_train_gpus = 4
num_infer_gpus = 4    # 8 GPUs
```

`multi_node` uses whole nodes of `gpus_per_node` GPUs (default 8):

* Trainer: `num_train_nodes` × `gpus_per_node`.
* Inference: `num_infer_nodes` (default 0) × `num_infer_replicas` (default 1) × `gpus_per_node`.

```toml theme={null}
[deployment]
type = "multi_node"
num_train_nodes = 2
num_infer_nodes = 1
num_infer_replicas = 2    # 2×8 trainer + 1×2×8 inference = 32 GPUs
```

The count is a plain sum of these fields, with these defaults. Nothing else in the config changes it.

> [!NOTE]
>
> [SFT](https://docs.primeintellect.ai/hosted-training/hosted-sft.md) and [pretraining](https://docs.primeintellect.ai/hosted-training/hosted-pretrain.md) count no inference GPUs unless the config sets `num_infer_gpus`, which online evals with `[inference]` need. A `multi_node` RL config should set `num_infer_nodes` explicitly, because the default is 0.
>
> ```toml theme={null}
> [deployment]
> type = "multi_node"
> num_train_nodes = 1
> num_infer_nodes = 1    # RL: 1×8 trainer + 1×8 inference = 16 GPUs
> ```

The cluster checks that prime-rl lays the run out on exactly that many GPUs. If it doesn't, the run fails before any pod starts, with a message that says how to fix `[deployment]`, and nothing is billed. Fix `[deployment]` and submit again.

### Environments Hub environments

To train on an environment from the [Environments Hub](https://docs.primeintellect.ai/tutorials-environments/install.md), set `env.taskset.id` to its `owner/name` slug. Private environments use the same field:

```toml theme={null}
[[orchestrator.train.source]]
name = "my-env"

[orchestrator.train.source.env.taskset]
id = "my-team/my-env@0.1.3"        # or "my-team/my-env" for the latest version

[orchestrator.train.source.env.agent.harness]
id = "null"

[orchestrator.train.source.env.agent.runtime]
type = "subprocess"

[[orchestrator.eval.source]]
name = "my-env-eval"
env.taskset.id = "my-team/my-env@0.1.3"
env.agent.harness.id = "null"
env.agent.runtime.type = "subprocess"
```

Any `id` in an `env` block that contains a `/` is treated as a Hub ID. Each pod installs it with `prime env install` before it starts. Bare IDs like `reverse-text` keep the copy that ships in the training image.

Private environments are pulled with the run's own credentials, so the account the run belongs to needs access:

* **Your own environment**: dispatch with no team selected.
* **A team's environment**: select that team before you dispatch (`prime config set-team-id <team-id>`). The run is created under the team in your CLI config.
* **Someone else's**: ask the owner to add you as a [collaborator](https://docs.primeintellect.ai/tutorials-environments/manage-collaborators.md).

To confirm your current account can see it, run `prime env info my-team/my-env` before you dispatch. Pin a version with `@<version>` so a later push to the Hub doesn't change what your runs train on. If the environment needs API keys, [link them as Hub secrets](https://docs.primeintellect.ai/tutorials-environments/secrets.md) or pass them with `-e` (see [Launching a run](#launching-a-run)).

## Launching a run

Every RL config dispatches as a Hosted Training run, with no flag needed. A `[deployment]` section sizes the run; without one, prime-rl's own defaults apply, same as a local run (see [How many GPUs a run uses](#how-many-gpus-a-run-uses)):

```bash theme={null}
prime train configs/rl.toml
```

On dispatch you get a run ID and a dashboard link:

```
Dispatched hosted run wn2cjdrzdo6bmfqajoeuu30p

Monitor run at:
  https://app.primeintellect.ai/dashboard/training/wn2cjdrzdo6bmfqajoeuu30p
```

Pass credentials with `-e / --env-var` or `--env-file`:

```bash theme={null}
prime train configs/rl.toml -e WANDB_API_KEY -e HF_TOKEN -e OPENAI_API_KEY
```

`-e KEY` reads the value from your shell, `-e KEY=VALUE` sets it inline, and `--env-file path/to/.env` loads a whole file.

Every key you pass is written to a per-run secret and projected onto the trainer, inference, orchestrator, and env-server pods, so an environment that needs a third-party API key can read it straight from the process environment. `WANDB_API_KEY` and `HF_TOKEN` are recognized and routed to their own fields.

A few constraints on the secret map:

| Constraint | Value |
| - | - |
| Entries per run | 32 |
| Name | POSIX env-var name, ≤ 128 chars |
| Value | ≤ 32 KB |
| Total | ≤ 256 KB |

> [!NOTE]
>
> `WANDB_API_KEY` is required for the `[wandb]` block to take effect — without it the block is stripped and the run trains without W\&B logging.

Two dispatch-level knobs control the dispatch. Both accept a CLI flag or a top-level TOML key, and the flag wins:

| Knob | Flag | TOML | Default |
| - | - | - | - |
| prime-rl image build | `--image-tag v0.5.1` | `image_tag = "v0.5.1"` | `main` |
| GPU type to dispatch on | `--gpu-type H200_141GB` | `gpu_type = "H200_141GB"` | auto-pick |

### Checkpoint settings

Checkpointing is **off by default**. To keep model weights, add a `[ckpt]` block. Checkpoints are saved and managed automatically, and appear in `prime train checkpoints <run-id>` as soon as each step is ready. Attach a [volume](https://docs.primeintellect.ai/hosted-training/volumes.md) only when your run brings its own datasets, custom models, or other files.

An empty `[ckpt]` block saves the final checkpoint; set `interval` to save during training too:

```toml theme={null}
max_steps = 100

[ckpt]
interval = 50       # save a checkpoint every 50 steps
keep_last = 2       # keep the 2 newest checkpoints
```

| Setting | What it does |
| - | - |
| `interval` | How often the run saves a checkpoint. The final checkpoint is also saved. |
| `keep_last` | How many recent checkpoints to keep. |
| `keep_interval` | Preserve checkpoints at multiples of this step in addition to the recent ones. |

If you set only `keep_interval`, the final checkpoint can be pruned when its step is not a multiple of that interval. Set `keep_last` to at least `1` to keep the final checkpoint too. Neither `keep_interval` nor `keep_last` is required.

Hosted runs currently do not save the resolved config needed for [checkpoint conversion](https://docs.primeintellect.ai/hosted-training/end-to-end-run.md#export-to-hf-format).

## Run lifecycle

A dispatched run moves through:

```
QUEUED → PENDING → CREATING → PULLING_IMAGE → RUNNING → COMPLETED / FAILED / STOPPED
```

* **QUEUED** — no cluster has GPU headroom yet. The run is admitted and promoted automatically as capacity frees; you don't need to resubmit.
* **PULLING\_IMAGE** — pods are scheduled and pulling the prime-rl image. This is multiple GB and can take many minutes on a cold node. It's expected, not a stall.

Submission doesn't wait for the cluster to check your config. It refuses only what it can read from the TOML, such as a run over your per-run GPU cap. The cluster checks the rest after the run is created: a bad schema, or a GPU count that doesn't match `[deployment]`, fails the run with a reason before any pod starts and before anything bills.

To run the cluster's check without starting a run, validate the config first:

```bash theme={null}
prime train validate configs/rl.toml
```

Stop a run early to release the cluster:

```bash theme={null}
prime train stop <run-id>
```

To release the cluster but continue from the current step later, [pause](https://docs.primeintellect.ai/hosted-training/pause-resume.md) the run instead.

> [!WARNING]
>
> When a run reaches a terminal state, its cluster resources are torn down automatically. Orchestrator logs are captured to the run record first, but trainer, inference, and env-server pod logs go away with the pods — pull anything you need while the run is live. Metrics, samples, distributions, and progress are persisted and stay available in the dashboard. Trace uploads have separate [pricing and workspace controls](https://docs.primeintellect.ai/traces/pricing-and-settings.md); see [Managing traces](https://docs.primeintellect.ai/traces/managing-traces.md) for viewing, downloading, and deleting them. Older legacy samples are subject to the [November 6 storage retirement](https://docs.primeintellect.ai/traces/legacy-storage.md).

## Monitoring

A Hosted Training run has several distinct components. Pick which one to read with `-c / --component`:

```bash theme={null}
prime train logs <run-id>                  # orchestrator (default)
prime train logs <run-id> -c trainer       # trainer (FSDP / torchrun)
prime train logs <run-id> -c inference     # vLLM inference server
prime train logs <run-id> --env <env-name> # env-server for a specific env
```

List the orchestrator and env-server components for a run:

```bash theme={null}
prime train components <run-id>
```

Follow and filter with `-f`, `--search`, `--regex`, `--level`, and `--since`. See [Monitoring](https://docs.primeintellect.ai/hosted-training/end-to-end-run.md#step-6-monitor-the-run) for details.

The dashboard shows reward curves, rubric scores, and individual rollouts at `https://app.primeintellect.ai/dashboard/training/<run-id>`.

> [card] [End-to-End Run](https://docs.primeintellect.ai/hosted-training/end-to-end-run.md)
>
> Step-by-step walkthrough of a complete run, from baseline eval to results.

> [card] [prime-rl Configuration](https://docs.primeintellect.ai/prime-rl/configuration.md)
>
> Full reference for the underlying training framework config schema.
