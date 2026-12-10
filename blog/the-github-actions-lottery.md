title: The GitHub Actions lottery
description: We ran the same job on GitHub’s runner again and again. Some runs got a disk about four times as fast as the others.
date: 2026-12-10
author: Alex Gaetano Padula
draft: true
---

I work with coding agents most of the day. They write code quickly, and they push often, so they also use a lot of CI. My GitHub Actions minutes went fast, and the runners felt slow.

Then it got worse. I needed to test on many platforms and devices, and hosted runners only cover some of them. I had hardware that could do the work, so I wrote Testpilot to run CI jobs on it.

Feeling slow is not evidence, so I measured it. I built the Linux kernel, Postgres and Go on GitHub’s runners and on a machine I rented from Google, and I wrote to the disk. One thing I found is that GitHub’s runner is not one machine. The same label gets you a different chip, and sometimes a different cloud.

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
