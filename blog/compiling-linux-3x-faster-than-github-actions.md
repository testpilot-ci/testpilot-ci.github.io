title: Compiling the Linux kernel 3x faster than GitHub Actions
description: GitHub’s runner took 7 minutes or 10, depending on which chip I got. A machine I rented took 3. Here is every run.
date: 2026-12-10
author: Alex Gaetano Padula
website: https://alexpadula.com
image: compiling-linux-3x-faster-than-github-actions.jpg
data: data/compiling-linux-3x-faster-than-github-actions.csv
---

I work with coding agents most of the day. They push often, so they use a lot of [CI](https://en.wikipedia.org/wiki/Continuous_integration). I went through my GitHub Actions minutes, the runners felt slow, and I had many platforms and devices to test on. So I wrote [Testpilot](https://testpilot.ci/), which runs CI jobs on machines you choose.

Feeling slow isn’t evidence, so I measured it. I made one of the two things I’m comparing, so [every run](#every-run) is at the end for you to check.

**The short version**

- A rented 8-core machine compiled the Linux kernel **3x faster** than GitHub’s runner, for **about a fifth of the cost** of GitHub’s paid one.
- With the same 4 cores it was still 1.2x to 1.6x faster.
- GitHub’s runner isn’t one machine. The same job took from 7 to 10 minutes, depending on which chip I got.

## How long you wait

Each bar is the middle run. Shorter is better.

<figure><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 388" role="img" aria-label="How long each took" font-family="Geist,system-ui,sans-serif" fill="none" stroke-linecap="round" stroke-linejoin="round"><defs><linearGradient id="green"><stop offset="0" stop-color="#0a241b"/><stop offset="0.45" stop-color="#08872b"/><stop offset="0.8" stop-color="#0fbf3e"/><stop offset="1" stop-color="#5fed83"/></linearGradient><linearGradient id="sunrise"><stop offset="0" stop-color="#1a1445"/><stop offset="0.28" stop-color="#5b2aa0"/><stop offset="0.56" stop-color="#c23f86"/><stop offset="0.78" stop-color="#f08a5d"/><stop offset="0.93" stop-color="#ffd9a0"/><stop offset="1" stop-color="#fff8ea"/></linearGradient><linearGradient id="glass" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".34"/><stop offset=".42" stop-color="#fff" stop-opacity="0"/><stop offset=".42" stop-opacity="0"/><stop offset="1" stop-opacity=".2"/></linearGradient></defs><text x="0.0" y="22.0" font-size="18" fill="#f5f5f5" text-anchor="start" font-weight="600">Building the Linux kernel</text><rect x="530" y="3" width="110" height="27" rx="13.5" fill="#262626"/><text x="585.0" y="22.0" font-size="15" fill="#fff" text-anchor="middle" >3.0x faster</text><text x="0.0" y="58.0" font-size="15" fill="#b5b5b5" text-anchor="start" >GitHub</text><rect x="92" y="38" width="464.0" height="30" rx="6" fill="#111"/><rect x="92" y="38" width="464.0" height="30" rx="6" fill="url(#green)"/><rect x="92" y="38" width="464.0" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="58.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">8.9 min</text><text x="0.0" y="98.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Testpilot</text><rect x="92" y="78" width="464.0" height="30" rx="6" fill="#111"/><rect x="92" y="78" width="154.3" height="30" rx="6" fill="url(#sunrise)"/><rect x="92" y="78" width="154.3" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="98.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">2.9 min</text><text x="0.0" y="162.0" font-size="18" fill="#f5f5f5" text-anchor="start" font-weight="600">Building and testing Postgres</text><rect x="530" y="143" width="110" height="27" rx="13.5" fill="#262626"/><text x="585.0" y="162.0" font-size="15" fill="#fff" text-anchor="middle" >2.3x faster</text><text x="0.0" y="198.0" font-size="15" fill="#b5b5b5" text-anchor="start" >GitHub</text><rect x="92" y="178" width="464.0" height="30" rx="6" fill="#111"/><rect x="92" y="178" width="464.0" height="30" rx="6" fill="url(#green)"/><rect x="92" y="178" width="464.0" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="198.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">107 s</text><text x="0.0" y="238.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Testpilot</text><rect x="92" y="218" width="464.0" height="30" rx="6" fill="#111"/><rect x="92" y="218" width="200.4" height="30" rx="6" fill="url(#sunrise)"/><rect x="92" y="218" width="200.4" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="238.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">46 s</text><text x="0.0" y="302.0" font-size="18" fill="#f5f5f5" text-anchor="start" font-weight="600">Building Go</text><rect x="530" y="283" width="110" height="27" rx="13.5" fill="#262626"/><text x="585.0" y="302.0" font-size="15" fill="#fff" text-anchor="middle" >1.8x faster</text><text x="0.0" y="338.0" font-size="15" fill="#b5b5b5" text-anchor="start" >GitHub</text><rect x="92" y="318" width="464.0" height="30" rx="6" fill="#111"/><rect x="92" y="318" width="464.0" height="30" rx="6" fill="url(#green)"/><rect x="92" y="318" width="464.0" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="338.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">90 s</text><text x="0.0" y="378.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Testpilot</text><rect x="92" y="358" width="464.0" height="30" rx="6" fill="#111"/><rect x="92" y="358" width="257.5" height="30" rx="6" fill="url(#sunrise)"/><rect x="92" y="358" width="257.5" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="378.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">50 s</text></svg></figure>

GitHub’s runner has 4 cores and mine has 8. That isn’t a fair fight, and it’s the point. With GitHub you get the machine you’re given. With [your own](https://docs.github.com/en/actions/concepts/runners/self-hosted-runners) you choose.

Here is the fair fight, with 4 cores and 16 GB of memory on both.

| | GitHub | Testpilot | |
|---|---|---|---|
| Linux kernel | 532 s | 326 s | 1.6x faster |
| Postgres | 107 s | 73 s | 1.5x faster |
| Go | 90 s | 75 s | 1.2x faster |

Part of that is the chip, as mine was usually newer. Against GitHub’s best chip, I was 1.2x to 1.4x faster. On an older Google machine, I was slower than GitHub.

## Not one machine

You ask GitHub for a runner by a label such as `ubuntu-24.04`, which doesn’t say which chip you get. Building the kernel, I got five. Some came up only once or twice.

<figure><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 198" role="img" aria-label="linux, on each chip" font-family="Geist,system-ui,sans-serif" fill="none" stroke-linecap="round" stroke-linejoin="round"><defs><linearGradient id="green"><stop offset="0" stop-color="#0a241b"/><stop offset="0.45" stop-color="#08872b"/><stop offset="0.8" stop-color="#0fbf3e"/><stop offset="1" stop-color="#5fed83"/></linearGradient><linearGradient id="sunrise"><stop offset="0" stop-color="#1a1445"/><stop offset="0.28" stop-color="#5b2aa0"/><stop offset="0.56" stop-color="#c23f86"/><stop offset="0.78" stop-color="#f08a5d"/><stop offset="0.93" stop-color="#ffd9a0"/><stop offset="1" stop-color="#fff8ea"/></linearGradient><linearGradient id="glass" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".34"/><stop offset=".42" stop-color="#fff" stop-opacity="0"/><stop offset=".42" stop-opacity="0"/><stop offset="1" stop-opacity=".2"/></linearGradient></defs><text x="0.0" y="24.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Intel Xeon 6975P-C</text><rect x="180" y="4" width="376.0" height="30" rx="6" fill="#111"/><rect x="180" y="4" width="252.1" height="30" rx="6" fill="url(#green)"/><rect x="180" y="4" width="252.1" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="24.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">6.9 min</text><text x="0.0" y="64.0" font-size="15" fill="#b5b5b5" text-anchor="start" >AMD EPYC 9V74</text><rect x="180" y="44" width="376.0" height="30" rx="6" fill="#111"/><rect x="180" y="44" width="271.0" height="30" rx="6" fill="url(#green)"/><rect x="180" y="44" width="271.0" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="64.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">7.5 min</text><text x="0.0" y="104.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Intel Xeon 8573C</text><rect x="180" y="84" width="376.0" height="30" rx="6" fill="#111"/><rect x="180" y="84" width="328.1" height="30" rx="6" fill="url(#green)"/><rect x="180" y="84" width="328.1" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="104.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">9.0 min</text><text x="0.0" y="144.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Intel Xeon 8370C</text><rect x="180" y="124" width="376.0" height="30" rx="6" fill="#111"/><rect x="180" y="124" width="366.7" height="30" rx="6" fill="url(#green)"/><rect x="180" y="124" width="366.7" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="144.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">10.1 min</text><text x="0.0" y="184.0" font-size="15" fill="#b5b5b5" text-anchor="start" >AMD EPYC 7763</text><rect x="180" y="164" width="376.0" height="30" rx="6" fill="#111"/><rect x="180" y="164" width="376.0" height="30" rx="6" fill="url(#green)"/><rect x="180" y="164" width="376.0" height="30" rx="6" fill="url(#glass)"/><text x="570.0" y="184.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">10.3 min</text></svg></figure>

The fastest run took 6.8 minutes and the slowest took 10.5. If you’ve ever wondered why CI was slow today, this may be why.

Here is every run, as a dot. Mine are so close that they look like one.

<figure><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 404" role="img" aria-label="Every run" font-family="Geist,system-ui,sans-serif" fill="none" stroke-linecap="round" stroke-linejoin="round"><text x="0.0" y="22.0" font-size="18" fill="#f5f5f5" text-anchor="start" font-weight="600">Building the Linux kernel</text><text x="0.0" y="58.0" font-size="15" fill="#b5b5b5" text-anchor="start" >GitHub</text><rect x="92" y="38" width="392" height="30" rx="6" fill="#111"/><circle cx="341.2" cy="53.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 6.8 min</title></circle><circle cx="342.8" cy="53.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 6.8 min</title></circle><circle cx="346.7" cy="53.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 6.9 min</title></circle><circle cx="346.9" cy="53.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 6.9 min</title></circle><circle cx="349.7" cy="53.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 7.0 min</title></circle><circle cx="364.9" cy="53.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 7.5 min</title></circle><circle cx="372.7" cy="53.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 7.7 min</title></circle><circle cx="414.1" cy="53.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 8.9 min</title></circle><circle cx="419.8" cy="53.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 9.0 min</title></circle><circle cx="427.2" cy="53.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 9.2 min</title></circle><circle cx="437.3" cy="53.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 9.5 min</title></circle><circle cx="454.3" cy="53.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 10.0 min</title></circle><circle cx="459.7" cy="53.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 10.2 min</title></circle><circle cx="459.9" cy="53.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 10.2 min</title></circle><circle cx="472.0" cy="53.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 10.5 min</title></circle><text x="498.0" y="58.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">6.8 to 10.5 min</text><text x="0.0" y="98.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Testpilot</text><rect x="92" y="78" width="392" height="30" rx="6" fill="#111"/><circle cx="206.8" cy="93.0" r="7" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 2.9 min</title></circle><circle cx="206.8" cy="93.0" r="7" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 2.9 min</title></circle><circle cx="207.1" cy="93.0" r="7" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 2.9 min</title></circle><circle cx="207.2" cy="93.0" r="7" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 2.9 min</title></circle><circle cx="207.4" cy="93.0" r="7" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 3.0 min</title></circle><text x="498.0" y="98.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">2.9 min</text><text x="0.0" y="152.0" font-size="18" fill="#f5f5f5" text-anchor="start" font-weight="600">Building and testing Postgres</text><text x="0.0" y="188.0" font-size="15" fill="#b5b5b5" text-anchor="start" >GitHub</text><rect x="92" y="168" width="392" height="30" rx="6" fill="#111"/><circle cx="346.8" cy="183.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 97 s</title></circle><circle cx="355.2" cy="183.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 100 s</title></circle><circle cx="362.4" cy="183.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 103 s</title></circle><circle cx="364.3" cy="183.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 104 s</title></circle><circle cx="370.6" cy="183.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 106 s</title></circle><circle cx="370.9" cy="183.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 106 s</title></circle><circle cx="371.0" cy="183.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 106 s</title></circle><circle cx="372.1" cy="183.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 107 s</title></circle><circle cx="378.6" cy="183.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 109 s</title></circle><circle cx="424.2" cy="183.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 2.1 min</title></circle><circle cx="427.1" cy="183.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 2.1 min</title></circle><circle cx="432.7" cy="183.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 2.2 min</title></circle><circle cx="440.6" cy="183.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 2.2 min</title></circle><circle cx="441.0" cy="183.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 2.2 min</title></circle><circle cx="472.0" cy="183.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 2.4 min</title></circle><text x="498.0" y="188.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">1.6 to 2.4 min</text><text x="0.0" y="228.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Testpilot</text><rect x="92" y="208" width="392" height="30" rx="6" fill="#111"/><circle cx="219.7" cy="223.0" r="7" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 46 s</title></circle><circle cx="219.8" cy="223.0" r="7" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 46 s</title></circle><circle cx="219.8" cy="223.0" r="7" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 46 s</title></circle><circle cx="219.9" cy="223.0" r="7" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 46 s</title></circle><circle cx="220.1" cy="223.0" r="7" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 46 s</title></circle><text x="498.0" y="228.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">46 s</text><text x="0.0" y="282.0" font-size="18" fill="#f5f5f5" text-anchor="start" font-weight="600">Building Go</text><text x="0.0" y="318.0" font-size="15" fill="#b5b5b5" text-anchor="start" >GitHub</text><rect x="92" y="298" width="392" height="30" rx="6" fill="#111"/><circle cx="335.6" cy="313.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 86 s</title></circle><circle cx="339.5" cy="313.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 87 s</title></circle><circle cx="340.5" cy="313.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 88 s</title></circle><circle cx="341.6" cy="313.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 88 s</title></circle><circle cx="343.4" cy="313.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 89 s</title></circle><circle cx="343.9" cy="313.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 89 s</title></circle><circle cx="344.0" cy="313.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 89 s</title></circle><circle cx="346.6" cy="313.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 90 s</title></circle><circle cx="346.7" cy="313.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 90 s</title></circle><circle cx="348.2" cy="313.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 90 s</title></circle><circle cx="384.1" cy="313.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 104 s</title></circle><circle cx="458.9" cy="313.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 2.2 min</title></circle><circle cx="464.5" cy="313.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 2.2 min</title></circle><circle cx="467.4" cy="313.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 2.2 min</title></circle><circle cx="472.0" cy="313.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 2.3 min</title></circle><text x="498.0" y="318.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">1.4 to 2.3 min</text><text x="0.0" y="358.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Testpilot</text><rect x="92" y="338" width="392" height="30" rx="6" fill="#111"/><circle cx="238.2" cy="353.0" r="7" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 50 s</title></circle><circle cx="238.6" cy="353.0" r="7" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 50 s</title></circle><circle cx="238.6" cy="353.0" r="7" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 50 s</title></circle><circle cx="239.4" cy="353.0" r="7" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 50 s</title></circle><circle cx="239.5" cy="353.0" r="7" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 50 s</title></circle><text x="498.0" y="358.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">50 s</text><text x="92.0" y="394.0" font-size="14" fill="#b5b5b5" text-anchor="start" >← Faster</text><text x="484.0" y="394.0" font-size="14" fill="#b5b5b5" text-anchor="end" >Slower →</text></svg></figure>

The disk varies too. GitHub [now runs these jobs](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners) on both Amazon’s cloud and Microsoft’s, and I got a fast disk or a slow one.

<figure><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 434" role="img" aria-label="disk, as a race" font-family="Geist,system-ui,sans-serif" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M8.0 140.0L490.0 140.0" stroke="#777" stroke-dasharray="2 6"/><path d="M8.0 400.0L490.0 400.0" stroke="#262626" /><text x="506.0" y="145.0" font-size="14" fill="#b5b5b5" text-anchor="start" >Finish</text><text x="506.0" y="405.0" font-size="14" fill="#b5b5b5" text-anchor="start" >Start</text><text x="0.0" y="22.0" font-size="18" fill="#f5f5f5" text-anchor="start" font-weight="600">Who finishes writing a gigabyte first?</text><text x="8.0" y="424.0" font-size="13" fill="#b5b5b5" text-anchor="start" >0 seconds</text><text x="149.8" y="424.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >10 seconds</text><text x="291.7" y="424.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >20 seconds</text><text x="433.5" y="424.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >30 seconds</text><path d="M8.0 400.0 L22.2 396.1 L36.4 390.6 L50.6 383.9 L64.7 376.0 L78.9 366.2 L93.1 358.4 L107.3 350.7 L121.5 342.0 L135.7 334.1 L149.8 326.2 L164.0 318.4 L178.2 309.8 L192.4 302.0 L206.6 294.1 L220.8 285.6 L235.0 277.7 L249.1 269.9 L263.3 262.1 L277.5 253.5 L291.7 245.7 L305.9 237.8 L320.1 229.6 L334.3 221.4 L348.4 213.5 L362.6 205.7 L376.8 197.1 L391.0 189.3 L405.2 181.4 L419.4 173.6 L433.5 165.0 L447.7 156.2 L461.9 148.3 L476.1 140.0 L490.0 140.0" stroke="#0fbf3e" stroke-width="3"/><circle cx="490.0" cy="140.0" r="7" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub’s slower disk, 34 s</title></circle><path d="M8.0 400.0 L22.2 400.0 L36.4 400.0 L50.6 322.8 L64.7 279.9 L78.9 244.9 L93.1 209.9 L107.3 175.0 L121.5 140.0 L132.4 140.0" stroke="#8cf2a6" stroke-width="3"/><circle cx="132.4" cy="140.0" r="7" fill="#8cf2a6" stroke="#000" stroke-width="1.5"><title>GitHub’s faster disk, 8.8 s</title></circle><path d="M8.0 400.0 L22.2 328.6 L36.4 234.3 L50.6 140.0 L55.4 140.0" stroke="#df7d52" stroke-width="3"/><circle cx="55.4" cy="140.0" r="7" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 3.3 s</title></circle><path d="M490.0 122.0L490.0 131.0" stroke="#555" /><text x="486.0" y="100.0" font-size="14" fill="#b5b5b5" text-anchor="start" >GitHub’s slower disk</text><text x="486.0" y="118.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">34 s</text><path d="M132.4 122.0L132.4 131.0" stroke="#555" /><text x="128.4" y="100.0" font-size="14" fill="#b5b5b5" text-anchor="start" >GitHub’s faster disk</text><text x="128.4" y="118.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">8.8 s</text><path d="M55.4 78.0L55.4 131.0" stroke="#555" /><text x="51.4" y="56.0" font-size="14" fill="#b5b5b5" text-anchor="start" >Testpilot</text><text x="51.4" y="74.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">3.3 s</text></svg></figure>

These builds barely use the disk, so I wouldn’t choose a runner for this.

## More cores, less waiting

<figure><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 390" role="img" aria-label="linux, with more cores" font-family="Geist,system-ui,sans-serif" fill="none" stroke-linecap="round" stroke-linejoin="round"><text x="0.0" y="12.0" font-size="13" fill="#b5b5b5" text-anchor="start" >Minutes to build</text><path d="M44.0 340.0L470.0 340.0" stroke="#262626" /><text x="34.0" y="344.0" font-size="13" fill="#b5b5b5" text-anchor="end" >0</text><path d="M44.0 231.4L470.0 231.4" stroke="#262626" /><text x="34.0" y="235.4" font-size="13" fill="#b5b5b5" text-anchor="end" >5</text><path d="M44.0 122.8L470.0 122.8" stroke="#262626" /><text x="34.0" y="126.8" font-size="13" fill="#b5b5b5" text-anchor="end" >10</text><text x="44.0" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >1</text><text x="104.9" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >2</text><text x="165.7" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >3</text><text x="226.6" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >4</text><text x="287.4" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >5</text><text x="348.3" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >6</text><text x="409.1" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >7</text><text x="470.0" y="362.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >8</text><text x="44.0" y="384.0" font-size="13" fill="#b5b5b5" text-anchor="start" >Cores the machine has</text><path d="M226.6 147.5" stroke="#0fbf3e" stroke-width="2"/><circle cx="226.6" cy="147.5" r="5" fill="#0fbf3e" stroke="#000" stroke-width="1.5"><title>GitHub, 4 cores, 8.9 min</title></circle><path d="M44.0 39.4 L104.9 114.2 L165.7 205.5 L226.6 222.2 L348.3 258.0 L470.0 276.0" stroke="#df7d52" stroke-width="2"/><circle cx="104.9" cy="114.2" r="5" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 2 cores, 10.4 min</title></circle><circle cx="348.3" cy="258.0" r="5" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 6 cores, 3.8 min</title></circle><circle cx="470.0" cy="276.0" r="5" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 8 cores, 2.9 min</title></circle><circle cx="165.7" cy="205.5" r="5" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 3 cores, 6.2 min</title></circle><circle cx="44.0" cy="39.4" r="5" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 1 cores, 13.8 min</title></circle><circle cx="226.6" cy="222.2" r="5" fill="#df7d52" stroke="#000" stroke-width="1.5"><title>Testpilot, 4 cores, 5.4 min</title></circle><text x="238.6" y="152.5" font-size="14" fill="#f5f5f5" text-anchor="start" >GitHub, 8.9 min</text><text x="482.0" y="281.0" font-size="14" fill="#f5f5f5" text-anchor="start" >Testpilot, 2.9 min</text></svg></figure>

Going from 4 cores to 8 cut the kernel build from 5.4 minutes to 2.9. GitHub’s free runner stops at 4, and I didn’t test its [bigger ones](https://docs.github.com/en/actions/reference/runners/larger-runners).

Think of cores as workers. A kernel build is thousands of small jobs, so they stay busy until near the end.

<figure><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 210" role="img" aria-label="How hard each machine worked" font-family="Geist,system-ui,sans-serif" fill="none" stroke-linecap="round" stroke-linejoin="round"><text x="0.0" y="22.0" font-size="18" fill="#f5f5f5" text-anchor="start" font-weight="600">How hard each machine works on the kernel</text><text x="0.0" y="75.0" font-size="15" fill="#b5b5b5" text-anchor="start" >GitHub</text><clipPath id="linux0"><rect x="92" y="48" width="464.0" height="44" rx="6"/></clipPath><g clip-path="url(#linux0)"><rect x="92.0" y="48" width="4.6" height="44" fill="#0fbf3e" fill-opacity="0.2"/><rect x="96.6" y="48" width="4.6" height="44" fill="#0fbf3e" fill-opacity="0.8"/><rect x="101.3" y="48" width="436.2" height="44" fill="#0fbf3e" fill-opacity="1.0"/><rect x="537.4" y="48" width="4.6" height="44" fill="#0fbf3e" fill-opacity="0.6"/><rect x="542.1" y="48" width="4.6" height="44" fill="#0fbf3e" fill-opacity="0.4"/><rect x="546.7" y="48" width="4.6" height="44" fill="#0fbf3e" fill-opacity="0.2"/><rect x="551.4" y="48" width="4.6" height="44" fill="#0fbf3e" fill-opacity="0.4"/><rect x="556.0" y="48" width="4.6" height="44" fill="#0fbf3e" fill-opacity="0.3"/></g><text x="570.0" y="76.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">8.9 min</text><text x="0.0" y="129.0" font-size="15" fill="#b5b5b5" text-anchor="start" >Testpilot</text><clipPath id="linux1"><rect x="92" y="102" width="154.3" height="44" rx="6"/></clipPath><g clip-path="url(#linux1)"><rect x="92.0" y="102" width="4.6" height="44" fill="#df7d52" fill-opacity="0.5"/><rect x="96.6" y="102" width="139.2" height="44" fill="#df7d52" fill-opacity="1.0"/><rect x="235.8" y="102" width="4.6" height="44" fill="#df7d52" fill-opacity="0.3"/><rect x="240.5" y="102" width="9.3" height="44" fill="#df7d52" fill-opacity="0.2"/></g><text x="260.3" y="130.0" font-size="16" fill="#fff" text-anchor="start" font-weight="600">2.9 min</text><text x="92.0" y="168.0" font-size="13" fill="#b5b5b5" text-anchor="start" >Start</text><text x="196.7" y="168.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >2 min</text><text x="301.4" y="168.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >4 min</text><text x="406.1" y="168.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >6 min</text><text x="510.8" y="168.0" font-size="13" fill="#b5b5b5" text-anchor="middle" >8 min</text><rect x="92" y="190" width="16" height="16" rx="4" fill="#fff" fill-opacity="1"/><text x="117.0" y="203.0" font-size="14" fill="#b5b5b5" text-anchor="start" >Working hard</text><rect x="228" y="190" width="16" height="16" rx="4" fill="#fff" fill-opacity="0.25"/><text x="253.0" y="203.0" font-size="14" fill="#b5b5b5" text-anchor="start" >Mostly waiting</text></svg></figure>

## What it costs

| | One kernel build |
|---|---|
| GitHub’s paid runner | 11 cents |
| My machine | 2 cents |
| My machine, as a Spot VM | 1 cent |

GitHub [charges](https://docs.github.com/en/billing/reference/actions-runner-pricing) $0.012 a minute and rounds up. I tested its free runner, so this assumes the paid one is as fast. Google charges about $0.46 an hour, or $0.20 for a [Spot VM](https://docs.cloud.google.com/compute/docs/instances/spot), which it can take back at any time.

Left on all month, my machine costs over $300. You save if you keep it busy, turn it off, or use hardware you already own.

## When GitHub’s runner is the better choice

- **Your project is public.** GitHub’s standard runners are free, and that’s hard to beat.
- **You have few jobs.** A small bill isn’t worth a machine to look after.
- **You want nothing to maintain.** Testpilot’s images need a rebuild about once a month.

## How I tested

GitHub’s numbers are from 15 runs each and mine are from 5, or 2 for the other points in the chart of cores. A core here is a vCPU, which on my machine is half of a real one.

Both ran Ubuntu 24.04 and GCC 13.3. I built [Linux 6.12.1](https://cdn.kernel.org/pub/linux/kernel/v6.x/linux-6.12.1.tar.xz) with its default settings, [PostgreSQL 17.2](https://www.postgresql.org/docs/release/17.2/) with its tests, and [Go 1.23.4](https://go.dev/doc/devel/release#go1.23.4). Every build was clean, and I timed only the build. Mine was [Testpilot 0.8.0](https://github.com/testpilot-ci/testpilot/releases/tag/v0.8.0) on a [`c4d-standard-8-lssd`](https://docs.cloud.google.com/compute/docs/general-purpose-machines) from Google.

Some differences remain. Testpilot ran its jobs in containers, and GitHub uses virtual machines. My machine did one job at a time, so its other cores sat idle in the 4-core tests. GitHub’s disk gives up some safety in a crash for speed, which helps GitHub.

## Every run

All 132 runs, even the ones I got wrong, in seconds.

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
