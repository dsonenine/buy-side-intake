# Stage 0 pin

Date: 2026-12-30 (EST)

## Disk

| When | `/` avail | Data volume avail |
|---|---|---|
| Before Stage 0 reclaim | 2.8 GiB | 2.8 GiB |
| After cache and installer reclaim | 29 GiB | 29 GiB |
| After Claude VM bundle removal | 44 GiB | 44 GiB |

Stage 0 done-when requires at least 40 GiB available. Current free space is 44 GiB.

Reclaimed: npm cache, pip cache, Homebrew cache, uv cache prune, Playwright cache, JetBrains cache, updater caches, Google caches, re-downloadable installer images in `~/Downloads`, and `~/Library/Application Support/Claude/vm_bundles` (11 GiB). Project trees, Desktop, Claude chat storage, and Hugging Face cache were left in place.

## Docker

| Field | Value |
|---|---|
| Engine | 29.10.2 |
| Boot test | `docker run --rm python:3.11-slim python -c 'print(1)'` printed `1` |
| Image digest | `python@sha256:460ebf263e489b10d56154d7e3f4380623a3dbbb28c1c71d49a0a9766864801d` |

## Prime CLI

| Field | Value |
|---|---|
| Version | 0.38.0 |
| User | Dylan Stapleton |
| Team | Personal Account |
| Username | `dstape` |
| GPU list | `prime train gpus` returned on-demand rows, including H100_80GB at $4.79/GPU-hr |

No API key is recorded in this file.

## Python

| Field | Value |
|---|---|
| Repo pin | 3.11 |
| Interpreter | 3.11.15 |

## GitHub

| Field | Value |
|---|---|
| Owner | `dsonenine` |
| URL | https://github.com/dsonenine/buy-side-intake |
| Visibility | public |
