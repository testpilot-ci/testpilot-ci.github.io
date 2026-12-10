title: The GitHub Actions lottery
description: We ran the same job on GitHub’s runner again and again. Some runs got a disk about four times as fast as the others.
date: 2026-12-10
author: Alex Gaetano Padula
draft: true
---

> Your story goes here, about the day GitHub Actions became the bottleneck.

## The same label, a different machine

When you ask GitHub for a runner, you ask for a label such as `ubuntu-24.04`. The label says nothing about which chip you get, so we wrote it down each time.

| Chip | Disk test | Building Go |
|---|---|---|
| Intel Xeon 6975P-C | 8 to 9 seconds | 88 to 90 seconds |
| AMD EPYC | 33 to 34 seconds | 104 to 136 seconds |

These are early numbers, from five runs of each.

## Run it yourself

```sh
./benchtunnel run linux --cores 1,2,4,8 --runs 5
```
