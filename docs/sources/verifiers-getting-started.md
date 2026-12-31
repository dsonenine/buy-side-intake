Source: https://docs.primeintellect.ai/verifiers/getting_started.md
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

# Getting Started

verifiers runs locally with `uv`. Install `uv`, clone the repository, and sync dependencies:

```bash theme={null}
curl -LsSf https://astral.sh/uv/install.sh | sh
git clone https://github.com/PrimeIntellect-ai/verifiers.git
cd verifiers
uv sync
```

The checkout installs the example tasksets right away, so you can verify your setup with a local check that doesn't call a model:

```bash theme={null}
uv run vf-validate reverse-text -n 1
```

To run a few episodes against a model, use `uv run vf-run reverse-text -n 2 -r 1`. For full model evaluations, use [`uv run eval` in prime-rl](https://github.com/PrimeIntellect-ai/prime-rl/blob/main/docs/eval.md).

To work with other tasksets, including packages you build yourself following [building environments](https://docs.primeintellect.ai/verifiers/building-environments.md#create-a-package), install them into the environment first (for example, `uv pip install -e environments/<package_dir>`) so the CLI can resolve their IDs. Harbor-based tasksets require Python 3.12+ and the `harbor` extra (`uv sync --extra harbor`).

## Commands

verifiers installs three CLI commands, which you run with `uv run` in the environment where verifiers and your taskset package are installed:

| Command | Use |
| - | - |
| [`vf-validate <taskset>`](https://docs.primeintellect.ai/verifiers/debugging#before-running-an-agent) | Check task setup, a known gold solution, or the untouched task |
| [`vf-debug <taskset>`](https://docs.primeintellect.ai/verifiers/debugging#before-running-an-agent) | Run a command or script inside the prepared task runtime |
| `vf-run <taskset>` | Run a few episodes in-process and save their traces, with a one-line summary |

Pass `--help` to any command to inspect its flags. Because tasksets and harnesses register their own options dynamically, include the taskset ID before `--help` to see the taskset's flags.
