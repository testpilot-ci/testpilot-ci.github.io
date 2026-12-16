title: Testpilot 1.0.0
description: From today, Testpilot’s settings and commands stay as they are within 1.x, and a breaking change waits for 2.0. Here is what that covers, and what came since 0.8.0.
date: 2026-12-16
author: Alex Gaetano Padula
website: https://alexpadula.com
---

[Testpilot 1.0.0](https://github.com/testpilot-ci/testpilot/releases/tag/v1.0.0) is out today, on the day [Testpilot Cloud opens to everyone](testpilot-cloud-is-generally-available.html). It’s the first release with a promise attached.

Until now, every release was free to break things. A setting could change its name between one version and the next, and the notes told you what to edit. That was the right way to get to a design worth keeping. It’s the wrong way to treat people who run their CI on it.

**The short version**

- From 1.0.0 on, **settings and commands stay stable within 1.x**. A breaking change waits for 2.0.
- Some settings and one command get their last new names. This is the last release before 2.0 that asks you to edit anything, and [the list](#before-you-upgrade) is below.
- Since 0.8.0, Testpilot takes steps from Bitbucket, releases are signed, one command removes Testpilot from a host, and a slot no longer gets stuck.
- Builds are no faster. Nothing since 0.8.0 touches how a job gets its cores, memory or disk.

## What the promise covers

A pool file that works on 1.0.0 works on every 1.x. So does a script that runs Testpilot’s commands.

- **Commands.** `testpilot run`, `try`, `check`, `status`, `history`, `drain` and the rest keep their names and what they take.
- **Settings.** Every name that `testpilot config` lists, in `host.env` and in your pool files, keeps its name and its meaning.
- **Backends.** What a backend is given stays as it is.

It doesn’t cover the words that Testpilot prints, the tools inside an image, or what GitHub and the other services change on their side.

New commands and new settings can still arrive in 1.x. An old file never needs them.

## Since 0.8.0

Two releases came since the [first article](compiling-linux-3x-faster-than-github-actions.html), [0.9.0](https://github.com/testpilot-ci/testpilot/releases/tag/v0.9.0) and this one. Most of what’s in them is fixes.

### Removing Testpilot

Setting up was a list of commands in the help, and leaving was guesswork. Now one command undoes it on Linux.

```sh
sudo testpilot remove
```

It lists what it found and asks once. Then it removes the pools and their service, the firewall tables, Docker’s network, the images named `testpilot/...`, the user, the folders and the program. It also takes the App off your account on GitHub, and prints where to delete the App itself, which GitHub lets only a person do. Docker, QEMU and images of your own stay.

I checked it in a fresh VM with one pool running and another stopped. Nothing of Testpilot was left, and an image of my own was still there. On a Mac and on Windows, the [help](../docs.html#setup) has the commands that undo the install there.

### Safer hosts

- **The firewall covers every address the host has.** It kept jobs in VMs off loopback and the private ranges. On a server with a public address, a job could still connect to anything the host listens on there. One rule now drops all of the host’s own addresses, over IPv4 and IPv6.
- **ssh to a guest ignores your own ssh settings.** Someone with `ForwardAgent` under `Host *` would have forwarded their agent into a machine that runs code nobody has tried yet.
- **A pool’s name must be plain.** It goes into file names and runner names, and a slash or a dot in it broke logs and status in confusing ways.
- **A pool that is already running won’t start twice.** A second copy used to start with the same slot numbers and ports, and twice the memory.

### Slots that keep going

A slot is one place in a pool, which runs one job at a time. Four things could hold one up, and none does now.

- **A job that ran too long.** A job that hit `JOB_TIMEOUT` was counted as a failed runner, so the slot paused before its next one, longer each time. A slow job says nothing about the machine, so it no longer counts.
- **A very long line.** A line of output over 1 MB stopped the reading, and all that came after it was dropped without a word.
- **A process that holds the output open.** The slot waited for as long as that process lived. It now waits five seconds.
- **A frozen pool.** `testpilot status`, `run` and `check` asked every pool for its slots, and waited for ever on one that was frozen. They give up after five seconds.

Testpilot also asks GitHub less. GitHub removes a runner by itself once its job is done, and Testpilot asked for that anyway. That was one wasted request for every job, and it’s gone.

### Trying work before you push

`testpilot try` runs a command in a fresh machine, with the files of the folder you’re in. It’s how an agent can test its work before it pushes.

- **Each try takes cores of its own.** Every try used the same few cores, while others sat idle. Each now takes a share at random from those the pool’s slots leave.
- **The help says that try takes one line, as ssh does.** So `sh -c 'exit 7'` loses its quotes. Put the whole line in quotes.

```sh
testpilot try pools/linux.env 'make test && make lint'
```

### VM pools

- The help has [every step](../docs.html#images) to set up a Linux VM pool. It gave one command and left out the rest.
- A pool whose `SSH_KEY` can’t be read says so at once. It used to wait ten minutes and then blame the image.
- A relative `IMAGE` works with `qemu.sh`.
- On Hyper-V, a pool’s clean-up could remove the machines of another pool whose name began the same way. The name must now match to its end.

### A backend that stops early

A backend is the script that makes and deletes the machines. If it stopped before its end, Testpilot went by the status its shell gave. Under the old bash that macOS ships, a variable that was never set ended `tart.sh` with 0, so a job that never began looked like one that passed. Now a backend that stops before its end fails, whatever its shell says, and one that lacks a setting names it. I checked it on a rented Mac with its own bash 3.2.

### Signed releases

Since 0.9.0 every release is built from its tag and signed at GitHub. `checksums.txt` has a GPG signature, the Windows program an Authenticode one, and the macOS programs a Developer ID signature and Apple’s notarization. The [help](../docs.html#setup) shows how to check a download, and `release/check.sh` checks that a release is what its tag builds, with no key at all.

### Bitbucket

Since 0.9.0 Testpilot takes steps from Bitbucket Pipelines, beside GitHub, GitLab and Forgejo. A step asks for a pool with `runs-on`.

```yaml
- step:
    runs-on: [self.hosted, linux.shell, x64]
    script:
      - make test
```

Bitbucket works differently in two ways, and the [help](../docs.html#services) says how to live with both. It has no runner that takes one step only, so a machine’s runner goes offline the moment it takes a step. And it fails a step at once when no runner with its labels is online, so a pool never lets its last one go before another is online, and needs `SIZE` of 2 or more.

## Large fleets on GitHub

Testpilot asks GitHub for every runner, and then how long its job waited. GitHub allows an App at least 5,000 calls an hour. A fleet that needs more can now get its jobs through a runner scale set, as GitHub’s own Actions Runner Controller does. Turn it on in a pool’s file, or in `host.env` for every pool.

```ini
GITHUB_SCALE_SET=on
```

The pool then holds one connection to GitHub open, and GitHub offers it jobs over it, so nothing is asked about a job. The scale set gets the pool’s labels, so workflows stay as they are. A job can also ask for the pool by the scale set’s name, which is the host’s and the pool’s with a dot between them.

```yaml
runs-on: [self-hosted, linux, x64]
runs-on: testpilot-srv-a.linux
```

A pool with a scale set and one without, with the same labels, share the jobs. `testpilot check` proves the App may make one first, and `testpilot remove` deletes this host’s, and never one that another host or program made. Without `GITHUB_SCALE_SET`, a pool works as before. Either way, a pool makes at most 8 calls to its service at once, and waits when the service says it has had too many. This works with GitHub only.

## Testpilot Cloud in the docs

`testpilot help cloud` says what [Testpilot Cloud](https://cloud.testpilot.ci/) is, where to get it, and that free Testpilot needs none of it. Its own help, `testpilot cloud help`, covers the rest.

## Before you upgrade

This is the last list of its kind until 2.0. A file that still has an old name is refused, with the new one, and nothing starts until it’s changed. `testpilot check` names them all at once.

These came with 1.0.0.

- **`GITHUB_TARGET` is now `GITHUB_SCOPE`, and `GITHUB_API` is now `GITHUB_URL`**, in `host.env`. They read with `SERVICE_SCOPE` and `SERVICE_URL`.
- **`RUN` is now `BACKEND`, `KEEP` is now `KEEP_FAILED`, and `INSTANT` is now `RESUME`**, in each pool file.
- **`testpilot runs` is now `testpilot history`.** The old command says so and ends with an error.
- **A backend of your own gets the memory in MB as `MEMORY_MB`.** `MEMORY` now comes as your settings say it, such as `8GB`. `images/build-qemu.sh` takes `MEMORY_MB` too.

On a Mac mini, that means `RUN=` becomes `BACKEND=` in `pools/macos.env`, with the same path to `tart.sh`, and `GITHUB_TARGET=` becomes `GITHUB_SCOPE=` in `host.env`. Then run `testpilot check --boot host.env pools/macos.env`, which names anything left.

If you’re on 0.8.0, these came with 0.9.0 as well.

- **Rename `RUNNER_TTL` to `IDLE_TIMEOUT` and `DISK` to `IMAGE`.**
- **Give every duration a unit.** A bare number was milliseconds and is now refused, so `JOB_TIMEOUT=21600000` becomes `JOB_TIMEOUT=6h`. Only `0` stays as it is.
- **Rename a pool whose name isn’t plain.** `POOL` must be 1 to 32 letters, digits, hyphens or underscores, or the pool won’t start.
- **Set `RETRY_DELAY` above zero.** Zero is refused.
- **On Linux, copy `deploy/testpilot.nft` to `/opt/testpilot` again.** Then check that no job in a VM needs a service on the host’s own addresses, as it can’t reach one any more.
- **Update the `backends` and `services` folders along with Testpilot.** Several of the fixes are in them.
- **Runners are named with a dot between the host and the pool**, such as `srv-a.linux-0-k3x9qd`. Change anything of yours that reads the old names.
- **On a Mac, build the macOS image again**, so that jobs start with a login’s environment and find Homebrew.
- **Don’t count on your own `~/.ssh/config` for guests.** ssh to a guest no longer reads it.
- **Stop a pool before you start it again.** A second copy now ends with an error, where it only warned.

## Upgrade

Download [1.0.0](https://github.com/testpilot-ci/testpilot/releases/tag/v1.0.0), change the names above, install its files, and drain each pool. It finishes the jobs it has, and starts again on the new version.

```sh
sudo install -m 755 testpilot /usr/local/bin/
sudo install -m 755 backends/* /opt/testpilot/backends/
sudo install -m 755 services/* /opt/testpilot/services/
sudo cp deploy/testpilot.nft /opt/testpilot/
sudo testpilot drain /etc/testpilot/host.env /etc/testpilot/pools/linux.env
```

`testpilot help setup` has the same steps for a Mac and for Windows, under Upgrading.

If something doesn’t work, please [file an issue](https://github.com/testpilot-ci/testpilot/issues).

<div class="try">
<p>Any machine can run your CI. Testpilot is free and open source.</p>
<a class="btn solid" href="../docs.html">Get started</a>
<a class="btn" href="https://github.com/testpilot-ci/testpilot">Star on GitHub</a>
</div>
