Source: https://docs.primeintellect.ai/hosted-training/end-to-end-run.md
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

# End-to-End Training Run

> Walk through a complete on-demand Hosted Training run from environment setup to results

This guide walks you through a complete Hosted Training run — choosing an environment, establishing a baseline, writing a config, dispatching the run, monitoring it, and reviewing results.

For the config schema and dispatch options in reference form, see [Hosted RL](https://docs.primeintellect.ai/hosted-training/hosted-rl.md).

## Prerequisites

```bash theme={null}
# Install and authenticate the CLI
uv tool install -U prime
prime login
```

You also need on-demand training enabled and a funded wallet. See [Billing](https://docs.primeintellect.ai/hosted-training/billing.md). Start from [Getting Started](https://docs.primeintellect.ai/hosted-training/getting-started.md) if you haven't run anything yet.

Checkpointing is off by default and pods are torn down when a run ends, so include a `[ckpt]` block in your config to keep trained weights. Checkpoints are saved and managed automatically.

## Step 1: Choose an Environment

You can use an existing environment from the [Environments Hub](https://app.primeintellect.ai/dashboard/environments) or create your own. For this walkthrough we'll use `alphabet-sort` — a multi-turn game where the model must sort letters into alphabetical order. If you're new to how environments work, see [The Environment Model](https://docs.primeintellect.ai/hosted-training/environment-model.md).

## Step 2: Run a Baseline Evaluation

Before training, evaluate the base model to establish a baseline. This confirms the environment works and shows you where the model starts:

```bash theme={null}
prime eval run primeintellect/alphabet-sort \
  -m Qwen/Qwen3.5-2B \
  -n 20 -r 1 --hosted
```

> [!TIP]
>
> A good training environment should have a baseline reward between roughly 10–80%. If the model scores 0% after many attempts, the task is too hard. If it's already at 80%+, consider harder examples or a different environment.

The evaluation runs on the platform, so there's nothing to install locally. The command prints an evaluation ID and a dashboard link where the results appear. To stream its logs:

```bash theme={null}
prime eval logs <evaluation-id> -f
```

See [Evaluating environments](https://docs.primeintellect.ai/tutorials-environments/evaluating.md) for the full set of hosted evaluation options.

## Step 3: Choose a Model and GPU Type

```bash theme={null}
prime train gpus
```

Any Hugging Face model prime-rl supports can be trained; when the run starts, the cluster fetches it through its Hugging Face mirror. `prime train gpus` lists every GPU type you can dispatch on, whether it is reserved or on-demand, its current `$/GPU-hr`, and its availability. See [Models](https://docs.primeintellect.ai/hosted-training/models.md).

For a first run, pick the smallest model that exercises your environment end to end. Validate cheaply, then scale.

## Step 4: Create a Training Config

Training runs are configured with a [prime-rl](https://docs.primeintellect.ai/prime-rl/configuration.md) `.toml` file. The top-level `mode` names the run kind, and the `[deployment]` section sets how many GPUs the run uses and is billed for.

```toml theme={null}
# configs/alphabet-sort.toml
mode = "rl"
name = "alphabet-sort-rl"
max_steps = 50
seq_len = 2048

[ckpt]                                 # save a checkpoint at step 50
interval = 50
keep_last = 1

[model]
name = "Qwen/Qwen3-4B-Instruct-2507"

[deployment]
num_train_gpus = 1
num_infer_gpus = 1

[trainer.optim]
lr = 1e-6

[orchestrator]
batch_size = 128

[orchestrator.train]
group_size = 8

[orchestrator.train.sampling]
max_completion_tokens = 512

[[orchestrator.train.source]]
name = "alphabet-sort"

[orchestrator.train.source.env.taskset]
id = "alphabet-sort"

[orchestrator.train.source.env.agent.harness]
id = "null"

[orchestrator.train.source.env.agent.runtime]
type = "subprocess"

[inference]
```

The key fields:

* `[model].name`: a Hugging Face model ID or an absolute `/volume/...` path to [weights on your volume](https://docs.primeintellect.ai/hosted-training/volume-models.md). The cluster fetches a Hugging Face model through its mirror when the run starts
* `[ckpt]` — save checkpoints. Off by default; with no `[ckpt]` block nothing is written
* `[deployment]`: how many trainer and inference GPUs the run uses and is billed for. Without it, an RL run gets 1 trainer GPU and 1 inference GPU. See [How many GPUs a run uses](https://docs.primeintellect.ai/hosted-training/hosted-rl.md#how-many-gpus-a-run-uses)
* `max_steps` — total training steps
* `[orchestrator].batch_size` — rollouts consumed per training batch
* `[orchestrator.train].group_size` — rollouts generated per dataset example
* `[orchestrator.train.sampling].max_completion_tokens` — max tokens the model generates per turn
* `[[orchestrator.train.source]]` — one block per training environment, carrying a nested `env` block

This config uses the native `alphabet-sort` taskset bundled with the hosted runtime and the `null` harness. The Hub package used for the baseline evaluation is a separate package; its legacy API is incompatible with the current hosted runtime. For other environments, use a runtime-compatible taskset and harness.

## Trace storage and costs

Traces uploaded by platform runs are free up to your workspace's [trace storage limit](https://docs.primeintellect.ai/traces/pricing-and-settings.md#usage-limits). Review workspace upload controls before launching. See [Viewing and deleting traces](https://docs.primeintellect.ai/traces/managing-traces.md) to manage the resulting data.

## Step 5: Launch the Training Run

```bash theme={null}
prime train configs/alphabet-sort.toml
```

The CLI confirms the configuration, echoes the GPU type and hourly rate it resolved, and prints a dashboard link:

```
Dispatched hosted run wn2cjdrzdo6bmfqajoeuu30p

Monitor run at:
  https://app.primeintellect.ai/dashboard/training/wn2cjdrzdo6bmfqajoeuu30p
```

Pass credentials your environment needs with `-e / --env-var` or `--env-file`:

```bash theme={null}
prime train configs/alphabet-sort.toml -e WANDB_API_KEY -e OPENAI_API_KEY
```

Submission doesn't wait for the cluster to check the config. A bad schema, or a GPU count that doesn't match `[deployment]`, fails the run with a reason before any pod starts and before anything bills. To run that check without starting a run, use `prime train validate configs/alphabet-sort.toml` first.

## Step 6: Monitor the Run

**In the terminal** — stream logs in real time:

```bash theme={null}
prime train logs <run-id> -f
```

A run has several components; pick one with `-c / --component`:

```bash theme={null}
prime train logs <run-id>                  # orchestrator (default)
prime train logs <run-id> -c trainer       # trainer (FSDP / torchrun)
prime train logs <run-id> -c inference     # vLLM inference server
prime train logs <run-id> --env <env-name> # env-server for a specific env
```

Filter with `--search`, `--regex`, `--level`, and `--since`.

**On the dashboard** — open the URL printed when the run started, for reward curves, rubric scores, reward distributions, and individual rollouts.

Key metrics to watch:

* **Reward** — the overall reward curve should trend upward over time
* **Rubric** — individual rubric component scores
* **Reward Distribution** — should shift from lower to higher values as training progresses

Stop a run early to release its GPUs and stop the meter:

```bash theme={null}
prime train stop <run-id>
```

To release the GPUs but continue from the current step later, [pause](https://docs.primeintellect.ai/hosted-training/pause-resume.md) the run instead.

## Step 7: Review Results

### Serve the checkpoint on Prime

To query the trained checkpoint through Prime's OpenAI-compatible API, [deploy a training checkpoint](https://docs.primeintellect.ai/inference/checkpoint-deployments.md). This path loads the saved checkpoint directly and does not require the manual export below.

```bash theme={null}
prime train checkpoints <run-id> --status READY
prime train deploy <run-id> --step 50 --wait
```

Replace `50` with a ready step from the checkpoint list. Use the returned deployment's model identifier to query it, then delete the inference deployment when you finish to release its GPUs.

### Retrieve the checkpoint

[Download a checkpoint](https://docs.primeintellect.ai/hosted-training/checkpoints.md) to get the raw DCP shards for use outside Prime. Use the CLI once the step is `READY`:

```bash theme={null}
prime train checkpoints download <run-id> --step 50
```

This writes the shards to `./<run-id>/step_50/trainer/`. Re-run the same command to continue an interrupted download. For small checkpoints you can also open the run in the dashboard (`https://app.primeintellect.ai/dashboard/training/<run-id>`), select the **Checkpoints** tab, and click **Download** on any `READY` step.

### Export to HF format

For use outside Prime's checkpoint deployment workflow, convert the DCP-sharded trainer checkpoint to Hugging Face weights. The converter is `tools/convert_dcp_to_bf16.py` in the [prime-rl](https://github.com/PrimeIntellect-ai/prime-rl) repo. It needs:

* **At least one GPU.**
* **The run's resolved config.** The converter reads model and tokenizer settings from `<run-dir>/configs/latest/resolved/trainer.json` for RL or `sft.json` for SFT. Hosted runs currently do not save this config with the checkpoints. Obtain it from Prime support and place it at the required path before converting. The launch TOML is not a substitute for the resolved JSON config.
* **Access to the base model and tokenizer.** If the resolved config uses `/volume/...` paths, make those directories available on the machine doing the conversion.

Run the converter from a prime-rl checkout on a machine with a GPU:

```bash theme={null}
uv run python tools/convert_dcp_to_bf16.py ./run-dir/checkpoints/step_50

# multi-rank, for faster gathers and models too big for one GPU
uv run torchrun --nproc-per-node 8 tools/convert_dcp_to_bf16.py ./run-dir/checkpoints/step_50
```

This writes sharded safetensors plus config and tokenizer assets to `./run-dir/checkpoints/step_50/weights`. That directory loads into an HF consumer. See [Exporting Checkpoints](https://docs.primeintellect.ai/prime-rl/training.md#exporting-checkpoints) for FP8 variants.

> [!NOTE]
>
> Hosted SFT runs use the same DCP checkpoint layout. Obtain the resolved config before running the converter.

### Evaluate against your baseline

Serve the exported weights, then point the Step 2 evaluation at them. This evaluation runs locally, so install the environment first:

```bash theme={null}
# install the environment locally
prime env install primeintellect/alphabet-sort

# serve the exported directory
uv run inference --vllm.model <run-dir>/checkpoints/step_<n>/weights

# evaluate the same environment, same sample size as Step 2
uv run eval alphabet-sort \
  -m <run-dir>/checkpoints/step_<n>/weights \
  --client.base_url http://localhost:8000/v1 \
  -n 20 -r 1
```

`--client.base_url` points the eval client at your endpoint (see [prime-rl evaluation](https://docs.primeintellect.ai/prime-rl/eval.md)). Run it from a [prime-rl](https://docs.primeintellect.ai/prime-rl/overview.md) checkout — installing the Prime CLI alone does not provide `uv run eval`. Compare the reward against the baseline you recorded in Step 2.

> [!NOTE]
>
> Metrics, samples, and progress are persisted to the dashboard either way, but trainer, inference, and env-server pod logs go away with the pods when the run is torn down — pull anything you need while the run is live.

## Run Size Guidelines

Each of these omits the blocks already covered above. Add `[ckpt]` to keep weights. See [Checkpoint settings](https://docs.primeintellect.ai/hosted-training/hosted-rl.md#checkpoint-settings) for retention settings.

### Small (validation)

Verify your environment and config work before committing to a longer run.

```toml theme={null}
max_steps = 50
seq_len = 2048

[deployment]
num_train_gpus = 1
num_infer_gpus = 1    # 2 GPUs

[orchestrator]
batch_size = 128

[orchestrator.train]
group_size = 8
```

### Medium (experimentation)

Good for iterating on environment design and hyperparameters.

```toml theme={null}
max_steps = 200
seq_len = 4096

[deployment]
num_train_gpus = 2
num_infer_gpus = 2    # 4 GPUs

[orchestrator]
batch_size = 256

[orchestrator.train]
group_size = 16

[wandb]
project = "my-experiment"
```

### Large (production)

```toml theme={null}
max_steps = 500
seq_len = 32768

[deployment]
type = "multi_node"
num_train_nodes = 2
num_infer_nodes = 2    # 2×8 + 2×8 = 32 GPUs; set it explicitly

[trainer.model]
attn = "flash_attention_3"

[orchestrator]
batch_size = 512

[orchestrator.train]
group_size = 16

[wandb]
project = "production"
```

> [!NOTE]
>
> `WANDB_API_KEY` is required for the `[wandb]` block to take effect — without it the block is stripped and the run trains without W\&B logging.

> [card] [Hosted RL](https://docs.primeintellect.ai/hosted-training/hosted-rl.md)
>
> Config reference, dispatch knobs, limits, and run lifecycle.

> [card] [Billing](https://docs.primeintellect.ai/hosted-training/billing.md)
>
> How GPU-hours are metered and what gets billed.

> [card] [Troubleshooting](https://docs.primeintellect.ai/hosted-training/troubleshooting.md)
>
> Solutions for common issues with Hosted Training runs.
