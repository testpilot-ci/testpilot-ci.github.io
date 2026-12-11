title: Compiling the Linux kernel 3x faster than GitHub Actions
description: GitHub’s runner took 7 minutes or 10, depending on which chip I got. A machine I rented took 3. Here is every run.
date: 2026-12-10
author: Alex Gaetano Padula
data: data/compiling-linux-3x-faster-than-github-actions.csv
draft: true
---

I work with coding agents most of the day. They push often, so they use a lot of CI. I went through my GitHub Actions minutes, the runners felt slow, and I had many platforms and devices to test on. So I wrote Testpilot, which runs CI jobs on machines you choose.

Feeling slow isn't evidence, so I measured it. I made Testpilot, so read this with that in mind and run it yourself.

**The short version**

- A rented 8-core machine compiled the Linux kernel **3x faster** than GitHub’s runner, for **about a fifth of the cost** of GitHub’s paid one.
- With the same 4 cores it was still 1.2x to 1.6x faster.
- GitHub’s runner isn’t one machine. The same job took from 7 to 10 minutes, depending on which chip I got.

## How long you wait

Each bar is the middle run of at least four, and [every run is below](#every-run). Shorter is better.

<figure><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 342" role="img" aria-label="How long each took" font-family="Geist,system-ui,sans-serif" fill="none" stroke-linecap="round" stroke-linejoin="round"><text x="0.0" y="22.0" font-size="18" fill="#f5f5f5" text-anchor="start" font-weight="600">Building the Linux kernel</text><rect x="530" y="3" width="110" height="27" rx="13.5" fill="#262626"/><text x="585.0" y="22.0" font-size="15" fill="#fff" text-anchor="middle" >3.0x faster</text><text x="0.0" y="56.0" font-size="15" fill="#b5b5b5" text-anchor="start" >GitHub</text><path d="M92 38H526.0q4 0 4 4v18q0 4 -4 4H92Z" fill="#4a83d4"/><text x="542.0" y="56.0" font-size="15" fill="#fff" text-anchor="start" font-weight="600">8.9 min</text><text x="0.0" y="89.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Testpilot</text><path d="M92 71H233.7q4 0 4 4v18q0 4 -4 4H92Z" fill="#df7d52"/><text x="249.7" y="89.0" font-size="15" fill="#fff" text-anchor="start" font-weight="600">2.9 min</text><text x="0.0" y="144.0" font-size="18" fill="#f5f5f5" text-anchor="start" font-weight="600">Building and testing Postgres</text><rect x="530" y="125" width="110" height="27" rx="13.5" fill="#262626"/><text x="585.0" y="144.0" font-size="15" fill="#fff" text-anchor="middle" >2.3x faster</text><text x="0.0" y="178.0" font-size="15" fill="#b5b5b5" text-anchor="start" >GitHub</text><path d="M92 160H526.0q4 0 4 4v18q0 4 -4 4H92Z" fill="#4a83d4"/><text x="542.0" y="178.0" font-size="15" fill="#fff" text-anchor="start" font-weight="600">107 s</text><text x="0.0" y="211.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Testpilot</text><path d="M92 193H277.2q4 0 4 4v18q0 4 -4 4H92Z" fill="#df7d52"/><text x="293.2" y="211.0" font-size="15" fill="#fff" text-anchor="start" font-weight="600">46 s</text><text x="0.0" y="266.0" font-size="18" fill="#f5f5f5" text-anchor="start" font-weight="600">Building Go</text><rect x="530" y="247" width="110" height="27" rx="13.5" fill="#262626"/><text x="585.0" y="266.0" font-size="15" fill="#fff" text-anchor="middle" >1.8x faster</text><text x="0.0" y="300.0" font-size="15" fill="#b5b5b5" text-anchor="start" >GitHub</text><path d="M92 282H526.0q4 0 4 4v18q0 4 -4 4H92Z" fill="#4a83d4"/><text x="542.0" y="300.0" font-size="15" fill="#fff" text-anchor="start" font-weight="600">90 s</text><text x="0.0" y="333.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Testpilot</text><path d="M92 315H331.8q4 0 4 4v18q0 4 -4 4H92Z" fill="#df7d52"/><text x="347.8" y="333.0" font-size="15" fill="#fff" text-anchor="start" font-weight="600">50 s</text></svg></figure>

GitHub’s runner has 4 cores and mine has 8. That isn’t a fair fight, and it’s the point. With GitHub you get the machine you’re given. With your own you choose.

Here is the fair fight, with 4 cores and 16 GB of memory on both.

| | GitHub | Testpilot | |
|---|---|---|---|
| Linux kernel | 532 s | 326 s | 1.6x faster |
| Postgres | 107 s | 72 s | 1.5x faster |
| Go | 90 s | 75 s | 1.2x faster |

Some of this is a newer chip. The rest I can’t explain from these tests alone.

## Not one machine

When you ask GitHub for a runner, you ask for a label such as `ubuntu-24.04`. The label doesn’t say which chip you get. I wrote it down each time, and building the kernel found five.

<figure><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 189" role="img" aria-label="linux, on each chip" font-family="Geist,system-ui,sans-serif" fill="none" stroke-linecap="round" stroke-linejoin="round"><text x="0.0" y="22.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Intel Xeon 6975P-C</text><path d="M190 4H414.0q4 0 4 4v18q0 4 -4 4H190Z" fill="#4a83d4"/><text x="430.0" y="22.0" font-size="15" fill="#fff" text-anchor="start" font-weight="600">6.9 min</text><text x="0.0" y="59.0" font-size="15" fill="#b5b5b5" text-anchor="start" >AMD EPYC 9V74</text><path d="M190 41H431.1q4 0 4 4v18q0 4 -4 4H190Z" fill="#4a83d4"/><text x="447.1" y="59.0" font-size="15" fill="#fff" text-anchor="start" font-weight="600">7.5 min</text><text x="0.0" y="96.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Intel Xeon 8573C</text><path d="M190 78H482.7q4 0 4 4v18q0 4 -4 4H190Z" fill="#4a83d4"/><text x="498.7" y="96.0" font-size="15" fill="#fff" text-anchor="start" font-weight="600">9.0 min</text><text x="0.0" y="133.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Intel Xeon 8370C</text><path d="M190 115H517.6q4 0 4 4v18q0 4 -4 4H190Z" fill="#4a83d4"/><text x="533.6" y="133.0" font-size="15" fill="#fff" text-anchor="start" font-weight="600">10.1 min</text><text x="0.0" y="170.0" font-size="15" fill="#b5b5b5" text-anchor="start" >AMD EPYC 7763</text><path d="M190 152H526.0q4 0 4 4v18q0 4 -4 4H190Z" fill="#4a83d4"/><text x="542.0" y="170.0" font-size="15" fill="#fff" text-anchor="start" font-weight="600">10.3 min</text></svg></figure>

The fastest run took 407 seconds and the slowest took 631. Nothing changed but the machine. If you’ve ever wondered why CI was slow today, this may be why.

My machine’s five runs were all within a second of each other.

It isn’t only the chip. GitHub now runs these jobs on both Amazon’s cloud and Microsoft’s. Writing a gigabyte to the disk in small pieces took 8 to 10 seconds on one and 33 to 34 on the other. My machine took 3, as its disk is inside it. Builds barely use the disk, so I wouldn’t choose a runner for this.

## More cores, less waiting

<figure><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 390" role="img" aria-label="linux, with more cores" font-family="Geist,system-ui,sans-serif" fill="none" stroke-linecap="round" stroke-linejoin="round"><text x="0.0" y="12.0" font-size="13" fill="#b5b5b5" text-anchor="start" >Minutes to build</text><path d="M44.0 340.0L470.0 340.0" stroke="#262626" /><text x="34.0" y="344.0" font-size="13" fill="#b5b5b5" text-anchor="end" >0</text><path d="M44.0 231.4L470.0 231.4" stroke="#262626" /><text x="34.0" y="235.4" font-size="13" fill="#b5b5b5" text-anchor="end" >5</text><path d="M44.0 122.8L470.0 122.8" stroke="#262626" /><text x="34.0" y="126.8" font-size="13" fill="#b5b5b5" text-anchor="end" >10</text><text x="44.0" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >1</text><text x="104.9" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >2</text><text x="165.7" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >3</text><text x="226.6" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >4</text><text x="287.4" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >5</text><text x="348.3" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >6</text><text x="409.1" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >7</text><text x="470.0" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >8</text><text x="44.0" y="384.0" font-size="13" fill="#b5b5b5" text-anchor="start" >Cores the machine has</text><path d="M226.6 147.5" stroke="#4a83d4" stroke-width="2"/><circle cx="226.6" cy="147.5" r="5" fill="#4a83d4" stroke="#000" stroke-width="1.5"><title>GitHub, 4 cores, 8.9 min</title></circle><path d="M44.0 39.4 L104.9 114.2 L165.7 205.5 L226.6 222.1 L348.3 258.0 L470.0 276.0" stroke="#df7d52" stroke-width="2"/><circle cx="470.0" cy="276.0" r="5" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 8 cores, 2.9 min</title></circle><circle cx="348.3" cy="258.0" r="5" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 6 cores, 3.8 min</title></circle><circle cx="104.9" cy="114.2" r="5" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 2 cores, 10.4 min</title></circle><circle cx="226.6" cy="222.1" r="5" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 4 cores, 5.4 min</title></circle><circle cx="44.0" cy="39.4" r="5" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 1 cores, 13.8 min</title></circle><circle cx="165.7" cy="205.5" r="5" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 3 cores, 6.2 min</title></circle><text x="238.6" y="152.5" font-size="14" fill="#f5f5f5" text-anchor="start" >GitHub, 8.9 min</text><text x="482.0" y="281.0" font-size="14" fill="#f5f5f5" text-anchor="start" >Testpilot, 2.9 min</text></svg></figure>

From 4 cores to 8, the kernel build went from 5.4 minutes to 2.9. GitHub rents bigger machines too, at higher prices.

## What it costs

GitHub charges $0.012 a minute for its paid 4-core runner, and rounds up. I tested the free one, and if the paid one is as fast, a kernel build costs about 11 cents. The machine I rented lists for up to $0.46 an hour, so the same build costs about 2 cents.

That’s only while it’s building. Left on all month, the same machine costs over $300. You save if you keep it busy, turn it off, or use hardware you already own.

## When GitHub is the better choice

- **Your project is public.** GitHub’s standard runners are free, and that’s hard to beat.
- **You have few jobs.** A small bill isn’t worth a machine to look after.
- **You want nothing to maintain.** Testpilot’s images need a rebuild about once a month.

## How I tested

GitHub’s numbers are from 15 runs of each test, and mine are from 2 to 5 at each number of cores. Both ran Ubuntu 24.04 and GCC 13.3. I built Linux 6.12.1 with its default settings, PostgreSQL 17.2 with its tests, and Go 1.23.4, and timed only the build. Mine ran on an AMD EPYC 9B45, a `c4d-standard-8-lssd` from Google.

There are differences I couldn’t remove. Testpilot ran jobs in containers and GitHub uses virtual machines. My 4-core tests had the rest of an 8-core machine sitting idle. GitHub sets up its disk to be faster and less safe in a crash, which helps GitHub.

## Every run

Nothing is averaged away. These are all 102 runs, with the fastest first.

**GitHub**

| Test | Chip | Seconds, every run |
|---|---|---|
| Linux kernel | AMD EPYC 7763 | 610.3, 631.1 |
| Linux kernel | AMD EPYC 9V74 | 447.4 |
| Linux kernel | Intel Xeon 6975P-C | 406.8, 409.6, 416.2, 416.6, 421.4 |
| Linux kernel | Intel Xeon Platinum 8370C | 600.7, 610.0 |
| Linux kernel | Intel Xeon Platinum 8573C | 460.8, 531.8, 541.6, 554.3, 571.5 |
| Postgres | AMD EPYC 7763 | 130.9, 134.1, 134.2, 146.6 |
| Postgres | AMD EPYC 9V45 | 103.7, 106.8 |
| Postgres | AMD EPYC 9V74 | 106.3, 109.4, 128.7 |
| Postgres | Intel Xeon 6975P-C | 96.7, 100.1, 102.9, 106.2, 106.3 |
| Postgres | Intel Xeon Platinum 8573C | 127.5 |
| Go | AMD EPYC 7763 | 131.3, 133.4, 134.5, 136.2 |
| Go | AMD EPYC 9V74 | 103.7 |
| Go | Intel Xeon 6975P-C | 85.7, 87.2, 87.5, 88.0, 88.6, 88.8, 88.8, 89.8, 89.8, 90.4 |
| Disk | AMD EPYC 7763 | 33.4 |
| Disk | AMD EPYC 9V45 | 34.0, 34.2 |
| Disk | AMD EPYC 9V74 | 33.4, 34.0, 34.0, 34.2, 34.3 |
| Disk | Intel Xeon 6975P-C | 8.1, 8.6, 8.7, 8.8, 8.9, 8.9, 9.6 |

**Testpilot**

| Test | Cores | Seconds, every run |
|---|---|---|
| Linux kernel | 1 core | 829.6, 831.4 |
| Linux kernel | 2 cores | 623.3, 624.4 |
| Linux kernel | 3 cores | 371.2, 371.8 |
| Linux kernel | 4 cores | 325.4, 326.1 |
| Linux kernel | 6 cores | 226.2, 227.0 |
| Linux kernel | 8 cores | 176.3, 176.3, 176.9, 177.0, 177.3 |
| Postgres | 4 cores | 72.4, 72.5, 72.6, 72.7 |
| Postgres | 8 cores | 46.1, 46.1, 46.1, 46.2, 46.2 |
| Go | 4 cores | 75.0, 75.1, 75.1, 75.5 |
| Go | 8 cores | 49.7, 49.8, 50.1, 50.1 |
| Disk | 4 cores | 3.3, 3.3, 3.3, 3.3, 3.3 |
| Disk | 8 cores | 3.3, 3.3, 3.3, 3.3, 3.3 |

Get them as a [spreadsheet](data/compiling-linux-3x-faster-than-github-actions.csv), or with [what the machine was doing each second](data/compiling-linux-3x-faster-than-github-actions.jsonl). The logs are on GitHub too, for the [first](https://github.com/testpilot-ci/runway/actions/runs/48651628808) and [second](https://github.com/testpilot-ci/runway/actions/runs/48658808003) set of runs.

I left out my first runs on Testpilot. I’d set its machine up with a slow disk, so I stopped and started over on a new one. One other run was cut short when I restarted Testpilot by mistake.

## Run it yourself

The tool is called benchtunnel. Adding your own test takes one small script.

```sh
git clone https://github.com/testpilot-ci/benchtunnel
cd benchtunnel
./benchtunnel run linux --runs 5
```

If you get different numbers, I’d like to see them.
