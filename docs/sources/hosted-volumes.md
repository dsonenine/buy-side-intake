Source: https://docs.primeintellect.ai/hosted-training/volumes.md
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

# Volumes (Beta)

> Store datasets, custom models, and shared files for Hosted Training runs

> [!NOTE]
>
> Volumes are in **beta** for Hosted RL and Hosted SFT.

A volume is named persistent storage for datasets, private [volume-hosted models](https://docs.primeintellect.ai/hosted-training/volume-models.md), and any other files you bring to Hosted Training runs. Checkpoints are managed automatically by the platform and do not require a volume. A volume belongs to your team (or to you, with no team selected) and isn't tied to any cluster.

> [!NOTE]
>
> Legacy staging is being retired; volumes work the same on every cluster.

## What you can do with and without a team-owned cluster

| Task | Without a team-owned cluster | With one |
| - | - | - |
| Create, list, grow, and delete volumes | Yes | Yes |
| Upload and download files (`put` / `get`) | Yes | Yes |
| Open a shell on a volume (`ssh`) | No | Yes |
| Use a volume in a training run (`--volume`) | Yes, on [on-demand](https://docs.primeintellect.ai/hosted-training/billing.md) capacity (beta) for GPU types that support it | Yes |

On demand, a volume works only on GPU types whose clusters support shared storage. On any other GPU type, the run is refused with a message that names the type. Pick another GPU type with `--gpu-type`, or run without `--volume`.

Shells need a cluster your team owns. On-demand capacity doesn't include SSH. Personal accounts can't own clusters, so they can't open shells; use `put` and `get` instead.

## Quickstart

Install and log in to [Prime CLI](https://docs.primeintellect.ai/cli-reference/introduction.md) 0.11.0 or later. Volumes use the team set in your CLI (`prime config set-team-id <team-id>`). With no team set, they belong to your personal account.

**1. Create a volume**

```bash theme={null}
prime volumes create research --size 500Gi
```

**2. Upload a dataset**

```bash theme={null}
prime volumes put research ./my-data datasets/
```

This creates `datasets/my-data` on the volume. Training runs see it at `/volume/datasets/my-data`.

If you downloaded the folder with `hf download --local-dir`, delete the `.cache` folder it leaves inside (`rm -rf ./my-data/.cache`) before uploading. That folder holds download metadata, not dataset files.

**3. Optional: open a shell on the volume**

Needs [a cluster your team owns](#what-you-can-do-with-and-without-a-team-owned-cluster) and an [SSH key](#set-up-your-ssh-key).

```bash theme={null}
prime volumes ssh research
```

After editing, exit the shell, run `prime volumes stop research <session-id>`, and wait for the final sync. Exiting alone leaves the session open and blocks training on the volume.

**4. Train with the volume**

Reference your uploaded files under `/volume` in your config, then launch:

```bash theme={null}
prime train config.toml --volume research
```

**5. Delete the volume when you're done**

```bash theme={null}
prime volumes delete research
```

## Things to know

* A volume has one writer at a time: a training run, a read-write shell, or an upload. Wait for that writer to finish syncing before starting another. Read-only shells can coexist with a writer, but see the last saved copy.
* Changes made by a run or shell are saved when it ends. There is no periodic sync. Downloads during a run can return the previous saved contents.
* Each run mounts a disk sized to your volume cap. Make sure it fits all files stored on the volume plus any outputs written to `/volume`. See [Choose a size](#choose-a-size).
* You pay for the data stored on your volumes, not their size. See [Pricing](#pricing).

## Create a volume

Names use 1 to 40 lowercase letters, digits, and hyphens, and start and end with a letter or digit. The default size is `5Ti`, and the maximum is `20Ti`.

A volume's size caps how much it can hold. It doesn't set what you pay: you're billed for the data stored. See [Pricing](#pricing).

```bash theme={null}
prime volumes create research
prime volumes create experiments --size 500Gi
```

The volume is ready as soon as the command returns. If your team owns a cluster and you have an SSH key, `create` also starts a read-only shell session in the background. That session stops after 30 minutes of no use. Pass `--no-warm` to skip it.

List your volumes:

```bash theme={null}
prime volumes list
```

```text theme={null}
┏━━━━━━━━━━┳━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━┓
┃ Name     ┃ Size  ┃ Status  ┃ Created                          ┃ Created by ┃
┡━━━━━━━━━━╇━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━┩
│ research │ 500Gi │ CREATED │ 2026-10-12T16:05:11.482000+00:00 │ Jane Doe   │
└──────────┴───────┴─────────┴──────────────────────────────────┴────────────┘
```

Add `-o json` for JSON output.

## Upload data

`put` uploads a file or folder. Paths on the volume start at its root:

```bash theme={null}
prime volumes put research ./my-data datasets/        # creates datasets/my-data
prime volumes put research ./my-data/ datasets/my-data # same, copying the folder's contents
prime volumes put research ./model.safetensors models/my-model/
```

* A trailing `/` on the volume path means "into this folder".
* A trailing `/` on a local folder copies what's inside it, not the folder itself.
* Volume paths can use letters, digits, and `._-@%+=,:`. For other names, use a [shell](#open-a-shell-on-your-volume).
* Symlinks inside a folder are skipped.
* `hf download --local-dir` leaves a `.cache/` folder of download metadata in the downloaded folder; `put` uploads it too. Delete it first (`rm -rf ./my-data/.cache`).
* You can't upload to `runs/`.

Uploads go straight to cloud storage, so they don't need a team-owned cluster or an SSH key. While an upload runs, nobody can start another writer or delete the volume. A training run or someone else's read-write shell blocks uploads until it finishes syncing. If you have your own read-write shell open, `put` can upload through it instead; those changes reach cloud storage when you end the session.

## Download data

```bash theme={null}
prime volumes get research datasets/my-data/ ./my-data
prime volumes get research / ./everything
```

The local destination defaults to the current folder.

Direct downloads read the saved copy in cloud storage. Wait for a run or read-write shell to finish syncing to retrieve its latest changes. `get` can read ordinary files through your own read-write shell, but downloads under `runs/` always use cloud storage.

## Open a shell on your volume

A shell is handy for downloading data on the cluster's fast network (for example, with `hf download`), or for looking around and editing files. A download with `--local-dir` also writes a `.cache/` folder of download metadata next to the data; delete it before you exit so it isn't saved to the volume. It needs [a cluster your team owns](#what-you-can-do-with-and-without-a-team-owned-cluster) and an [SSH key](#set-up-your-ssh-key).

```bash theme={null}
prime volumes ssh research              # read-write (the default)
prime volumes ssh research --read-only
```

When the session starts, the whole volume is copied to the machine, including `runs/`, and you find it at `/volume`. A large volume takes a while to copy. The session becomes ready after the download completes.

* **Read-write:** changes are saved back when the session ends. Files you delete in the shell are deleted from cloud storage too. A training run or another read-write shell holds the writer lock until its final sync completes.
* **Read-only:** nothing is saved back. These sessions can coexist with a writer, subject to the session limit. They read the saved contents from when the session started.

Exiting the shell doesn't end the session. It ends after 30 minutes with no connection, or after 24 hours. To end it now:

```bash theme={null}
prime volumes sessions research
prime volumes stop research <session-id>
```

Only you can connect to or stop your sessions, even on a team volume.

Wait for the final sync after stopping a read-write session before downloading its changes or launching a training run on the same volume.

### Set up your SSH key

Shells accept one key: your account's **primary** SSH key. The CLI must point at the matching private key.

**1. Get a key pair**

Use an existing pair, or create one:

```bash theme={null}
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519
```

**2. Add the public key to your account**

Open [Dashboard → Tokens → SSH Keys](https://app.primeintellect.ai/dashboard/tokens?tab=ssh-keys) and paste the contents of `~/.ssh/id_ed25519.pub`. A new key becomes your primary key. To switch later, click **Set Primary** on another key.

**3. Point the CLI at the private key**

```bash theme={null}
prime config set-ssh-key-path ~/.ssh/id_ed25519
```

The default is `~/.ssh/id_rsa`. `prime volumes ssh` prints `Using SSH key: <path>` before it connects.

If you never added a key, you can use the key pair under **System generated keys** on the same page: download the private key, run `chmod 600` on it, and point `prime config set-ssh-key-path` at it. Once you add your own key, the system-generated key stops working for shells.

## Use a volume in a training run

Pass `--volume` to a [Hosted RL](https://docs.primeintellect.ai/hosted-training/hosted-rl.md), [Hosted SFT](https://docs.primeintellect.ai/hosted-training/hosted-sft.md) or [Hosted Pretraining](https://docs.primeintellect.ai/hosted-training/hosted-pretrain.md) run:

```bash theme={null}
prime train config.toml --volume research
```

Or set `volume = "research"` at the top of the TOML, before any tables. If the volume doesn't exist, the CLI creates it. Use `--volume-size` to choose its size.

When the run starts, the whole volume is mounted read-write at `/volume`. For example, a Hosted SFT `[[data.source]]` with `dataset = "datasets/my-data"` reads `/volume/datasets/my-data`. Any changes written to `/volume` during the run are saved when the run ends.

End any read-write shell and wait for its final sync before launching the run. A training run holds the volume's writer lock until its own sync completes.

### Train from weights already on the volume

Both Hosted SFT and RL runs can load Hugging Face-format model weights from an absolute `/volume/...` path. Set `[model].name` in a Hosted SFT config, or set the shared `[model].name` in an RL config with `[trainer]` and `[orchestrator]` blocks:

```toml theme={null}
[model]
name = "/volume/models/my-model"
```

Attach the volume when launching:

```bash theme={null}
prime train config.toml --volume research
```

The directory must contain the model configuration, weights, and tokenizer assets. See [Volume-hosted models](https://docs.primeintellect.ai/hosted-training/volume-models.md) for config examples and path rules.

## Choose a size

Each run mounts a disk the size of your volume cap. Size it to fit:

* all uploaded datasets, custom models, and shared files, plus
* any additional files your runs write to `/volume`, plus
* about 20% headroom.

Checkpoints are managed separately and do not count against volume capacity. For details on checking usage and fixing `Disk quota exceeded` errors, see [Volume capacity](https://docs.primeintellect.ai/hosted-training/volume-capacity.md).

> [!WARNING]
>
> Deleting files inside a read-write shell removes them from the volume when the session ends. Check what you need to keep before removing data to free space.

### Check disk usage

```bash theme={null}
prime volumes du research
```

`prime volumes du` (CLI 0.13.0 or later) shows how much of the volume's saved contents is in use. It reads cloud storage, so a live run's or session's changes appear only after it ends and syncs.

## Make a volume bigger

```bash theme={null}
prime volumes expand research --size 2Ti
```

Volumes can grow up to `20Ti` but can't shrink. Runs and shells already going keep their old size. New ones get the new size.

Expanding doesn't change what you pay, because billing follows the data stored. It runs the same [wallet checks](#pricing) as creating a volume.

## Pricing

Volume storage costs **\$0.09 per GiB per month** (\$0.000125 per GiB per hour, with a month counted as 30 days), charged on the data stored.

* **You pay for stored data, not volume size.** A `5Ti` volume holding 100 GiB is billed for 100 GiB. An empty volume costs nothing, and expanding one doesn't change the price.
* **Billed hourly across all your volumes.** Each hour is charged on the data stored in every volume your team (or personal account) owns. Charges appear about two hours after the hour they cover.
* **Only saved data counts.** Billing follows the saved copy in cloud storage, the contents `prime volumes du` reports. A run's or shell's changes count once they sync.
* **Deleting data lowers the charge.** Delete files or volumes you no longer need; you stop paying for them once they're removed from cloud storage.
* **Team volumes bill to the team's wallet**; personal volumes bill to yours.
* Volume storage is separate from the [GPU-hours](https://docs.primeintellect.ai/hosted-training/billing.md) a training run uses.

| Data stored | Per month |
| - | - |
| 10 GiB | \$0.90 |
| 100 GiB | \$9.00 |
| 500 GiB | \$45.00 |
| 1 TiB | \$92.16 |
| 5 TiB | \$460.80 |

Creating or expanding a volume checks your wallet: you need a spendable balance, and you can't already be at your spend limit or a team-member spending limit. Otherwise the command fails with `You've reached your Spend Limit` or `Insufficient funds in the wallet`. Add funds or raise the limit in the [Billing dashboard](https://app.primeintellect.ai/dashboard/billing).

Track volume charges in the [Billing dashboard](https://app.primeintellect.ai/dashboard/billing).

## Delete a volume

> [!WARNING]
>
> Deleting a volume permanently deletes all datasets, custom models, and files stored on it.

```bash theme={null}
prime volumes delete research
```

Add `--yes` to skip the confirmation. Only team admins can delete team volumes.

You can't delete a volume while a run uses it, a shell is open on it, or an upload is running. Stop the run (`prime train stop <runId>`) or the shell (`prime volumes stop`), then try again. If the status shows `DELETE FAILED`, run `prime volumes delete` again.

## Troubleshooting

| Error | What it means | What to do |
| - | - | - |
| `SSH sessions need a cluster allocation or a team-owned cluster with shared storage, and this team has neither (on-demand capacity doesn't include SSH).` (for a personal account: `...a cluster allocation with shared storage, and this account has none...`) | Shells need a cluster your team owns. On-demand capacity doesn't include SSH, and personal accounts can't own clusters. | Use `put` and `get` instead. Until the newer wording ships, you may see the older message `no cluster assigned to you has ReadWriteMany storage, which an SSH session needs to stage the volume; ask Prime support for one`, which means the same thing. |
| `No on-demand gpu_type=<type> cluster has ReadWriteMany storage, which a --volume run needs. Try another GPU type, or run without --volume.` | On demand, that GPU type doesn't support volumes. | Choose another GPU type with `--gpu-type`, or run without `--volume`. |
| `volume '<name>' has an active read-write session (...); use --read-only, or end that session first` | Someone else has a read-write shell open. | Use `--read-only`, or ask them to end their session. |
| `volume '<name>' has a live read-write SSH session (...); put through that session or end it first` | You tried to upload while someone else has a read-write shell open. | Upload from inside that shell, or wait for it to end. |
| `an upload to volume '<name>' is in progress until <time>Z; retry after it finishes` | An upload is running. | Wait for it to finish. A stopped upload clears within 15 minutes. |
| `volume '<name>' is mounted by N live run(s)` or `has N active volume SSH session(s)` | You tried to delete a volume that's in use. | Stop the runs or shells, then delete again. |
| `runs/ holds run outputs and is read-only; put elsewhere.` | You tried to upload to `runs/`. | Upload to another folder, such as `datasets/`. |
| `volume '<name>' is in use by a run (...) that writes to it` or `is attached read-write by a run (...)` | A training run holds the writer lock. | Wait for the run and its final volume sync to finish. |
| `volume contents (...) exceed the volume size (...); run prime volumes expand` | The saved contents do not fit in the requested disk. | Expand the volume before starting another run or shell. |
| `No space left on device` (`Errno 28`) | The volume is too small for the data stored on it. | Stop the run, `prime volumes expand`, and start again. |
| `volumes can only grow` | The new size isn't bigger than the current one. | Choose a larger size, up to `20Ti`. |
| `Volume SSH session limit (20) reached` | Your team has 20 shells open. | End some with `prime volumes stop`. |
| `Permission denied (publickey)` | Your CLI key doesn't match your primary key. | Repeat [Set up your SSH key](#set-up-your-ssh-key). |
| `no SSH public key is configured for your account` | Your account has no SSH key. | Add one in the dashboard. |
