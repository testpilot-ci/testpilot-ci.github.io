title: Testpilot Cloud is generally available
description: A fresh machine for every CI job, in your own Google Cloud, AWS or Azure account, for a flat price. Here is what it does, what it costs, and how long a job takes.
date: 2026-12-16
author: Alex Gaetano Padula
website: https://alexpadula.com
data: data/testpilot-cloud-is-generally-available.csv
image: testpilot-cloud-is-generally-available.jpg
---

[Testpilot](https://testpilot.ci/) runs CI jobs on machines you choose. It’s free and open source, and you look after the machines yourself. A cloud will rent you machines by the second, but then something has to start them, stop them and watch the bill.

So I built [Testpilot Cloud](https://cloud.testpilot.ci/). It runs each job on a fresh machine in your own Google Cloud, AWS or Azure account, and deletes the machine afterwards. You set it up with one command. It’s open to everyone from today, and Testpilot itself reaches [1.0.0](testpilot-1-0-0.html) the same day.

**The short version**

- One command sets it up in your own Google Cloud, AWS or Azure account. Each job gets a new machine, which is deleted when the job ends.
- Jobs from GitHub, GitLab, Codeberg and Bitbucket.
- Linux, Windows, Linux on ARM and Android, and Macs at AWS, as each service’s runner allows, from images built in your own account.
- On 8 cores the Linux kernel was built about twice as fast as on GitHub’s free runner, from start to end, with the wait for a new machine counted.
- You pay your cloud for the machines, and us **$20 a month** for up to 50,000 jobs. It’s free for public repositories.
- Your code, keys and logs stay in your account.

## What it is

Testpilot Cloud is a small program that lives in your cloud account. When a job is waiting, it starts a machine for it. When the job ends, the machine is deleted. When nothing is waiting, nothing runs but one small machine, which setup says costs about $4 a month on Google and $8 on AWS. On Azure it’s from $12 to $64, by the kinds of machine Azure allows your subscription. Mine is allowed only the dearest. On Bitbucket one machine for each platform also waits for steps all day, and setup says what that costs before you say yes.

In a workflow you change one line.

```yaml
runs-on: testpilot
```

That’s Linux, with Docker and a headless Chrome. Four more labels give other machines, each in the same setup.

| Label | Machine |
|---|---|
| `testpilot-windows` | Windows Server 2022 |
| `testpilot-arm` | Linux on ARM |
| `testpilot-android` | Linux that can run Android’s emulator |
| `testpilot-macos` | macOS, on a Mac at AWS |

I ran a GitHub job on each of the first four on Google Cloud, AWS and Azure, from the code that ships today. Each was green. Amazon rents a Mac for a day at the least, about $641 a month whether jobs run or not, and $70 more for its disk.

It takes jobs from GitHub, GitLab, Codeberg and Bitbucket. A workflow on Codeberg asks the same way, and a job on GitLab asks with `tags: [testpilot]`, or with the platform added, as `testpilot-arm`. A step on Bitbucket asks with `runs-on` for the labels that setup prints at its end. Codeberg’s runner has no build for Windows or macOS. A GitLab, Forgejo or Bitbucket that you run yourself is not supported. The free Testpilot takes jobs from [all of those](../docs.html#services), on machines you own.

## Set up with one command

Sign in to your cloud with its own program, then run this with the name of your project.

```sh
testpilot cloud setup google my-project
```

For AWS it’s `testpilot cloud setup aws`, and for Azure `testpilot cloud setup azure` with your subscription’s ID. For GitLab, Codeberg or Bitbucket, it starts with `SERVICE=gitlab`, `SERVICE=forgejo` or `SERVICE=bitbucket`, and ends with the project or repository whose jobs it takes.

It shows everything it will make and what that costs, and asks once. Then it starts the small machine, connects GitHub through an App that you approve in your browser, or another service with a token that it asks for, and builds the image that jobs start from, in your own account, one for each kind of machine you asked for. None of our images is involved. The one time I timed it on each, Linux’s image took about 4 minutes on Google and 12 on Azure, and Windows’ 8 and 15. Jobs go on from the image there is while a new one is built.

One command takes it all away again. It lists what will go, and asks first.

```sh
testpilot cloud remove google my-project
```

## The life of a job

1. You push. GitHub, GitLab, Codeberg or Bitbucket queues a job that asks for `testpilot`.
2. The small machine hears of it over a connection that it opened itself, so it needs no open port.
3. It starts a fresh machine from your image. On Bitbucket that machine is already waiting, and the next is started when it takes a step.
4. The job runs there, alone. You see it at your git service as usual.
5. The machine is deleted. If the small machine is down at the time, it’s deleted 7 hours after it started at the most, or 8 on Azure.

On GitHub, for five minutes after a job comes, one more machine is kept ready. So while a team is busy, the next job starts on a machine that’s already on. You can turn that off. On Codeberg one machine waits for five minutes after each job. GitLab tells of a job only once a runner has taken it, so there each job waits for its own machine to start, about 20 seconds on Google and AWS.

Two limits are set during setup. One is how many machines may run at once. The other is a daily amount, after which no new machines start that day. It’s an estimate from minutes and list prices, so use your cloud’s own budget alerts as well.

Steps that use [`actions/cache`](https://github.com/actions/cache) need no change. They save to storage in your own account, in the same region as the machines, and files go after 14 days. GitLab’s cache is kept there too.

## What stays in your account

Everything a job touches. Your code is checked out on your machine. Your cloud keys never leave your computer and your account. The cache of GitHub’s and GitLab’s jobs is in your storage, and so is what GitHub’s jobs printed, if you say yes to keeping it at setup. Bitbucket keeps its own cache.

What reaches us is your licence and how many jobs you ran this month, about once a day. With no licence, as for public repositories, nothing is sent. If our server can’t be reached, your jobs still run, for 14 days from its last answer.

## How long a job takes

I measured it with the same job as [my first article](compiling-linux-3x-faster-than-github-actions.html), the Linux kernel 6.12.1 with its default settings, built and timed by [benchtunnel](https://github.com/testpilot-ci/benchtunnel). I started it five times on each cloud, on a machine of 8 cores that I chose at setup, and five times on GitHub’s free runner, on the same day. Nothing was kept ready on our side, so every job waited for a new machine to start.

| | The wait for a machine | The build | From start to end |
|---|---|---|---|
| GitHub’s free runner, 4 cores | 2 s | 6.9 min | 7.9 min |
| Google Cloud, c4d-standard-8, spot | 22 s | 2.9 min | 4.0 min |
| AWS, c8a.2xlarge | 35 s | 2.2 min | 3.7 min |
| Azure, D8ads_v7 | 52 s | 3.4 min | 5.4 min |

Each is the middle run of five, and [every run](#every-run) is at the end. The wait is from GitHub queuing the job to its first line. The last column is from the moment I asked GitHub to start the run to GitHub saying the job ended, so it holds the wait, installing the build’s tools and fetching the kernel, as well as the build.

I timed the wait again on December 15 and 16, on the last images before this release. The middle was 22 s on Google, 33 s on AWS and 46 s on Azure. Where a machine was already kept ready, it was 1 s.

<figure><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 202" role="img" aria-label="Building the Linux kernel, start to end" font-family="Geist,system-ui,sans-serif" fill="none" stroke-linecap="round" stroke-linejoin="round"><text x="0.0" y="22.0" font-size="18" fill="var(--ink)" text-anchor="start" font-weight="600">Building the Linux kernel, start to end</text><text x="0.0" y="58.0" font-size="15" fill="var(--mute)" text-anchor="start">GitHub</text><rect x="176" y="38" width="380.0" height="30" rx="6" fill="var(--panel2)"/><rect x="176" y="38" width="380.0" height="30" rx="6" fill="#0fbf3e"/><text x="570.0" y="58.0" font-size="16" fill="var(--ink)" text-anchor="start" font-weight="600">7.9 min</text><text x="0.0" y="98.0" font-size="15" fill="var(--mute)" text-anchor="start">Google Cloud</text><rect x="176" y="78" width="380.0" height="30" rx="6" fill="var(--panel2)"/><rect x="176" y="78" width="192.0" height="30" rx="6" fill="#1a6aeb"/><text x="570.0" y="98.0" font-size="16" fill="var(--ink)" text-anchor="start" font-weight="600">4.0 min</text><text x="0.0" y="138.0" font-size="15" fill="var(--mute)" text-anchor="start">AWS</text><rect x="176" y="118" width="380.0" height="30" rx="6" fill="var(--panel2)"/><rect x="176" y="118" width="176.7" height="30" rx="6" fill="#1a6aeb"/><text x="570.0" y="138.0" font-size="16" fill="var(--ink)" text-anchor="start" font-weight="600">3.7 min</text><text x="0.0" y="178.0" font-size="15" fill="var(--mute)" text-anchor="start">Azure</text><rect x="176" y="158" width="380.0" height="30" rx="6" fill="var(--panel2)"/><rect x="176" y="158" width="260.3" height="30" rx="6" fill="#1a6aeb"/><text x="570.0" y="178.0" font-size="16" fill="var(--ink)" text-anchor="start" font-weight="600">5.4 min</text></svg></figure>

Counting everything you wait for, the kernel was done about twice as fast as on GitHub’s runner on Google and AWS, and 1.5 times as fast on Azure. The build alone was 2.3 times as fast on Google, 3.2 on AWS and 2.0 on Azure.

That’s less than the 3 times of my first article. GitHub’s runner was faster today, 6.9 minutes in the middle against 8.9 then, and it isn’t one machine. Today’s five runs had three kinds of chip, and the build took from 5.9 to 8.9 minutes.

A short job tells another story. Go 1.23.4 took 2.3 minutes from start to end on GitHub’s runner, in the middle of four runs. On our side it took 89 s on Google, 112 s on AWS and 2.2 min on Azure, as the new machine’s start is then a large part of it. That’s why setup keeps one machine ready for five minutes after a job comes, which I turned off here.

## What a job costs

By Testpilot Cloud’s own count, the kernel’s job cost 1.4 cents on Google, 2.6 on AWS and 4.1 on Azure, for the whole life of each machine, from its start to its deletion. That’s what your cloud bills you for it. We add nothing for each job.

Azure’s machines here were regular ones at $0.456 an hour, as my subscription allows only 3 spot cores. A spot one of that kind lists at $0.084.

GitHub [charges](https://docs.github.com/en/billing/reference/actions-runner-pricing) $0.012 a minute for its paid runner with 4 cores, and rounds up. The same job ran 7.8 minutes on its free one in the middle run, which at that price is 8 minutes, or 9.6 cents, if the paid one is as fast.

## On a small machine

The machine setup picks when you give it nothing has 2 cores on AWS and Azure. I ran the same jobs on 2 cores on all three clouds, five times each.

| | The kernel, the build | The kernel, start to end | Go, start to end | The kernel’s cost |
|---|---|---|---|---|
| Google Cloud, c4d-standard-2, spot | 10.3 min | 11.3 min | 3.0 min | 1.0 cents |
| AWS, c8a.large | 7.0 min | 8.5 min | 2.6 min | 1.7 cents |
| Azure, D2ads_v7, spot | 11.5 min | 13.3 min | 3.8 min | 0.7 cents |

On 2 cores the kernel takes longer than on GitHub’s free runner with 4, which took 7.9 minutes from start to end, and costs from 0.7 to 1.7 cents.

## The price

We charge by the month, and not by the minute.

| Jobs a month | A month |
|---|---|
| Up to 50,000 | $20 |
| Up to 200,000 | $60 |
| Up to 500,000 | $120 |
| Unlimited | $240 |

Every plan has everything below. One price covers your whole company. Going over a plan stops nothing. It’s free for public repositories.

## When GitHub’s runner is the better choice

- **Your project is public.** GitHub’s standard runners are free, and that’s hard to beat.
- **You have few jobs.** A small bill isn’t worth a cloud account to look after.

## What else it does

All of this runs on your own machines, and I’ve seen it work on real jobs.

**Testpilot Squawk reviews pull requests and merge requests.** It runs as a step in a job, with your own Claude or OpenAI key. You pay the model’s maker for what it reads, and nothing to us for a review.

```yaml
- run: testpilot cloud review --comment
```

It writes one summary and keeps it up to date, puts comments on the lines they’re about, asks the model only about what’s new after a push, and strikes a finding through when a push fixes it. It follows a team’s rules in plain words, read from the base branch, so a pull request can’t rewrite the rules it’s judged by. It reviews on GitHub, GitLab, Codeberg and Bitbucket, and answers a reply on GitHub and GitLab.

On GitHub, GitLab and Codeberg it also answers questions on issues, and when someone allowed to asks for a fix, it opens a pull request or merge request whose checks wait for a person. Bitbucket keeps no issues. It doesn’t review pull requests from forks, as those jobs get no secrets.

**A dependency scan.** After a GitHub job, it looks up the versions in your lockfiles among known vulnerabilities, and writes what it finds to the job’s summary. It uses no model and sends nothing anywhere.

**Your chat is told.** Serious findings, the daily limit and a machine that can’t start go to Slack, Discord, Microsoft Teams or a webhook of your own.

**A dashboard.** One page with your jobs, your machines and what they cost, and what Squawk’s reviews and the scans of GitHub’s jobs found and cost. Your own small machine serves it, and nothing is sent to us. I checked its reviews and scans against GitHub on a real setup, and every number matched.

**What GitHub’s jobs printed, kept.** `testpilot cloud logs` lists, prints and searches it. What it printed was the same, byte for byte, as GitHub’s own copy, for Linux and Windows jobs that passed and failed, on all three clouds. `testpilot cloud clean` shows what your storage keeps, and deletes what’s old only once a person at a terminal says yes.

**A command on a fresh machine, with no push.** `testpilot cloud run -- make test` sends the files of the folder you’re in to a new machine, runs the command there, and deletes the machine. It’s how an agent can test its work before it pushes.

**More than one cloud.** Two setups can share one label, so when one is full, a job can go to the other.

## How I measured

Each run was one job of one build of benchtunnel’s, started by hand in [cloud-bench](https://github.com/testpilot-ci/cloud-bench), a public repository with the workflow and the scripts that started the runs, read them back from GitHub and drew the chart. Every run’s page is there, with its log. GitHub asks you to sign in to read a log, and deletes logs after 90 days, so every job’s numbers are also kept in the repository and in the [spreadsheet](data/testpilot-cloud-is-generally-available.csv) below. All of it ran on December 14, 2026, by UTC, on Ubuntu 24.04, as the first article did.

GitHub’s side ran on `ubuntu-24.04`, the free runner of a public repository. Each of its jobs said it had 4 cores and from 15.3 to 15.6 GiB of memory. Go has four runs there and not five, as the repository was made private before the fifth, and a private repository gets a smaller runner.

The times are GitHub’s own, but for the start, which is my computer’s clock just before it asked GitHub for the run. The build’s time is benchtunnel’s, which times the build alone. The cost is Testpilot Cloud’s own count for each machine, which is the time it lived at the price per hour that setup was given. Those were $0.20 an hour for Google’s c4d-standard-8 and $0.05 for its c4d-standard-2, $0.431 for AWS’s c8a.2xlarge and $0.12 for its c8a.large, and $0.456 for Azure’s D8ads_v7 and $0.03 for its D2ads_v7. Each is its list price or a little above, so the counts are a little high.

A core here is a vCPU, as each cloud counts them. On Google’s c4d each is half of a real core, and on AWS’s c8a [each is a whole one](https://aws.amazon.com/ec2/instance-types/c8a/).

The first article’s 15 runs on GitHub, from December 10, are not mixed in here. They timed the build alone, which took 8.9 minutes in the middle.

## Every run

All 69 runs, in seconds, each linked to its page on GitHub.

<div class="runs" tabindex="0" role="region" aria-label="Every run" markdown="1">

| Where | Cores | Job | Wait, s | Build, s | Start to end, s | Cost, $ | Runs |
|---|---|---|---|---|---|---|---|
| GitHub | 4 | Linux kernel | 2, 2, 3, 2, 3 | 398.9, 535.5, 457.4, 413.7, 351.8 | 461, 592, 514, 473, 400 |  | [1](https://github.com/testpilot-ci/cloud-bench/actions/runs/49194321366/job/151336603480) [2](https://github.com/testpilot-ci/cloud-bench/actions/runs/49195251246/job/151339567761) [3](https://github.com/testpilot-ci/cloud-bench/actions/runs/49196431113/job/151343410136) [4](https://github.com/testpilot-ci/cloud-bench/actions/runs/49197485230/job/151346848990) [5](https://github.com/testpilot-ci/cloud-bench/actions/runs/49198452432/job/151350007092) |
| GitHub | 4 | Go | 3, 3, 3, 2 | 131.7, 104.8, 102.2, 89.9 | 161, 142, 139, 131 |  | [1](https://github.com/testpilot-ci/cloud-bench/actions/runs/49199299374/job/151352799656) [2](https://github.com/testpilot-ci/cloud-bench/actions/runs/49199682147/job/151354053309) [3](https://github.com/testpilot-ci/cloud-bench/actions/runs/49200016945/job/151355153400) [4](https://github.com/testpilot-ci/cloud-bench/actions/runs/49200349565/job/151356234839) |
| Google Cloud | 8 | Linux kernel | 21, 22, 23, 22, 21 | 175.2, 183.4, 182.3, 175.6, 175.9 | 237, 249, 245, 239, 239 | 0.0141, 0.0150, 0.0147, 0.0142, 0.0140 | [1](https://github.com/testpilot-ci/cloud-bench/actions/runs/49194321782/job/151336601894) [2](https://github.com/testpilot-ci/cloud-bench/actions/runs/49194901402/job/151338438392) [3](https://github.com/testpilot-ci/cloud-bench/actions/runs/49195471097/job/151340269904) [4](https://github.com/testpilot-ci/cloud-bench/actions/runs/49196060052/job/151342190586) [5](https://github.com/testpilot-ci/cloud-bench/actions/runs/49196658581/job/151344141158) |
| Google Cloud | 8 | Go | 21, 21, 21, 22, 23 | 49.5, 49.4, 49.6, 49.7, 49.5 | 90, 89, 89, 89, 92 | 0.0061, 0.0062, 0.0057, 0.0061, 0.0062 | [1](https://github.com/testpilot-ci/cloud-bench/actions/runs/49197256581/job/151346100445) [2](https://github.com/testpilot-ci/cloud-bench/actions/runs/49197579999/job/151347169803) [3](https://github.com/testpilot-ci/cloud-bench/actions/runs/49197900812/job/151348219644) [4](https://github.com/testpilot-ci/cloud-bench/actions/runs/49198225136/job/151349277167) [5](https://github.com/testpilot-ci/cloud-bench/actions/runs/49198555151/job/151350343128) |
| Google Cloud | 2 | Linux kernel | 21, 20, 22, 21, 21 | 620.7, 626.5, 625.6, 618.1, 618.6 | 677, 682, 682, 675, 675 | 0.0096, 0.0097, 0.0097, 0.0096, 0.0096 | [1](https://github.com/testpilot-ci/cloud-bench/actions/runs/49201393095/job/151359567694) [2](https://github.com/testpilot-ci/cloud-bench/actions/runs/49202797799/job/151364046742) [3](https://github.com/testpilot-ci/cloud-bench/actions/runs/49204310967/job/151368883972) [4](https://github.com/testpilot-ci/cloud-bench/actions/runs/49205775470/job/151373691721) [5](https://github.com/testpilot-ci/cloud-bench/actions/runs/49207192605/job/151378237598) |
| Google Cloud | 2 | Go | 20, 22, 21, 22, 21 | 135.1, 143.2, 140.4, 138.6, 135.4 | 175, 185, 181, 180, 176 | 0.0027, 0.0028, 0.0028, 0.0028, 0.0027 | [1](https://github.com/testpilot-ci/cloud-bench/actions/runs/49199028631/job/151351893095) [2](https://github.com/testpilot-ci/cloud-bench/actions/runs/49199507348/job/151353466325) [3](https://github.com/testpilot-ci/cloud-bench/actions/runs/49199971039/job/151355004621) [4](https://github.com/testpilot-ci/cloud-bench/actions/runs/49200441894/job/151356525479) [5](https://github.com/testpilot-ci/cloud-bench/actions/runs/49200923973/job/151358068026) |
| AWS | 8 | Linux kernel | 35, 30, 36, 36, 30 | 128.7, 129.6, 131.7, 123.3, 130.3 | 220, 222, 231, 216, 216 | 0.0261, 0.0262, 0.0274, 0.0257, 0.0256 | [1](https://github.com/testpilot-ci/cloud-bench/actions/runs/49194601773/job/151337490172) [2](https://github.com/testpilot-ci/cloud-bench/actions/runs/49195137559/job/151339195814) [3](https://github.com/testpilot-ci/cloud-bench/actions/runs/49195684805/job/151340946186) [4](https://github.com/testpilot-ci/cloud-bench/actions/runs/49196263437/job/151342862058) [5](https://github.com/testpilot-ci/cloud-bench/actions/runs/49196826944/job/151344698069) |
| AWS | 8 | Go | 36, 29, 36, 36, 36 | 41.9, 46.1, 41.1, 46.2, 40.8 | 114, 101, 112, 114, 111 | 0.0133, 0.0118, 0.0132, 0.0134, 0.0131 | [1](https://github.com/testpilot-ci/cloud-bench/actions/runs/49197386895/job/151346526969) [2](https://github.com/testpilot-ci/cloud-bench/actions/runs/49197749157/job/151347714989) [3](https://github.com/testpilot-ci/cloud-bench/actions/runs/49198067763/job/151348762865) [4](https://github.com/testpilot-ci/cloud-bench/actions/runs/49198409328/job/151349866260) [5](https://github.com/testpilot-ci/cloud-bench/actions/runs/49198764627/job/151351042406) |
| AWS | 2 | Linux kernel | 27, 30, 35, 34, 29 | 417.8, 420.5, 433.6, 422.5, 425.4 | 502, 503, 527, 513, 508 | 0.0166, 0.0167, 0.0175, 0.0170, 0.0169 | [1](https://github.com/testpilot-ci/cloud-bench/actions/runs/49201443429/job/151359730684) [2](https://github.com/testpilot-ci/cloud-bench/actions/runs/49202542057/job/151363221404) [3](https://github.com/testpilot-ci/cloud-bench/actions/runs/49203679743/job/151366843942) [4](https://github.com/testpilot-ci/cloud-bench/actions/runs/49204854274/job/151370634678) [5](https://github.com/testpilot-ci/cloud-bench/actions/runs/49205967745/job/151374294236) |
| AWS | 2 | Go | 30, 34, 33, 28, 29 | 97.1, 100.9, 98.9, 99.9, 98.5 | 159, 167, 165, 159, 159 | 0.0052, 0.0055, 0.0054, 0.0052, 0.0052 | [1](https://github.com/testpilot-ci/cloud-bench/actions/runs/49199271246/job/151352707423) [2](https://github.com/testpilot-ci/cloud-bench/actions/runs/49199709038/job/151354141469) [3](https://github.com/testpilot-ci/cloud-bench/actions/runs/49200138176/job/151355546461) [4](https://github.com/testpilot-ci/cloud-bench/actions/runs/49200578969/job/151356948182) [5](https://github.com/testpilot-ci/cloud-bench/actions/runs/49201011713/job/151358349597) |
| Azure | 8 | Linux kernel | 41, 48, 53, 90, 52 | 192.8, 211.9, 204.6, 193.5, 204.3 | 297, 324, 323, 363, 335 | 0.0380, 0.0415, 0.0412, 0.0464, 0.0428 | [1](https://github.com/testpilot-ci/cloud-bench/actions/runs/49194461571/job/151337043914) [2](https://github.com/testpilot-ci/cloud-bench/actions/runs/49195148624/job/151339230842) [3](https://github.com/testpilot-ci/cloud-bench/actions/runs/49195883283/job/151341607439) [4](https://github.com/testpilot-ci/cloud-bench/actions/runs/49196633283/job/151344059391) [5](https://github.com/testpilot-ci/cloud-bench/actions/runs/49197464728/job/151346782140) |
| Azure | 8 | Go | 38, 34, 48, 129, 91 | 56.2, 55.5, 56.0, 56.2, 56.8 | 121, 125, 132, 212, 175 | 0.0157, 0.0162, 0.0171, 0.0272, 0.0226 | [1](https://github.com/testpilot-ci/cloud-bench/actions/runs/49198250896/job/151349359346) [2](https://github.com/testpilot-ci/cloud-bench/actions/runs/49198615774/job/151350546218) [3](https://github.com/testpilot-ci/cloud-bench/actions/runs/49198984585/job/151351747352) [4](https://github.com/testpilot-ci/cloud-bench/actions/runs/49199378078/job/151353056060) [5](https://github.com/testpilot-ci/cloud-bench/actions/runs/49199926045/job/151354857877) |
| Azure | 2 | Linux kernel | 41, 43, 49, 45, 48 | 673.2, 697.0, 717.5, 687.1, 653.6 | 783, 811, 835, 801, 759 | 0.0065, 0.0068, 0.0070, 0.0067, 0.0063 | [1](https://github.com/testpilot-ci/cloud-bench/actions/runs/49203384674/job/151365914434) [2](https://github.com/testpilot-ci/cloud-bench/actions/runs/49205091141/job/151371399091) [3](https://github.com/testpilot-ci/cloud-bench/actions/runs/49206783692/job/151376918725) [4](https://github.com/testpilot-ci/cloud-bench/actions/runs/49208495577/job/151382417956) [5](https://github.com/testpilot-ci/cloud-bench/actions/runs/49210145896/job/151387714359) |
| Azure | 2 | Go | 50, 43, 41, 41, 41 | 157.4, 138.0, 145.8, 148.5, 154.2 | 248, 209, 223, 225, 232 | 0.0021, 0.0018, 0.0019, 0.0019, 0.0019 | [1](https://github.com/testpilot-ci/cloud-bench/actions/runs/49200561203/job/151356894476) [2](https://github.com/testpilot-ci/cloud-bench/actions/runs/49201149347/job/151358786508) [3](https://github.com/testpilot-ci/cloud-bench/actions/runs/49201659397/job/151360417322) [4](https://github.com/testpilot-ci/cloud-bench/actions/runs/49202199460/job/151362164052) [5](https://github.com/testpilot-ci/cloud-bench/actions/runs/49202770848/job/151363957902) |

</div>

Get them as a [spreadsheet](data/testpilot-cloud-is-generally-available.csv).

<div class="try">
<p>Your CI, in your own cloud. Set up with one command.</p>
<a class="btn solid" href="https://cloud.testpilot.ci/">Get started</a>
<a class="btn" href="https://cloud.testpilot.ci/#pricing">See pricing</a>
</div>
