# Self-hosted CI runner on Unraid

CI (`.github/workflows/ci.yml`) runs on a GitHub Actions runner in a Docker
container on the owner's Unraid server, because GitHub-hosted runners never
started jobs for this repository (each job ended with no runner assigned).

| | |
| --- | --- |
| Image | `ghcr.io/actions/actions-runner:2.338.2`, GitHub's official runner image ([Dockerfile](https://github.com/actions/runner/blob/main/images/Dockerfile)) |
| Container name | `github-runner-overlay` |
| Runner name | `unraid-overlay-1` |
| Labels | `self-hosted`, `linux`, `x64` (automatic) and `unraid` |
| Workflow target | `runs-on: [self-hosted, linux, unraid]` |
| Runner files and registration | Docker named volume `github-runner-overlay`, mounted at `/home/runner` |

The official image contains only the runner (in `/home/runner`, running as user
`runner`). It has no start-up script, so the `docker run` command below supplies
one: register once if not registered yet, then start the runner.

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
  Docker or other containers. The image includes the docker CLI, but with no
  socket it has nothing to talk to. The image gives the `runner` user
  passwordless `sudo`, so a job can be root *inside* the container; these two
  flags are what keep it there.
- **No long-lived token on the server.** It registers once with a one-hour
  registration token, then unsets it before the runner starts.

## 2. Get a registration token

On GitHub: **Settings → Actions → Runners → New self-hosted runner → Linux**.
Copy the token from the `./config.sh --url … --token XXXXX` line. It is valid
for one hour. Do not paste it anywhere else.

## 3. Start the container on Unraid

In the Unraid web terminal (or over SSH), replace `PASTE_TOKEN_HERE` with the
token from step 2 and run:

```bash
docker run -d --name github-runner-overlay --restart unless-stopped \
  -e RUNNER_TOKEN=PASTE_TOKEN_HERE \
  -v github-runner-overlay:/home/runner \
  ghcr.io/actions/actions-runner:2.338.2 \
  bash -c 'if [ ! -f .runner ]; then ./config.sh --unattended --url https://github.com/vladislav-orlovskiy/in-game-checklist-overlay --token "$RUNNER_TOKEN" --name unraid-overlay-1 --labels unraid --replace || exit 1; fi; unset RUNNER_TOKEN; exec ./run.sh'
```

What it does:

- **`-v github-runner-overlay:/home/runner`** is a *named* volume (not a folder
  path). On first start Docker copies the runner from the image into it. The
  registration files (`.runner`, `.credentials`) are written there too, so
  restarts and Unraid reboots skip registration.
- **The `bash -c` command** registers only when `.runner` is missing, adds the
  `unraid` label, then hands over to `run.sh`. `--replace` takes over the name
  if an older registration with the same name exists.

Using Unraid's Docker tab instead of the terminal: **Add Container**, repository
`ghcr.io/actions/actions-runner:2.338.2`, a Variable `RUNNER_TOKEN`, and the
`bash -c '…'` part in **Post Arguments** (advanced view). The Docker tab only
offers folder paths, not named volumes, so the terminal command is simpler here.

## 4. Check it registered

```bash
docker logs --tail 20 github-runner-overlay
```

Look for `Connected to GitHub` and `Listening for Jobs`. On GitHub, **Settings →
Actions → Runners** should list `unraid-overlay-1` as **Idle** with the labels
`self-hosted`, `Linux`, `X64`, `unraid`. CI runs that were waiting in the queue
start on it right away.

## Changing labels

The `--labels` flag in step 3 sets labels only at registration. To change them
later without re-registering:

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

- **Runner software** updates itself inside the volume (auto-update is on by
  default). GitHub stops sending jobs to runners that fall too far behind, so
  leave this on.
- **Image tag:** because the runner lives in the named volume, a new image tag
  alone does not replace it. To start from a newer image: remove the container
  and the volume (below), then repeat steps 2–3 with the new tag.
- **Remove:**

```bash
docker rm -f github-runner-overlay
```

```bash
docker volume rm github-runner-overlay
```

  Then delete `unraid-overlay-1` under Settings → Actions → Runners.

## When CI starts running real checks

The image is Ubuntu 24.04 (the .NET runtime-deps base) with the runner and the
docker CLI. Not checked: whether it has `uv` or the system libraries Qt needs.
The enabled CI will need to install uv in a step (for example
`astral-sh/setup-uv`) and run the tests with `QT_QPA_PLATFORM=offscreen`. The
offscreen tests pass on Linux, but in a bare Ubuntu container they first needed
`libegl1 libgl1 libxkbcommon0 libfontconfig1 libdbus-1-3`. The `runner` user
has passwordless `sudo`, so a CI step can `sudo apt-get install -y` them.
