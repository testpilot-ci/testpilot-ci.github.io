title: Compiling the Linux kernel 3x faster than GitHub Actions
description: GitHub’s runner took 7 minutes or 10, depending on which chip I got. A machine I rented took 3. Here is every run.
date: 2026-12-10
author: Alex Gaetano Padula
website: https://alexpadula.com
image: compiling-linux-3x-faster-than-github-actions.jpg
data: data/compiling-linux-3x-faster-than-github-actions.csv
---

I work with coding agents most of the day. They push often, so they use a lot of [CI](https://en.wikipedia.org/wiki/Continuous_integration). I went through my GitHub Actions minutes, the runners felt slow, and I had many platforms and devices to test on. So I wrote [Testpilot](https://testpilot.ci/), which runs CI jobs on machines you choose.

Feeling slow isn’t evidence, so I measured it. Keep in mind that I made one of the two things I’m comparing. Everything you need to check me is at the end.

**The short version**

- A rented 8-core machine compiled the Linux kernel **3x faster** than GitHub’s runner, for **about a fifth of the cost** of GitHub’s paid one.
- With the same 4 cores it was still 1.2x to 1.6x faster.
- GitHub’s runner isn’t one machine. The same job took from 7 to 10 minutes, depending on which chip I got.

## How long you wait

Each bar is the middle run of at least four, and [every run is at the end](#every-run). Shorter is better.

<figure><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 388" role="img" aria-label="How long each took" font-family="Geist,system-ui,sans-serif" fill="none" stroke-linecap="round" stroke-linejoin="round"><defs><linearGradient id="green"><stop offset="0" stop-color="#0a241b"/><stop offset="0.45" stop-color="#08872b"/><stop offset="0.8" stop-color="#0fbf3e"/><stop offset="1" stop-color="#5fed83"/></linearGradient><linearGradient id="sunrise"><stop offset="0" stop-color="#1a1445"/><stop offset="0.28" stop-color="#5b2aa0"/><stop offset="0.56" stop-color="#c23f86"/><stop offset="0.78" stop-color="#f08a5d"/><stop offset="0.93" stop-color="#ffd9a0"/><stop offset="1" stop-color="#fff8ea"/></linearGradient><linearGradient id="glass" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".34"/><stop offset=".42" stop-color="#fff" stop-opacity="0"/><stop offset=".42" stop-opacity="0"/><stop offset="1" stop-opacity=".2"/></linearGradient></defs><text x="0.0" y="22.0" font-size="18" fill="#f5f5f5" text-anchor="start" font-weight="600">Building the Linux kernel</text><rect x="530" y="3" width="110" height="27" rx="13.5" fill="#262626"/><text x="585.0" y="22.0" font-size="15" fill="#fff" text-anchor="middle" >3.0x faster</text><text x="0.0" y="58.0" font-size="15" fill="#b5b5b5" text-anchor="start" >GitHub</text><rect x="92" y="38" width="464.0" height="30" rx="6" fill="#111"/><rect x="92" y="38" width="464.0" height="30" rx="6" fill="url(#green)"/><rect x="92" y="38" width="464.0" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="58.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">8.9 min</text><text x="0.0" y="98.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Testpilot</text><rect x="92" y="78" width="464.0" height="30" rx="6" fill="#111"/><rect x="92" y="78" width="154.3" height="30" rx="6" fill="url(#sunrise)"/><rect x="92" y="78" width="154.3" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="98.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">2.9 min</text><text x="0.0" y="162.0" font-size="18" fill="#f5f5f5" text-anchor="start" font-weight="600">Building and testing Postgres</text><rect x="530" y="143" width="110" height="27" rx="13.5" fill="#262626"/><text x="585.0" y="162.0" font-size="15" fill="#fff" text-anchor="middle" >2.3x faster</text><text x="0.0" y="198.0" font-size="15" fill="#b5b5b5" text-anchor="start" >GitHub</text><rect x="92" y="178" width="464.0" height="30" rx="6" fill="#111"/><rect x="92" y="178" width="464.0" height="30" rx="6" fill="url(#green)"/><rect x="92" y="178" width="464.0" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="198.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">107 s</text><text x="0.0" y="238.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Testpilot</text><rect x="92" y="218" width="464.0" height="30" rx="6" fill="#111"/><rect x="92" y="218" width="200.4" height="30" rx="6" fill="url(#sunrise)"/><rect x="92" y="218" width="200.4" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="238.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">46 s</text><text x="0.0" y="302.0" font-size="18" fill="#f5f5f5" text-anchor="start" font-weight="600">Building Go</text><rect x="530" y="283" width="110" height="27" rx="13.5" fill="#262626"/><text x="585.0" y="302.0" font-size="15" fill="#fff" text-anchor="middle" >1.8x faster</text><text x="0.0" y="338.0" font-size="15" fill="#b5b5b5" text-anchor="start" >GitHub</text><rect x="92" y="318" width="464.0" height="30" rx="6" fill="#111"/><rect x="92" y="318" width="464.0" height="30" rx="6" fill="url(#green)"/><rect x="92" y="318" width="464.0" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="338.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">90 s</text><text x="0.0" y="378.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Testpilot</text><rect x="92" y="358" width="464.0" height="30" rx="6" fill="#111"/><rect x="92" y="358" width="257.5" height="30" rx="6" fill="url(#sunrise)"/><rect x="92" y="358" width="257.5" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="378.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">50 s</text></svg></figure>

GitHub’s runner has 4 cores and mine has 8. That isn’t a fair fight, and it’s the point. With GitHub you get the machine you’re given. With [your own](https://docs.github.com/en/actions/concepts/runners/self-hosted-runners) you choose.

Here is the fair fight, with 4 cores and 16 GB of memory on both.

| | GitHub | Testpilot | |
|---|---|---|---|
| Linux kernel | 532 s | 326 s | 1.6x faster |
| Postgres | 107 s | 73 s | 1.5x faster |
| Go | 90 s | 75 s | 1.2x faster |

GitHub’s runner was usually on an older chip than mine. Against the best chip it gave me, I was still 1.2x to 1.4x faster.

Your own machine isn’t faster just because it’s yours. I first tried an older one from Google, and it was slower than GitHub.

## Not one machine

When you ask GitHub for a runner, you ask for a label such as `ubuntu-24.04`. The label doesn’t say which chip you get. I wrote it down each time, and building the kernel found five. Each bar is the middle run on that chip, and some came up only once or twice.

<figure><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 198" role="img" aria-label="linux, on each chip" font-family="Geist,system-ui,sans-serif" fill="none" stroke-linecap="round" stroke-linejoin="round"><defs><linearGradient id="green"><stop offset="0" stop-color="#0a241b"/><stop offset="0.45" stop-color="#08872b"/><stop offset="0.8" stop-color="#0fbf3e"/><stop offset="1" stop-color="#5fed83"/></linearGradient><linearGradient id="sunrise"><stop offset="0" stop-color="#1a1445"/><stop offset="0.28" stop-color="#5b2aa0"/><stop offset="0.56" stop-color="#c23f86"/><stop offset="0.78" stop-color="#f08a5d"/><stop offset="0.93" stop-color="#ffd9a0"/><stop offset="1" stop-color="#fff8ea"/></linearGradient><linearGradient id="glass" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".34"/><stop offset=".42" stop-color="#fff" stop-opacity="0"/><stop offset=".42" stop-opacity="0"/><stop offset="1" stop-opacity=".2"/></linearGradient></defs><text x="0.0" y="24.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Intel Xeon 6975P-C</text><rect x="180" y="4" width="376.0" height="30" rx="6" fill="#111"/><rect x="180" y="4" width="252.1" height="30" rx="6" fill="url(#green)"/><rect x="180" y="4" width="252.1" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="24.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">6.9 min</text><text x="0.0" y="64.0" font-size="15" fill="#b5b5b5" text-anchor="start" >AMD EPYC 9V74</text><rect x="180" y="44" width="376.0" height="30" rx="6" fill="#111"/><rect x="180" y="44" width="271.0" height="30" rx="6" fill="url(#green)"/><rect x="180" y="44" width="271.0" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="64.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">7.5 min</text><text x="0.0" y="104.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Intel Xeon 8573C</text><rect x="180" y="84" width="376.0" height="30" rx="6" fill="#111"/><rect x="180" y="84" width="328.1" height="30" rx="6" fill="url(#green)"/><rect x="180" y="84" width="328.1" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="104.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">9.0 min</text><text x="0.0" y="144.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Intel Xeon 8370C</text><rect x="180" y="124" width="376.0" height="30" rx="6" fill="#111"/><rect x="180" y="124" width="366.7" height="30" rx="6" fill="url(#green)"/><rect x="180" y="124" width="366.7" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="144.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">10.1 min</text><text x="0.0" y="184.0" font-size="15" fill="#b5b5b5" text-anchor="start" >AMD EPYC 7763</text><rect x="180" y="164" width="376.0" height="30" rx="6" fill="#111"/><rect x="180" y="164" width="376.0" height="30" rx="6" fill="url(#green)"/><rect x="180" y="164" width="376.0" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="184.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">10.3 min</text></svg></figure>

The fastest run took 407 seconds and the slowest took 631. The work was the same each time. If you’ve ever wondered why CI was slow today, this may be why.

My machine’s five runs, on all 8 cores, were within about a second of each other.

It isn’t only the chip. GitHub [now runs these jobs](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners) on both Amazon’s cloud and Microsoft’s. Writing a gigabyte to the disk in small pieces took 8 to 10 seconds on some runners and 33 to 34 on others. My machine took 3, as its disk is inside it. These builds barely use the disk, so I wouldn’t choose a runner for this.

## More cores, less waiting

<figure><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 390" role="img" aria-label="linux, with more cores" font-family="Geist,system-ui,sans-serif" fill="none" stroke-linecap="round" stroke-linejoin="round"><text x="0.0" y="12.0" font-size="13" fill="#b5b5b5" text-anchor="start" >Minutes to build</text><path d="M44.0 340.0L470.0 340.0" stroke="#262626" /><text x="34.0" y="344.0" font-size="13" fill="#b5b5b5" text-anchor="end" >0</text><path d="M44.0 231.4L470.0 231.4" stroke="#262626" /><text x="34.0" y="235.4" font-size="13" fill="#b5b5b5" text-anchor="end" >5</text><path d="M44.0 122.8L470.0 122.8" stroke="#262626" /><text x="34.0" y="126.8" font-size="13" fill="#b5b5b5" text-anchor="end" >10</text><text x="44.0" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >1</text><text x="104.9" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >2</text><text x="165.7" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >3</text><text x="226.6" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >4</text><text x="287.4" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >5</text><text x="348.3" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >6</text><text x="409.1" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >7</text><text x="470.0" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >8</text><text x="44.0" y="384.0" font-size="13" fill="#b5b5b5" text-anchor="start" >Cores the machine has</text><path d="M226.6 147.5" stroke="#0fbf3e" stroke-width="2"/><circle cx="226.6" cy="147.5" r="5" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 4 cores, 8.9 min</title></circle><path d="M44.0 39.4 L104.9 114.2 L165.7 205.5 L226.6 222.2 L348.3 258.0 L470.0 276.0" stroke="#df7d52" stroke-width="2"/><circle cx="104.9" cy="114.2" r="5" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 2 cores, 10.4 min</title></circle><circle cx="348.3" cy="258.0" r="5" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 6 cores, 3.8 min</title></circle><circle cx="470.0" cy="276.0" r="5" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 8 cores, 2.9 min</title></circle><circle cx="165.7" cy="205.5" r="5" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 3 cores, 6.2 min</title></circle><circle cx="44.0" cy="39.4" r="5" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 1 cores, 13.8 min</title></circle><circle cx="226.6" cy="222.2" r="5" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 4 cores, 5.4 min</title></circle><text x="238.6" y="152.5" font-size="14" fill="#f5f5f5" text-anchor="start" >GitHub, 8.9 min</text><text x="482.0" y="281.0" font-size="14" fill="#f5f5f5" text-anchor="start" >Testpilot, 2.9 min</text></svg></figure>

From 4 cores to 8, the kernel build went from 5.4 minutes to 2.9. GitHub’s free runner stops at 4. It sells [bigger ones](https://docs.github.com/en/actions/reference/runners/larger-runners), which I didn’t test.

## What it costs

GitHub [charges](https://docs.github.com/en/billing/reference/actions-runner-pricing) $0.012 a minute for its paid 4-core runner, and rounds up. I tested the free one. If the paid one is as fast, a kernel build costs about 11 cents. The machine I rented costs about $0.46 an hour, so the same build costs about 2 cents.

That’s only while it’s building. Left on all month, the same machine costs over $300. You save if you keep it busy, turn it off, or use hardware you already own.

## When GitHub’s runner is the better choice

- **Your project is public.** GitHub’s standard runners are free, and that’s hard to beat.
- **You have few jobs.** A small bill isn’t worth a machine to look after.
- **You want nothing to maintain.** Testpilot’s images need a rebuild about once a month.

## How I tested

With 4 cores, GitHub’s numbers are from 15 runs of each test and mine are from 5. The chart of cores has 2 runs of mine at each other number, and 5 at 8 cores. A core here is what clouds call a vCPU, which on my machine is half of a real one.

Both ran Ubuntu 24.04 and GCC 13.3. I built [Linux 6.12.1](https://cdn.kernel.org/pub/linux/kernel/v6.x/linux-6.12.1.tar.xz) with its default settings, [PostgreSQL 17.2](https://www.postgresql.org/docs/release/17.2/) with its tests, and [Go 1.23.4](https://go.dev/doc/devel/release#go1.23.4). Every build was clean, with nothing cached from an earlier one. I timed only that, not the download or the wait for a runner. Mine was [Testpilot 0.8.0](https://github.com/testpilot-ci/testpilot/releases/tag/v0.8.0) on a [`c4d-standard-8-lssd`](https://docs.cloud.google.com/compute/docs/general-purpose-machines) from Google.

Some differences I couldn’t remove. Testpilot ran its jobs in containers, and GitHub uses virtual machines. My machine did one job at a time, so in the 4-core tests its other cores sat idle. GitHub’s disk is set up to be faster and less safe in a crash, which helps GitHub.

## Every run

These are all 132 runs, even the ones I got wrong. Times are in seconds, and the list scrolls.

<div class="runs" tabindex="0" role="region" aria-label="Every run" markdown="1">

**GitHub**

| Test | Chip | Cores | Seconds |
|---|---|---|---|
| Linux kernel | Intel Xeon 6975P-C | 1 | 973.7, 982.5 |
| Linux kernel | Intel Xeon 8573C | 1 | 1126.8 |
| Linux kernel | AMD EPYC 7763 | 2 | 1205.4 |
| Linux kernel | Intel Xeon 6975P-C | 2 | 787.4 |
| Linux kernel | Intel Xeon 8573C | 2 | 909.0 |
| Linux kernel | AMD EPYC 9V74 | 3 | 551.2 |
| Linux kernel | Intel Xeon 6975P-C | 3 | 462.1, 467.0 |
| Linux kernel | AMD EPYC 7763 | 4 | 610.3, 631.1 |
| Linux kernel | AMD EPYC 9V74 | 4 | 447.4 |
| Linux kernel | Intel Xeon 6975P-C | 4 | 406.8, 409.6, 416.2, 416.6, 421.4 |
| Linux kernel | Intel Xeon 8370C | 4 | 600.7, 610.0 |
| Linux kernel | Intel Xeon 8573C | 4 | 460.8, 531.8, 541.6, 554.3, 571.5 |
| Postgres | AMD EPYC 7763 | 4 | 130.9, 134.1, 134.2, 146.6 |
| Postgres | AMD EPYC 9V45 | 4 | 103.7, 106.8 |
| Postgres | AMD EPYC 9V74 | 4 | 106.3, 109.4, 128.7 |
| Postgres | Intel Xeon 6975P-C | 4 | 96.7, 100.1, 102.9, 106.2, 106.3 |
| Postgres | Intel Xeon 8573C | 4 | 127.5 |
| Go | AMD EPYC 7763 | 4 | 131.3, 133.4, 134.5, 136.2 |
| Go | AMD EPYC 9V74 | 4 | 103.7 |
| Go | Intel Xeon 6975P-C | 4 | 85.7, 87.2, 87.5, 88.0, 88.6, 88.8, 88.8, 89.8, 89.8, 90.4 |
| Disk | AMD EPYC 7763 | 4 | 33.4 |
| Disk | AMD EPYC 9V45 | 4 | 34.0, 34.2 |
| Disk | AMD EPYC 9V74 | 4 | 33.4, 34.0, 34.0, 34.2, 34.3 |
| Disk | Intel Xeon 6975P-C | 4 | 8.1, 8.6, 8.7, 8.8, 8.9, 8.9, 9.6 |

**Testpilot**

| Test | Chip | Cores | Seconds |
|---|---|---|---|
| Linux kernel | AMD EPYC 9B45 | 1 | 829.6, 831.4 |
| Linux kernel | AMD EPYC 9B45 | 2 | 623.3, 624.4 |
| Linux kernel | AMD EPYC 9B45 | 3 | 371.2, 371.8 |
| Linux kernel | AMD EPYC 9B45 | 4 | 325.2, 325.4, 325.4, 326.0, 326.1 |
| Linux kernel | AMD EPYC 9B45 | 6 | 226.2, 227.0 |
| Linux kernel | AMD EPYC 9B45 | 8 | 176.3, 176.3, 176.9, 177.0, 177.3 |
| Postgres | AMD EPYC 9B45 | 4 | 72.5, 72.6, 72.6, 72.6, 72.7 |
| Postgres | AMD EPYC 9B45 | 8 | 46.1, 46.1, 46.1, 46.2, 46.2 |
| Go | AMD EPYC 9B45 | 4 | 75.0, 75.1, 75.1, 75.3, 75.5 |
| Go | AMD EPYC 9B45 | 8 | 49.7, 49.8, 49.8, 50.1, 50.1 |
| Disk | AMD EPYC 9B45 | 4 | 3.3, 3.3, 3.3, 3.3, 3.3 |
| Disk | AMD EPYC 9B45 | 8 | 3.3, 3.3, 3.3, 3.3, 3.3 |

**Testpilot on an older machine, which I replaced**

| Test | Chip | Cores | Seconds |
|---|---|---|---|
| Linux kernel | AMD EPYC 7B13 | 4 | 577.5 |
| Postgres | AMD EPYC 7B13 | 4 | 123.2, 123.4, 123.7, 123.7 |
| Go | AMD EPYC 7B13 | 4 | 121.7, 121.8 |
| Disk | AMD EPYC 7B13 | 4 | 55.7 |

**Testpilot with its disk set up badly, which was my mistake**

| Test | Chip | Cores | Seconds |
|---|---|---|---|
| Linux kernel | AMD EPYC 9B45 | 4 | 341.9, 343.2, 343.7 |
| Postgres | AMD EPYC 9B45 | 4 | 76.3, 76.6 |
| Go | AMD EPYC 9B45 | 4 | 80.3 |
| Disk | AMD EPYC 9B45 | 4 | 78.1 |

</div>

Get them as a [spreadsheet](data/compiling-linux-3x-faster-than-github-actions.csv), or with [what the machine did each second](data/compiling-linux-3x-faster-than-github-actions.jsonl). GitHub has the logs of [most of these runs](https://github.com/testpilot-ci/runway/actions/runs/48658808003), and I cut short [an earlier set](https://github.com/testpilot-ci/runway/actions/runs/48651628808) once I saw the disk was wrong.

## Run it yourself

The tool is called [benchtunnel](https://github.com/testpilot-ci/benchtunnel). Adding your own test takes one small script.

```sh
git clone https://github.com/testpilot-ci/benchtunnel
cd benchtunnel
./benchtunnel run linux --runs 5
```

If something doesn’t work, please [file an issue](https://github.com/testpilot-ci/benchtunnel/issues).

<div class="try">
<p>Any machine can run your CI. Testpilot is free and open source.</p>
<a class="btn solid" href="../docs.html">Get started</a>
<a class="btn star" href="https://github.com/testpilot-ci/testpilot"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M11 4l2.35 4.76 5.25.77-3.8 3.7.9 5.23L11 16l-4.700 2.460.9-5.230-3.800-3.700 5.250-.770z"/><path d="M20 1l.7 2.300L23 4l-2.300.7L20 7l-.7-2.300L17 4l2.300-.7z"/><path d="M20.500 17l.5 1.500 1.500.5-1.500.5-.5 1.500-.5-1.500-1.500-.5 1.500-.5z"/></svg>Star on GitHub</a>
</div>
