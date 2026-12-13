# Self-hosted CI runner on Unraid

CI (`.github/workflows/ci.yml`) runs on a GitHub Actions runner in a Docker
container on the owner's Unraid server, because GitHub-hosted runners are
blocked by a billing problem on the owner's GitHub account (each job ended with
no runner assigned). Self-hosted runners are not billed.

The community image is used rather than GitHub's official
`ghcr.io/actions/actions-runner`, because it registers itself from environment
variables and keeps its registration across restarts; the official image needs
a hand-written start command for both. (Owner's decision, 2026-12-13.)

| | |
| --- | --- |
| Image | `myoung34/github-runner:2.338.2-ubuntu-noble` ([source](https://github.com/myoung34/docker-github-actions-runner)) |
| Container name | `github-runner-overlay` |
| Runner name | `unraid-overlay-1` |
| Labels | `self-hosted`, `linux`, `x64` (automatic) and `unraid` |
| Workflow target | `runs-on: [self-hosted, linux, unraid]` |
| Registration data | `/mnt/user/appdata/github-runner-overlay/` |

## 1. Lock down fork pull requests first

This repository is public. Anyone can open a pull request from a fork, and a
fork can change the workflow file, so without approval its code would run on
the Unraid server. GitHub's own guidance is to use self-hosted runners only
with private repositories.

Before starting the runner, on GitHub: **Settings → Actions → General → Approval
for running fork pull request workflows from contributors → Require approval for
all external contributors** → Save.

Then never approve a fork's workflow run without reading its changes to
`.github/`. The `if:` guard in `ci.yml` skips fork pull requests, but it is only
a default: a fork can edit it.

Other safeguards in the setup below:

- **No Docker socket or `--privileged` flag**, so a job cannot reach the host's
  Docker or other containers. The image runs jobs as root *inside* the
  container by default (`RUN_AS_ROOT=true`); these two flags are what keep
  them there.
- **No long-lived token on the server.** It registers once with a one-hour
  registration token and keeps its registration in the appdata folder.
- **`UNSET_CONFIG_VARS=true`**, so the runner's settings are not visible to
  workflow steps.

## 2. Get a registration token

On GitHub: **Settings → Actions → Runners → New self-hosted runner → Linux**.
Copy the token from the `./config.sh --url … --token XXXXX` line. It is valid
for one hour. Do not paste it anywhere else.

## 3. Start the container on Unraid

In the Unraid web terminal (or over SSH), create the folder:

```bash
mkdir -p /mnt/user/appdata/github-runner-overlay
```

Start the runner. Replace `PASTE_TOKEN_HERE` with the token from step 2:

```bash
docker run -d --name github-runner-overlay --restart unless-stopped \
  -e RUNNER_SCOPE=repo \
  -e REPO_URL=https://github.com/vladislav-orlovskiy/in-game-checklist-overlay \
  -e RUNNER_NAME=unraid-overlay-1 \
  -e LABELS=unraid \
  -e RUNNER_TOKEN=PASTE_TOKEN_HERE \
  -e CONFIGURED_ACTIONS_RUNNER_FILES_DIR=/runner/data \
  -e DISABLE_AUTOMATIC_DEREGISTRATION=true \
  -e UNSET_CONFIG_VARS=true \
  -v /mnt/user/appdata/github-runner-overlay:/runner/data \
  myoung34/github-runner:2.338.2-ubuntu-noble
```

What the settings do:

- **`CONFIGURED_ACTIONS_RUNNER_FILES_DIR`** keeps the registration in the
  appdata folder, so restarts and Unraid reboots reuse it instead of needing a
  new token.
- **`DISABLE_AUTOMATIC_DEREGISTRATION`** stops the container from unregistering
  itself whenever it is stopped. Without it, every restart would need a fresh
  token.

Using Unraid's Docker tab instead of the terminal: **Add Container**, repository
`myoung34/github-runner:2.338.2-ubuntu-noble`, add each `-e` above as a Variable
and the `-v` as a Path, restart policy "unless-stopped".

## 4. Check it registered

```bash
docker logs --tail 20 github-runner-overlay
```

Look for `Connected to GitHub` and `Listening for Jobs`. On GitHub, **Settings →
Actions → Runners** should list `unraid-overlay-1` as **Idle** with the labels
`self-hosted`, `Linux`, `X64`, `unraid`. Then re-run the latest CI run, or push a
commit; the `checks` job should be picked up by this runner.

## Changing labels

Labels added at registration come from `LABELS`. To change them later without
re-registering:

- **On GitHub:** Settings → Actions → Runners → `unraid-overlay-1`, then edit
  the labels.
- **With the `gh` CLI on your own machine** (the cloud sessions cannot reach
  this part of the API). List the runners and their ids:

```bash
gh api repos/vladislav-orlovskiy/in-game-checklist-overlay/actions/runners --jq '.runners[] | {id, name, status, labels: [.labels[].name]}'
```

Add a label (replace `RUNNER_ID`):

```bash
gh api -X POST repos/vladislav-orlovskiy/in-game-checklist-overlay/actions/runners/RUNNER_ID/labels -f "labels[]=unraid"
```

Replace all custom labels (the automatic ones stay):

```bash
gh api -X PUT repos/vladislav-orlovskiy/in-game-checklist-overlay/actions/runners/RUNNER_ID/labels -f "labels[]=unraid" -f "labels[]=docker"
```

If you rename or remove the `unraid` label, change `runs-on` in
`.github/workflows/ci.yml` to match, or jobs will wait for a runner forever.

## Updating and removing

- **Runner software** updates itself (auto-update is on). GitHub stops sending
  jobs to runners that fall too far behind, so leave this on.
- **Image:** bump the pinned tag in step 3 and in this file, then recreate the
  container. The registration in appdata is reused.
- **Remove:** `docker rm -f github-runner-overlay`, then delete the runner under
  Settings → Actions → Runners, and delete
  `/mnt/user/appdata/github-runner-overlay`.

## Forks of this repository

CI only targets self-hosted runners, by decision (2026-12-13). GitHub cannot
fall back to a GitHub-hosted runner when no self-hosted one is free: a job runs
only on a runner that has all its `runs-on` labels, and waits in the queue
otherwise. So in a fork, CI jobs queue forever until the fork owner either:

- runs their own self-hosted runner with the `unraid` label (this guide, with
  their repository URL in `REPO_URL`); or
- changes `runs-on` in `.github/workflows/ci.yml` to a GitHub-hosted image such
  as `windows-latest` or `ubuntu-latest`.

The README says the same under "CI and forks".

## When CI starts running real checks

The image is Ubuntu 24.04; its package list is in the image's
`build/config.json`. Not checked: whether it already has `uv` or the system
libraries Qt needs. The enabled CI will need to install uv in a step (for
example `astral-sh/setup-uv`) and run the tests with `QT_QPA_PLATFORM=offscreen`.
The offscreen tests pass on Linux, but in a bare Ubuntu container they first
needed `libegl1 libgl1 libxkbcommon0 libfontconfig1 libdbus-1-3`.
