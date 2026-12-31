Source: https://docs.primeintellect.ai/hosted-training/models.md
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

# Models

> Which models you can train and which GPU types you can dispatch on

A run trains any Hugging Face model prime-rl supports: set its ID as `[model].name` in the config. GPU types, rates, and availability are listed by [`prime train gpus`](#gpu-types). For pricing mechanics, see [Billing](https://docs.primeintellect.ai/hosted-training/billing.md).

## How models are loaded

When the run starts, the cluster fetches the model through its Hugging Face mirror. This happens on every run, on on-demand and reserved clusters alike, and the fetch time is billed like the rest of the run. A run can also load weights from a [volume](https://docs.primeintellect.ai/hosted-training/volume-models.md).

## GPU types

To list every GPU type you can dispatch on:

```bash theme={null}
prime train gpus
```

The **GPU Types** table has one row per way to run on a GPU type:

* **Capacity** — **Reserved** (your team's or your own allocation, not billed per GPU-hour) or **On-demand** (the shared pool, [billed per GPU-hour](https://docs.primeintellect.ai/hosted-training/billing.md)). A GPU type your team reserves can also have an on-demand row, marked `(--on-demand)`; a run uses that rate only with `prime train <config> --on-demand`.
* **\$/GPU-hr** — the current on-demand rate, fixed at dispatch.
* **Availability** — **Available**, **Busy**, or **At capacity** for on-demand rows. Runs may still queue depending on GPU count and topology.

If your team has dedicated [Model Factory](https://docs.primeintellect.ai/model-factory/overview.md) clusters, a **Dedicated Clusters** table below lists them. Pin a run to one with `prime train <config> --cluster-id <id>`. Only your team's dedicated clusters can be pinned, not on-demand capacity; the table is hidden when your team has none.

Add `--output json` for machine-readable output.

You can pick a GPU type explicitly at dispatch with `--gpu-type`, or let the platform pick. Placement depends on the GPUs your run needs, not on the model.

## Choosing a model

**Validate first.** Start with the smallest model that exercises your environment end to end — a short run on a small model catches config and reward-function bugs for a fraction of the cost. Keep `max_steps` low and watch that the loss or reward moves at all.

**Then scale.** Once the environment is proven, move to the model you actually care about and raise `batch_size` and `group_size` for a more stable reward signal. MoE models with small active parameter counts give strong performance per GPU-hour.

Size the run with the `[deployment]` block — see [Hosted RL](https://docs.primeintellect.ai/hosted-training/hosted-rl.md#config) for single-node and multi-node examples.

## Thinking mode

Some model families support a thinking mode that produces extended chain-of-thought before the final answer. It tends to help on tasks that benefit from multi-step reasoning — math, code, logic — at the cost of longer completions, which means more tokens generated per rollout and more wall-clock per step.

Thinking is controlled through the renderer and sampling config; see [prime-rl Configuration](https://docs.primeintellect.ai/prime-rl/configuration.md).

> [card] [Billing](https://docs.primeintellect.ai/hosted-training/billing.md)
>
> How GPU-hours are metered and where rates come from.

> [card] [Hosted RL](https://docs.primeintellect.ai/hosted-training/hosted-rl.md)
>
> Config schema and dispatch reference.
