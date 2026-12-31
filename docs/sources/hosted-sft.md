Source: https://docs.primeintellect.ai/hosted-training/hosted-sft.md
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

# Hosted SFT (Beta)

> Supervised fine-tuning on Hosted Training: volumes, dataset uploads, and prime train dispatch

> [!NOTE]
>
> Hosted SFT is in **beta**.

Run `prime-rl` supervised fine-tuning on Prime's hosted GPU clusters: create a volume, upload your dataset to it, dispatch. No `kubectl`, no cluster credentials — the trainer reads the dataset from the volume.

This walkthrough fine-tunes a small Qwen3 model to reverse text ([`reverse-text`](https://github.com/PrimeIntellect-ai/prime-rl/tree/main/examples/basic/reverse-text)) on one GPU. For SFT on your own infrastructure, see [Training](https://docs.primeintellect.ai/prime-rl/training.md).

## Prerequisites

```bash theme={null}
uv tool install prime
prime login
```

**Requires `prime` CLI v0.9.0 or later.**

* A Prime account with hosted training access — Prime-side enablement; the platform deployment needs the hosted SFT path switched on.

* A base model the run can boot from: a **Hugging Face model ID** (see [Models](https://docs.primeintellect.ai/hosted-training/models.md)), or **weights already on the volume itself** via a `/volume/...` `[model].name` path ([Volume-hosted models](https://docs.primeintellect.ai/hosted-training/volume-models.md)).

* A Hugging Face dataset you can download with `hf download` — with `prompt`/`completion` or `messages` columns ([Training § Dataset Format](https://docs.primeintellect.ai/prime-rl/training.md#dataset-format)).

## 1. Create a volume

```bash theme={null}
prime volumes create research --size 100Gi
```

> [!NOTE]
>
> Size the volume for your datasets and any custom models you store on it. Checkpoints are managed separately and do not use volume space. See [Choose a size](https://docs.primeintellect.ai/hosted-training/volumes.md#choose-a-size). Grow it with `prime volumes expand <name> --size <size>`.

## 2. Put the dataset on the volume

Download the dataset to your machine, then upload it to the volume. This works on on-demand capacity and needs no SSH key (run `hf auth login` first for private datasets):

```bash theme={null}
hf download willcb/R1-reverse-wikipedia-paragraphs-v1-1000 \
  --repo-type dataset \
  --local-dir ./reverse-text
rm -rf ./reverse-text/.cache   # download metadata, not dataset files
prime volumes put research ./reverse-text datasets/
```

`put` creates `datasets/reverse-text` on the volume: paths start at the volume root, and a trailing `/` means "into this folder". Check it landed with `prime volumes ls research datasets/reverse-text`. Uploads go straight to cloud storage; see [Upload data](https://docs.primeintellect.ai/hosted-training/volumes.md#upload-data).

The trainer sees the volume at `/volume`. In the config, a source's `dataset` accepts either form: a path relative to the volume (`datasets/reverse-text`) or the absolute mount path (`/volume/datasets/reverse-text`) — the platform resolves both to the same location.

> [accordion] Team-owned cluster: download on the cluster over SSH instead
>
> If your team owns a cluster, you can open a shell on the volume and download there, on the cluster's network instead of your laptop's. On-demand capacity doesn't include SSH. Shells need [a cluster your team owns](https://docs.primeintellect.ai/hosted-training/volumes.md#what-you-can-do-with-and-without-a-team-owned-cluster) and your [primary SSH key](https://docs.primeintellect.ai/hosted-training/volumes.md#set-up-your-ssh-key):
>
> ```bash theme={null}
> prime volumes ssh research --read-write
> ```
>
> Inside the session:
>
> ```bash theme={null}
> hf download willcb/R1-reverse-wikipedia-paragraphs-v1-1000 \
>   --repo-type dataset \
>   --local-dir /volume/datasets/reverse-text
> rm -rf /volume/datasets/reverse-text/.cache
> exit
> ```
>
> Back in your local terminal, stop the session using the ID printed when it opened, and wait for its final sync before dispatching. Exiting SSH alone leaves the read-write session open and blocks the training run.
>
> ```bash theme={null}
> prime volumes stop research <session-id>
> ```

## 3. Write the config

Save this as `sft.toml`. `mode = "sft"` tells `prime train` to run it as SFT, and the `[[data.source]]` table's `dataset` points at the dataset on the volume (relative to the volume root; absolute `/volume/...` paths work too):

```toml theme={null}
mode = "sft"
max_steps = 10

[ckpt]               # save a checkpoint at step 10
interval = 10
keep_last = 1

[model]
name = "PrimeIntellect/Qwen3-0.6B-Reverse-Text-SFT"  # a Hugging Face model ID or a /volume/... path

[data]
seq_len = 2048
batch_size = 8

[[data.source]]
name = "reverse-text"              # labels the source's metrics; no slashes
dataset = "datasets/reverse-text"  # volume-relative; the platform resolves it to /volume/datasets/reverse-text

[optim]
lr = 2e-5

[deployment]
type = "single_node"
num_train_gpus = 1
gpus_per_node = 1

[renderer]
name = "prime-qwen3"  # must match the model family
```

> [!NOTE]
>
> `output_dir` is injected by the platform, so omit it. The walkthrough model is a debug sibling already fine-tuned on this dataset, so treat the loss curve as a smoke test of the hosted path.
>
> This walkthrough is trainer-only. To score checkpoints against an environment while the run trains, see [Online evals](#online-evals) below.

Instead of a Hugging Face model ID, you can initialize a fresh run at step 0 from a previous run's `READY` checkpoint with `--init-from <runId> --init-step <step>`, or resume full training state with `--resume-from <runId> [--resume-step <step>]`. For private or externally exported HF-format weights on a volume, point `[model].name` at `/volume/...` and pass `--volume`. See [Volume-hosted models](https://docs.primeintellect.ai/hosted-training/volume-models.md#continue-from-a-previous-runs-checkpoint).

## 4. Dispatch

```bash theme={null}
prime train sft.toml --volume research
```

```text theme={null}
Creating Hosted Training run...
Dispatched hosted run kqeggj5dl7k85bc0mk1i4y5i

Monitor run at:
  https://app.primeintellect.ai/dashboard/training/kqeggj5dl7k85bc0mk1i4y5i
```

Use **the run ID your dispatch printed** (`<runId>`) below. The run moves `PENDING` → `CREATING` → `RUNNING` → `COMPLETED` — expect roughly three minutes on one H200 for this walkthrough.

## 5. Watch it run

```bash theme={null}
prime train get <runId>
prime train metrics <runId>   # the loss series the dashboard renders
prime train logs <runId>      # the live trainer log
```

```text theme={null}
Run kqeggj5dl7k85bc0mk1i4y5i

  Status: COMPLETED
  Model: PrimeIntellect/Qwen3-0.6B-Reverse-Text-SFT
  Max Steps: 10
  Created: 2026-09-28 20:33
  Started: 2026-09-28 20:34
  Completed: 2026-09-28 20:37
```

```text theme={null}
step: [1, 2, 3, 4, 5, 6, 7, 8, 9]
loss/mean:       [1.108, 1.1788, 0.9996, 0.9468, 1.1179, 1.044, 1.0353, 1.0038, 0.9944]
loss/perplexity: [3.028, 3.251, 2.717, 2.577, 3.058, 2.841, 2.816, 2.729, 2.703]
```

```text theme={null}
20:35:38 [INFO] Initializing scheduler with 10 steps (type='constant')
Generating train split: 100%|████████████████████| 1000/1000 [00:00<00:00, 23213.48
examples/s]
20:35:47 [SUCCESS] Step 1 |    8.5s | Loss 1.1080 | Grad. Norm 12.9495 | LR
2.00e-05 | Throughput 0 tokens/s | MFU 0.0% | Peak Mem. 10.7/139.8 GiB (7.7%)
20:35:52 [SUCCESS] Step 3 |    2.4s | Loss 0.9996 | Grad. Norm 7.4464 | LR
2.00e-05 | Throughput 6704 tokens/s | MFU 2.9% | Peak Mem. 10.7/139.8 GiB (7.7%)
```

Ten steps on a 0.6B model with a constant LR will not descend cleanly: the point is a visible, NaN-free curve. Occasionally the last metrics row lands during teardown; terminal status and the trainer's final log lines are the success signal. Teardown is automatic. The `datasets/` folder stays on the volume, and the step-10 checkpoint is available as soon as it finishes saving:

```bash theme={null}
prime train checkpoints <runId> --status READY
```

From there, deploy the checkpoint directly (`prime train deploy <runId> --step 10 --wait`), start a new run from it (`--init-from <runId> --init-step 10`), or download it from the run's **Checkpoints** tab in the dashboard.

(Usage accounting shows `0 tokens / $0.00` for SFT — a reporting quirk, not free usage.)

## Online evals

Add an `[eval]` block to score checkpoints against an environment while the run trains. The platform then runs an inference server alongside the trainer, which broadcasts its weights to it at each eval interval, plus one env server per eval source:

```toml theme={null}
[eval]
interval = 5          # evaluate every 5 trainer steps

[[eval.source]]
name = "reverse-text"
env = { taskset = { id = "primeintellect/reverse-text" } }

[inference]
[inference.vllm]
tensor_parallel_size = 1
```

Sizing: inference GPUs come out of the same allocation as the trainer, so `num_train_gpus + num_infer_gpus` must fit `gpus_per_node` on a single node. On `multi_node`, set `num_infer_nodes` to at least 1 and add an `[inference.router]` block.

The run uses, and is billed for, `num_train_gpus + num_infer_gpus` GPUs on `single_node`, or `(num_train_nodes + num_infer_nodes) × gpus_per_node` on `multi_node`. SFT counts no inference GPUs unless the config sets `num_infer_gpus` (default 0), so online evals with `[inference]` must set it, and a trainer-only run needs nothing. See [How many GPUs a run uses](https://docs.primeintellect.ai/hosted-training/hosted-rl.md#how-many-gpus-a-run-uses).

```toml theme={null}
[deployment]
type = "single_node"
num_train_gpus = 4
num_infer_gpus = 4    # required for online evals; 8 GPUs in total
gpus_per_node = 8
```

Eval metrics land on the run's dashboard next to the loss curve, and each component gets its own log tab (`prime train logs <runId> --component inference`). The run stays `RUNNING` until the evals triggered by the final checkpoint have drained, so expect it to outlast the last trainer step.

> [!NOTE]
>
> An online-evals config the cluster can't run fails the run with the cluster's config error, before any pod starts. Weight transport defaults to NCCL when `[inference]` is set, and to filesystem for LoRA runs. Traces are not yet wired for SFT eval rollouts.

## Troubleshooting

> [accordion] Online evals config rejected
>
> Submission doesn't check `[eval]` or `[inference]`. The cluster checks them when it resolves the config, and an invalid combination fails the run with the cluster's config error, before any pod starts. Nothing is billed. Fix the config the error names, or remove the `[eval]` and `[inference]` blocks to run trainer-only SFT. To check first, run `prime train validate sft.toml`.

> [accordion] \[inference] without \[eval]
>
> The inference pool exists only to serve online-eval rollouts, so it needs an `[eval]` block to go with it.
>
> ```text theme={null}
> Error: [inference] is only used for online evals — add an [eval] block or
> remove it.
> ```

> [accordion] No typed renderer registered for the model
>
> SFT renders each sample with a renderer picked from the model name. A fine-tune or renamed checkpoint, such as `PrimeIntellect/Qwen3-0.6B-Reverse-Text-SFT`, or a `/volume/...` path, has no exact match, so validation fails. Set the renderer for the model family explicitly, as the walkthrough config does:
>
> ```toml theme={null}
> [renderer]
> name = "prime-qwen3"
> ```
>
> ```text theme={null}
> Error: Config validation failed: SFT requires a typed renderer with
> sampled-token and content attribution, but no typed renderer is registered
> for 'PrimeIntellect/Qwen3-0.6B-Reverse-Text-SFT'.
> ```

> [accordion] Dataset path rejected
>
> Submission doesn't check dataset paths. The cluster checks each `[[data.source]]` dataset when it resolves the config, and a bad one fails the run before any pod starts, with an error that names the field. Nothing is billed.
>
> With `--volume`, every dataset is read as a path on the volume, such as `datasets/<name>` or `/volume/datasets/<name>`. URLs and absolute paths outside `/volume` are rejected, so download a remote dataset and upload it to the volume first (step 2). Without `--volume`, a dataset must be a Hugging Face Hub ID (`owner/name`). `[data.fake]` needs neither (synthetic data, connectivity smoke test).
>
> ```text theme={null}
> data.source[0].dataset: "https://example.com/data" must be a clean path on the volume (/volume/...)
> ```

> [accordion] data.name: Extra inputs are not permitted
>
> The config uses the old `[data]` shape. prime-rl v0.11 replaced `data.name` and `data.type` with `[[data.source]]` tables, so move the dataset into one:
>
> ```toml theme={null}
> [[data.source]]
> name = "reverse-text"
> dataset = "datasets/reverse-text"
> ```
>
> Drop `type = "sft"`, and replace `type = "fake"` with a `[data.fake]` table. `splits = [...]` becomes a `split = "..."` on each source.

> [accordion] Dataset missing on the volume
>
> The trainer reads each source's `dataset` from the volume mount — a path that is empty or missing fails at startup. Re-run step 2 and check the name matches with `prime volumes ls research datasets/`: the folder `put` creates at `datasets/<name>` is exactly what `dataset` points at (relative paths resolve under `/volume`, so `datasets/<name>` and `/volume/datasets/<name>` are the same location).

> [accordion] Volume ran out of space during upload
>
> `put` fails when the dataset is larger than the volume. Grow the volume and upload again:
>
> ```bash theme={null}
> prime volumes expand research --size <larger-size>
> prime volumes put research ./reverse-text datasets/
> ```

## Limitations

* **Requires CLI v0.20.1+ for `mode`** — older versions send `mode` inside the config, and prime-rl images that predate the field reject it. Without `mode`, CLI v0.9.0+ infers SFT from the `[data]` block.
* **SFT-shaped datasets** — `prompt`/`completion` or `messages` columns.
* **Models** from Hugging Face (see [Models](https://docs.primeintellect.ai/hosted-training/models.md)), or weights on the volume via a `/volume/...` `[model].name` path.
* **No traces for online-eval rollouts yet.**
* **Checkpoints are raw DCP shards.** Use `prime train checkpoints <runId> --status READY` to list saved checkpoints, deploy directly with `prime train deploy <runId> --step <step>`, or [download them](https://docs.primeintellect.ai/hosted-training/checkpoints.md) with `prime train checkpoints download <runId> --step <step>` or from the run's **Checkpoints** tab. Hugging Face safetensors conversion isn't provided yet; see [Export to HF format](https://docs.primeintellect.ai/hosted-training/end-to-end-run.md#export-to-hf-format) to convert them for external use.

## Scaling up

The same flow carries to multi-node — switch `[deployment]` to `multi_node` and add the parallelism knobs. The GLM-5.3 example below is a **4-step smoke config**: it checks that the multi-node path boots and the model fits in memory — it is not a throughput-tuned recipe. Save as `glm53-sft.toml`:

```toml theme={null}
mode = "sft"
max_steps = 4

[env_vars]
TRITON_CACHE_DIR = "/tmp/.cache/triton_cache"

[model]
name = "zai-org/GLM-5.3-BF16"
impl = "custom"
attn = "flash_attention_2"
cp = 8
ep = 8
optim_cpu_offload = true

[model.ac]
freq = 1

[model.ac_offloading]
max_inflight_activations = 5

[optim]
type = "sign_sgd"
lr = 5e-5
weight_decay = 0.01

[scheduler]
type = "linear"
warmup_steps = 50
decay_steps = 0

[renderer]
name = "glm-5.3"

[deployment]
type = "multi_node"
num_train_nodes = 8
gpus_per_node = 8

[model.debug]
force_balanced_routing = true  # debug only

[ckpt]               # save the final checkpoint
interval = 4
keep_last = 1

[data]
batch_size = 8
micro_batch_size = 1
seq_len = 4096

[[data.source]]
name = "intellect-3-math"
dataset = "datasets/intellect-3-sft-10k"  # put it on the volume first (step 2); volume-relative
split = "math"
```

> [!NOTE]
>
> This config targets 8×8 H200 (64 GPUs). If you adapt it for real training: remove `force_balanced_routing` (it forces round-robin expert routing and is debug-only); with `warmup_steps = 50` a 4-step run never leaves warmup, so losses are warmup-dominated rather than convergence; with this linear schedule the LR ramps to its peak at step 50, so expect a transient loss spike near the peak before it settles (9.42 at step 55 in a 60-step run). See [Scaling](https://docs.primeintellect.ai/prime-rl/scaling.md) and [Advanced](https://docs.primeintellect.ai/prime-rl/advanced.md) for the knobs.

> [card] [Hosted RL](https://docs.primeintellect.ai/hosted-training/hosted-rl.md)
>
> RL-style full-parameter training on a dedicated cluster — same CLI, same dashboard.

> [card] [prime-rl Training](https://docs.primeintellect.ai/prime-rl/training.md)
>
> The underlying SFT trainer: config schema, dataset format, and local runs.
