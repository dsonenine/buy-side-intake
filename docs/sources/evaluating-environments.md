Source: https://docs.primeintellect.ai/tutorials-environments/evaluating.md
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

# Evaluating Environments

> Guide to running evaluations with Prime CLI using Prime Inference or custom model endpoints

You can evaluate environments against various language models through Prime Inference or other OpenAI-compatible providers. This guide covers the local and hosted workflows, model selection, and best practices. Note the local runner split: current verifiers releases ship `vf-run` for v1 tasksets (and `vf-eval` only exists in older, pinned releases for v0 environments), while verifiers v1 tasksets run locally via prime-rl's `uv run eval` — see [prime-rl evaluation](https://docs.primeintellect.ai/prime-rl/eval.md). Hosted runs use `prime eval run --hosted`.

## Trace storage and legacy results

Local files, legacy evaluation samples, and Prime Traces are different storage paths. The `vf-eval -s` / `prime eval push` examples below describe legacy evaluation results; they do not convert those results into verifiers v1 traces. For v1 trace and episode uploads, use [Uploading traces](https://docs.primeintellect.ai/traces/uploading.md).

Platform runs upload to Prime Traces, which is free up to your workspace's [storage limit](https://docs.primeintellect.ai/traces/pricing-and-settings.md#usage-limits). Review workspace upload settings before running evaluations. Existing legacy samples must be [exported before November 6, 2026](https://docs.primeintellect.ai/traces/legacy-storage.md).

## Quick Start: Running Your First Evaluation

### Prerequisites

1. **Python 3.11–3.13** — Required for the Prime CLI and verifiers
2. **Install Prime CLI** — Follow the [installation guide](https://docs.primeintellect.ai/cli-reference/introduction.md)
3. **Set up API keys** — Configure your Prime API key via `prime login`; if you plan to use another provider, also export the provider key you will reference with `--api-key-var`
4. **Install an environment** — Use `prime env install owner/environment`

### Basic Evaluation

```bash theme={null}
# List available environments
prime env list --owner primeintellect

# Install an environment
prime env install primeintellect/reverse-text@latest

# Run a basic evaluation (legacy v0 workflow; requires an older verifiers release pinned in your project)
uv run vf-eval reverse-text -s
```

> [!TIP]
>
> Local runs are not uploaded automatically. With `-s`, results are saved under `outputs/evals/`; upload a run with `prime eval push <run-dir> --env <owner>/<name>` (see [Push Local Results](#push-local-results)).

> [!NOTE]
>
> For verifiers v1 tasksets, run evaluations locally with prime-rl instead: `uv run eval <taskset> -n 20 -r 1` from a [prime-rl](https://docs.primeintellect.ai/prime-rl/overview.md) checkout (see [prime-rl evaluation](https://docs.primeintellect.ai/prime-rl/eval.md)). The `-s` sampling and `prime eval push` flow shown on this page is the legacy v0 workflow.

### Hosted Evaluation Quick Start

If your environment is already published to the Environments Hub, you can run it remotely on Prime-managed infrastructure:

```bash theme={null}
prime eval run primeintellect/gsm8k --hosted
```

Use `--follow` to stream hosted logs until completion:

```bash theme={null}
prime eval run primeintellect/gsm8k --hosted --follow
```

See [Hosted Evaluations](https://docs.primeintellect.ai/tutorials-environments/hosted-evaluations.md) for the full dashboard and CLI workflow.

## Running Evaluations from the CLI

### Basic Syntax

```bash theme={null}
# Local run
uv run vf-eval ENVIRONMENT [OPTIONS]

# Hosted run
prime eval run ENVIRONMENT --hosted [OPTIONS]
```

Local runs use verifiers' evaluation entrypoints from your project's environment. It takes the options below, but it does not install environments: install them first with `prime env install`. Current verifiers releases ship `vf-run` for v1 tasksets; older v0 environments require an older verifiers release pinned in your project (`vf-eval` is not part of current releases). To run a verifiers v1 taskset locally with prime-rl, use `uv run eval` (see [prime-rl evaluation](https://docs.primeintellect.ai/prime-rl/eval.md)). `prime eval ENVIRONMENT --hosted` is a shorthand for `prime eval run ENVIRONMENT --hosted`.

### Available Models

To see all available models for evaluation:

```bash theme={null}
prime inference models
```

**Example models:**

| Model | Notes |
| - | - |
| `openai/gpt-4.1-mini` | Fast, cost-effective (default) |
| `openai/gpt-4.1` | Higher quality |
| `anthropic/claude-sonnet-4.5` | Strong reasoning |
| `meta-llama/llama-3.3-70b-instruct` | Open-weight, balanced |
| `deepseek/deepseek-r1-0528` | Advanced reasoning |
| `qwen/qwen3-235b-a22b-instruct-2507` | Large MoE model |
| `google/gemini-2.5-flash` | Fast multimodal |

> [!NOTE]
>
> Model availability and pricing may change. Always run `prime inference models` to get the current list with pricing.

### Core Parameters

**environment** `string` *required*

Environment to evaluate. Supported forms:

* **Full slug** (e.g., `primeintellect/gsm8k`) — recommended for hosted runs and Hub environments
* **Short name** (e.g., `gsm8k`) — local-first resolution for installed environments
* **TOML config path** (e.g., `configs/eval/gsm8k.toml`) — for config-driven runs

**--model, -m** `string`

Model to use for evaluation. Default: `openai/gpt-4.1-mini`

See `prime inference models` for all available models.

**--num-examples, -n** `integer`

Number of examples to evaluate. Default: 5

**--rollouts-per-example, -r** `integer`

Number of rollouts per example for statistical significance. Default: 3

### Advanced Options

**--max-concurrent, -c** `integer`

Maximum concurrent requests to the inference API. Default: 32

**--max-retries** `integer`

Maximum number of automatic retries with exponential backoff when rollouts fail due to transient infrastructure errors (e.g., sandbox timeouts, API failures).

**--max-tokens, -t** `integer`

Maximum tokens to generate per request. If unset, uses model default.

**--temperature, -T** `number`

Sampling temperature (0.0–2.0). Higher values = more randomness.

**--sampling-args, -S** `string`

JSON string with additional sampling arguments.

Example: `'{"enable_thinking": false, "max_tokens": 256}'`

**--env-args, -a** `string`

Environment-specific arguments as JSON.

Example: `'{"difficulty": "hard"}'`

### Output and Storage Options

**--verbose, -v** `boolean`

Enable verbose output for detailed logging.

**--save-results, -s** `boolean`

Save evaluation results to `outputs/evals/` (local runs).

**--save-every, -f** `integer`

Save dataset every N rollouts. Useful for checkpointing. Default: 1

**--save-to-hf-hub, -H** `boolean`

Save results to Hugging Face Hub.

**--hf-hub-dataset-name, -D** `string`

Specify Hugging Face Hub dataset name.

### Hosted Evaluation Options

**--hosted** `boolean`

Run the evaluation on the platform instead of locally. Requires a published environment.

**--follow** `boolean`

Follow hosted evaluation status and stream logs until completion. Only valid with `--hosted`.

**--poll-interval** `number`

Polling interval in seconds for hosted status and log streaming. Only valid with `--hosted`.

**--timeout-minutes** `integer`

Optional timeout in minutes for a hosted evaluation. Default: 1440 (24 hours). Min: 120. Max: 1440.

**--allow-sandbox-access** `boolean`

Allow sandbox read/write access for hosted evaluations.

**--allow-instances-access** `boolean`

Allow hosted evaluations to create and manage instances.

**--allow-tunnel-access** `boolean`

Allow hosted evaluations to create and manage tunnels from inside the
sandbox. This adds tunnel scopes to the temporary `PRIME_API_KEY`.

**--custom-secrets** `string`

JSON object of additional secrets to inject into a hosted run.

**--eval-name** `string`

Custom display name for a hosted evaluation.

`--api-base-url` and `--api-key-var` from the model configuration section also work with `--hosted`. When you use a custom endpoint for a hosted run, provide the referenced API key inside the remote sandbox via an environment secret or `--custom-secrets`.

## End-to-End Example

Here's a complete workflow from installation to viewing results:

```bash theme={null}
# 1. Install an environment
prime env install primeintellect/reverse-text@latest

# 2. Run evaluation with a fast model (20 examples, 2 rollouts each) and save results
uv run vf-eval reverse-text -m openai/gpt-4.1-mini -n 20 -r 2 -s

# 3. Upload the run to the platform
prime eval push outputs/evals/reverse-text--openai--gpt-4.1-mini/<run-id> --env primeintellect/reverse-text

# 4. List your evaluation runs
prime eval list

# 5. Get details of a specific evaluation
prime eval get <eval-id>

# 6. View samples from an evaluation
prime eval samples <eval-id>
```

**Example output:**

```
Running evaluation: reverse-text
Model: openai/gpt-4.1-mini
Examples: 5 | Rollouts: 1 | Concurrency: 32

Progress: 100%|████████████████████████████| 5/5 [00:12<00:00, 2.45s/it]

Results:
  Average Score: 0.80
  Total Samples: 5
  Successful: 4
  Failed: 1

Results saved to: outputs/evals/reverse-text--openai--gpt-4.1-mini/...
```

## Using TOML Configs for Multi-Environment Evals

For reproducible evals, you can pass a TOML config file instead of individual CLI flags:

```bash theme={null}
uv run vf-eval configs/eval/my-benchmark.toml
```

Local TOML configs can define one or more `[[eval]]` entries, which makes them useful for benchmark suites and multi-environment comparisons:

```toml theme={null}
model = "openai/gpt-4.1-mini"
num_examples = 20

[[eval]]
env_id = "primeintellect/gsm8k"
rollouts_per_example = 2

[[eval]]
env_id = "primeintellect/alphabet-sort"
rollouts_per_example = 2
```

When you use a TOML config, per-eval settings in `[[eval]]` override global defaults at the top of the file.

For the full config schema, precedence rules, and advanced options like ablations and endpoint registries, see [prime-rl evaluation](https://docs.primeintellect.ai/prime-rl/eval.md).

## Hosted Evaluations from the CLI

Hosted eval runs are useful when you want the platform to execute the environment remotely and keep logs on the platform.

```bash theme={null}
prime eval run primeintellect/gsm8k \
  --hosted \
```

Hosted runs can also target a custom OpenAI-compatible endpoint:

```bash theme={null}
prime eval run primeintellect/gsm8k \
  --hosted \
  -m openai/gpt-4.1-mini \
  --api-base-url https://api.openai.com/v1 \
  --api-key-var OPENAI_API_KEY \
  --custom-secrets '{"OPENAI_API_KEY":"..."}'
```

When `--api-base-url` is set on a hosted run, Prime still hosts the evaluation sandbox, but model billing comes from your external provider instead of Prime Inference. See [Hosted Evaluations](https://docs.primeintellect.ai/tutorials-environments/hosted-evaluations.md) for the full hosted billing details.

You can also launch a hosted run from a TOML file:

```toml theme={null}
model = "openai/gpt-4.1-mini"
num_examples = 20
rollouts_per_example = 2

[[eval]]
env_id = "primeintellect/gsm8k"
env_args = { split = "test" }
```

```bash theme={null}
prime eval run configs/eval/gsm8k-hosted.toml --hosted
```

Hosted run management commands:

```bash theme={null}
prime eval logs <eval-id> -f
prime eval stop <eval-id>
```

## Managing Evaluation Results

### List Evaluations

```bash theme={null}
# List all your evaluations
prime eval list

# Filter by environment
prime eval list --env gsm8k

# Output as JSON
prime eval list --output json

# Paginate results
prime eval list --num 20 --page 2
```

### Get Evaluation Details

```bash theme={null}
# Get full details of an evaluation
prime eval get <eval-id>

# Pretty-print output
prime eval get <eval-id> --output pretty
```

### View Samples

```bash theme={null}
# Get samples from an evaluation
prime eval samples <eval-id>

# Paginate samples
prime eval samples <eval-id> --page 2 --num 50
```

### Push Local Results

Local `vf-eval` runs are not uploaded automatically. Push a saved run to view it on the platform. Uploads need an environment on the Environments Hub: when the run used a short or local environment name, pass the Hub slug with `--env`.

```bash theme={null}
# Push a specific run
prime eval push outputs/evals/reverse-text--openai--gpt-4.1-mini/<run-id> --env primeintellect/reverse-text

# Auto-discover and push runs under outputs/evals/
# (finds short-name runs; for owner/name runs, pass the run directory)
prime eval push --env primeintellect/reverse-text
```

## Model Selection Guide

When choosing models for evaluation, consider:

* **Task complexity** — Harder tasks benefit from larger, reasoning-capable models
* **Cost** — Smaller models are significantly cheaper for large-scale evals
* **Throughput** — Some models handle high concurrency better than others

### Self-hosting with vLLM

> [!NOTE]
>
> For most users, we recommend Prime Inference for easier setup. Consider self-hosting only for specialized requirements or very large-scale evaluations.

Self-hosting makes sense when you:

* Need specific model variants or custom fine-tuned models
* Require maximum cost efficiency for very large evaluations (1M+ examples)
* Are testing smaller models not available via API

#### Configuring for Self-Hosted Models

```bash theme={null}
# Point to your vLLM instance
uv run vf-eval reverse-text \
  -m Qwen/Qwen3-4B-Instruct-2507 \
  --api-base-url http://localhost:8000/v1 \
  --api-key-var CUSTOM_API_KEY \
```

#### Recommended Self-Hosted Models

**High Performance (MoE with small active parameters):**

```bash theme={null}
uv run vf-eval reverse-text \
  -m Qwen/Qwen3-30B-A3B-Instruct-2507 \
  --api-base-url http://localhost:8000/v1 \
  -n 2000 -c 96
```

**Balanced Performance:**

```bash theme={null}
uv run vf-eval wordle \
  -m Qwen/Qwen3-4B-Instruct-2507 \
  --api-base-url http://localhost:8000/v1 \
  -n 5000 -c 128
```

#### vLLM Configuration Example

```bash theme={null}
python -m vllm.entrypoints.openai.api_server \
  --model Qwen/Qwen3-4B-Instruct-2507 \
  --max-model-len 32768 \
  --max-num-seqs 256 \
  --tensor-parallel-size 2 \
  --quantization fp8
```

## Environment-Specific Dependencies

Some environments may require additional dependencies beyond the base installation. Check the environment's documentation or use `prime env info` to see requirements:

```bash theme={null}
prime env info primeintellect/math_python
```

If an environment needs specific packages (e.g., sympy for math verification), install them before running evaluations.

## Troubleshooting

### Common Issues

> [accordion] Rate Limiting
>
> **Error:** "Rate limit exceeded" or 429 responses
>
> **Solution:** Reduce concurrency
>
> ```bash theme={null}
> uv run vf-eval reverse-text -n 100 -c 8
> ```

> [accordion] Insufficient Balance
>
> **Error:** "Insufficient balance" or payment required
>
> **Solution:** Add funds to your Prime Intellect account or use cheaper models
>
> ```bash theme={null}
> uv run vf-eval reverse-text -m openai/gpt-4.1-mini -n 1000
> ```

> [accordion] Environment Not Found
>
> **Error:** Environment not found or installation failures
>
> **Solution:** Verify environment exists and reinstall
>
> ```bash theme={null}
> prime env list --owner primeintellect
> prime env uninstall reverse-text
> prime env install primeintellect/reverse-text@latest
> ```

> [accordion] Python Version Issues
>
> **Error:** Installation failures or import errors
>
> **Solution:** Ensure you're using Python 3.11–3.13
>
> ```bash theme={null}
> python --version  # Should be 3.11, 3.12, or 3.13
> ```

### Performance Tips

1. **Start Small:** Begin with `-n 5` to test your setup
2. **Monitor Costs:** Check token usage before large evaluations
3. **Use Appropriate Models:** Match model capability to task complexity
4. **Optimize Concurrency:** Balance speed vs. rate limits (default 32 is usually good)
5. **Save Results:** Pass `-s` to save local results, then upload them with `prime eval push <run-dir> --env <owner>/<name>`

### Integration with Other APIs

You can use other OpenAI-compatible API providers:

```bash theme={null}
# DeepSeek API
uv run vf-eval math \
  -m deepseek-reasoner \
  --api-base-url https://api.deepseek.com/v1 \
  --api-key-var DEEPSEEK_API_KEY

# OpenRouter API
uv run vf-eval reverse-text \
  -m meta-llama/llama-3.1-405b-instruct \
  --api-base-url https://openrouter.ai/api/v1 \
  --api-key-var OPENROUTER_API_KEY
```

## Next Steps

> [card] [Environments Hub](https://docs.primeintellect.ai/tutorials-environments/environments.md)
>
> Learn more about creating and managing environments

> [card] [Inference API Reference](https://docs.primeintellect.ai/api-reference/inference-models.md)
>
> Detailed API documentation for inference endpoints

> [card] [Prime CLI Reference](https://docs.primeintellect.ai/cli-reference/introduction.md)
>
> Complete CLI command reference

> [card] [Creating Environments](https://docs.primeintellect.ai/tutorials-environments/create.md)
>
> Build your own evaluation environments
