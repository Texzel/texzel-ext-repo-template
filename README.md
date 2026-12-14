# Texzel extension repo template

A template for your own Texzel extension repo. Copy it, put in your key and your extension, push a tag, and you have a signed catalog at a web address. Texzel servers cannot add such catalogs yet (see [Status](#status-servers-cannot-add-repos-yet)).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/flow-dark.png">
    <img src="docs/img/flow-light.png" alt="Four steps: your repo made from the template, a pushed tag that makes GitHub Actions build and sign repo.json, GitHub Pages serving repo.json and its signature, and a Texzel server that pins your key, checks the signature and installs when the owner says yes. Adding a repo on a server is planned." width="90%">
  </picture>
</p>

## Contents

* [What this is](#what-this-is)
* [Trust model](#trust-model)
* [Status: servers cannot add repos yet](#status-servers-cannot-add-repos-yet)
* [Quick start](#quick-start)
* [What is in this folder](#what-is-in-this-folder)
* [Developing the extension](#developing-the-extension)
* [Publishing a version](#publishing-a-version)
* [An extension whose source lives somewhere else](#an-extension-whose-source-lives-somewhere-else)
* [A private repo for yourself](#a-private-repo-for-yourself)
* [Self hosting on any static host, and offline as a folder](#self-hosting-on-any-static-host-and-offline-as-a-folder)
* [Revoking a version](#revoking-a-version)
* [Rotating the repo key](#rotating-the-repo-key)
* [repo.json field reference](#repojson-field-reference)
* [Command reference: tools/build_repo.py](#command-reference-toolsbuild_repopy)
* [Gitea and Forgejo Actions](#gitea-and-forgejo-actions)
* [Troubleshooting](#troubleshooting)
* [Licence](#licence)

## What this is

**Texzel** is a server that turns recordings into tasks, notes and other results. An **extension** is a small add on for a Texzel server. It can react to events (for example "a task was confirmed"), call other services, or add actions. Each extension declares what it may touch (its permissions), and the owner of a Texzel server decides what to install.

A **repo** is a list of extensions that one maintainer publishes, the same idea as an apt source. It is two files on a web address:

* `repo.json`, the catalog: the repo's name, the maintainer, every extension with every version, the address and SHA-256 of each package, the permissions each version asks for, and a list of revoked versions.
* `repo.json.minisig`, a signature of `repo.json` made with the maintainer's **repo key** (a [minisign](https://jedisct1.github.io/minisign/) key).

A Texzel server that has the repo added reads `repo.json`, checks the signature against the key it pinned when the repo was added, and offers the extensions and their updates. The packages themselves (`.tzx` files) live wherever each entry says, usually a release of your code repository.

This template includes: the build tool, the signing, the checks, the GitHub Actions that publish on a tag, and one placeholder extension to start from.

## Trust model

There are two kinds of repo.

* The official Texzel repo. Texzel reviews the versions in it. A version that passed review is marked Verified and is signed with the Texzel key.
* A community repo, such as the one you make from this template. Texzel does not review it. Nobody at Texzel looks at your code or at your repo. A server owner adds your repo by its address, because they decided to trust you.

What that means in practice:

* The owner of a Texzel server decides which repos to add. Add a repo only if you trust its maintainer.
* When a repo is added, the server **pins the repo key** and shows its fingerprint. The owner should compare that fingerprint with one you published somewhere else (your website, your profile, a message), not only with the repo itself. If the key later changes, the server asks again. It never accepts a new key silently.
* After that the server checks the repo for new versions. It shows the owner each update with its changes and permissions, and installs nothing until the owner presses Update.
* Every version in a community repo has the level **community**. The tool refuses `verified`, because only Texzel can verify a version.
* Each package is signed. The key that signs an extension is **pinned at its first version** in the repo (the `key` of its file in `extensions/`). It may be the repo key or a different key. A later version signed by another key is refused.
* What the maintainer can do: ship any code that stays inside the permissions the manifest declares, and change what the repo offers whenever they like. What the maintainer cannot do: make a package run with more permissions than the owner saw and approved, or change a version after it was published without the SHA-256 changing (the server checks it).
* `repo.json` expires (30 days by default, set by `expires_days` in `repo.yaml`, never more than 90). A server does not use an expired catalog, so a stale copy cannot hide a revocation. The weekly publish job renews it. The expiry is optional: remove `expires_days` and `repo.json` has no `expires`. That is valid, but the repo then does not prove its list is current, and `--check` says so (see [Expiry](#expiry-of-the-list)).

## Status: servers cannot add repos yet

Texzel servers do **not** support adding repos yet. It is planned. This template defines **repo format 1**, so that server support and repos can be built against the same description.

You can test everything today without a server. `tools/build_repo.py --check` does what a server will do with a repo address:

```
.venv/bin/python tools/build_repo.py --check https://you.github.io/your-repo/repo.json --cache ~/.cache/my-repo.json
```

It checks the signature with the repo key, that the version did not go back, and that the list has not expired (a repo with no expiry passes, with a notice). Add `--deep` to also download every package and check its SHA-256, its signature and its permissions. Until servers can add repos, the way to put an extension on a server is `texzel ext install` from the [SDK](https://github.com/Texzel/texzel-ext/tree/v0.7.0#readme).

## Quick start

You need Python 3.12 or 3.13 (the SDK does not run on 3.14 yet), git, and a GitHub account (see [Gitea and Forgejo Actions](#gitea-and-forgejo-actions) for other hosts). [uv](https://docs.astral.sh/uv/) is used when it is installed, and plain `venv` otherwise.

### 1. Copy the template

On GitHub press "Use this template", or copy the folder and run `git init`. Name the new repo what you like, for example `texzel-extensions`. Make it **public** (see [A private repo for yourself](#a-private-repo-for-yourself) for the private case).

The `publish` workflow does nothing until you put your key in `repo.yaml` (step 4).

### 2. Set up the tools and run the tests

```
tools/ci.sh
```

This makes `.venv` with the Texzel extension SDK (pinned to tag `v0.7.0`) and `pytest`, runs the tests of the build tool, then runs `texzel ext test` for the placeholder extension. Everything should pass before you change anything.

### 3. Make the repo key

Keep it in a folder of its own, away from your personal extension key:

```
TEXZEL_EXT_KEYS=$HOME/.config/texzel-repo/mine .venv/bin/texzel ext keygen
```

It asks for a password and writes `minisign.key` (secret) and `minisign.pub` (public) in that folder. Make a copy of `minisign.key` and its password in a password manager. If you lose them you cannot publish again under this key. Never put `minisign.key` in the repo. The `.gitignore` blocks key files, but be careful anyway.

### 4. Fill in `repo.yaml`

Set `name`, `description`, `maintainer` and `homepage`. For `key`, paste the second line of `minisign.pub` (the line that starts with `RW`). Leave `expires_days: 30` as it is (see [Expiry](#expiry-of-the-list)).

### 5. Add the secrets and turn on Pages

In your GitHub repo:

* Settings, Secrets and variables, Actions: add the secret `TEXZEL_REPO_SECRET_KEY` (the whole text of `minisign.key`) and the secret `TEXZEL_REPO_KEY_PASSWORD` (its password). If the key has no password, do not create the second secret.
* Settings, Pages: set Source to "GitHub Actions".
* If you will use your own domain, add the repository variable `SITE_URL` (for example `https://extensions.example.com`). The default is `https://<account>.github.io/<repo>`.

### 6. Make the placeholder yours

The placeholder is in `src/io.github.your-account.hello`. The extension id must be a reversed name you control, such as `io.github.<your account>.<name>`, and the folder name must equal the id. To replace it, either rename the folder and edit `id`, `name`, `author`, `source` and `entry` in its `texzel-extension.yaml`, or delete it and make a new one with:

```
.venv/bin/texzel ext new "My Extension" --id io.github.you.my-extension --dir src/io.github.you.my-extension
```

Then run `tools/ci.sh` again.

### 7. Commit, push, and tag

The tag is the extension id, `-v`, and the version from the manifest:

```
git add -A
git commit -m "My extensions repo"
git push origin main
git tag io.github.you.my-extension-v0.1.0
git push origin io.github.you.my-extension-v0.1.0
```

The `release` workflow tests and packages the extension, signs it, makes a GitHub release with the `.tzx` and `.minisig`, lists the version in `extensions/<id>.yaml`, and the `publish` workflow builds and signs `repo.json` and puts it on Pages. The first publish takes a few minutes.

### 8. Check what you published

```
.venv/bin/python tools/build_repo.py --check https://you.github.io/texzel-extensions/repo.json --deep --cache ~/.cache/my-repo.json
```

It prints the **fingerprint** of your repo key. Publish that fingerprint somewhere people can see it, outside the repo as well. The page at `https://you.github.io/texzel-extensions/` shows it too.

## What is in this folder

| Path | What it is |
|---|---|
| `repo.yaml` | The identity of the repo: name, description, maintainer, homepage, the public repo key and `expires_days`. |
| `extensions/<id>.yaml` | One file per extension, in the same format as the official Texzel index file: id, name, kind, author, source, licence, the extension key and one entry per version. Written by `tools/add_version.py`. Empty at the start. |
| `revoked.yaml` | The versions that servers must stop running. |
| `src/<id>/` | The source of an extension that lives in this repo (optional). The placeholder `io.github.your-account.hello` is a small Safe extension that reads tasks and calls no network host. |
| `tools/build_repo.py` | Validates the repo, builds and signs `repo.json`, and checks a published repo. |
| `tools/add_version.py` | Adds one version of a signed package to `extensions/<id>.yaml`. |
| `tools/tag_info.py` | Reads a release tag. Used by the release workflow. |
| `tools/fetch_previous.sh` | Downloads the repo.json that is published now. |
| `tools/ci.sh` | Runs the tool tests and the tests of every extension in `src/`. |
| `tests/` | Tests for the tools, with throwaway keys made on the fly. |
| `LICENSE` | Apache License 2.0, for the template. Your extensions can use another licence. |
| `requirements.txt` | The SDK (pinned to `v0.7.0`) and pytest. |
| `.github/workflows/check.yml` | Pull request check. |
| `.github/workflows/release.yml` | Release on a tag `<id>-v<version>`. |
| `.github/workflows/publish.yml` | Builds, signs and publishes `repo.json` on Pages. |

## Developing the extension

The extension SDK has its own documentation: [github.com/Texzel/texzel-ext](https://github.com/Texzel/texzel-ext/tree/v0.7.0#readme). It explains manifests, permissions, events, actions, the test harness and `texzel ext dev`, which runs your extension against a fake Texzel server on your computer.

The short version, from the extension folder:

```
cd src/io.github.you.my-extension
../../.venv/bin/texzel ext validate
../../.venv/bin/texzel ext test
```

`validate` checks the manifest and the code. `test` also runs your pytest tests, checks the samples of your actions, and runs the extension once per declared event with the network closed.

Keep the version in `texzel-extension.yaml` and in the tag the same. A **risk level** is computed from the permissions in the manifest: Safe, Moderate or Extreme. The repo tool recomputes it and refuses a file that says something else. In a community repo, a version that uses hooks, `credentials`, or `tier: system` is refused, because the SDK requires a Verified version for those and Texzel does not verify community repos.

## Publishing a version

For an extension in `src/`:

1. Change the code. Raise `version` in `texzel-extension.yaml`.
2. Run `tools/ci.sh`.
3. Commit and push to `main`.
4. Tag the commit `<id>-v<version>` and push the tag.

The release workflow does the rest. It refuses a tag that is not on the default branch, or whose version does not match the manifest. **A published version never changes.** If something is wrong, release a new version number.

To publish by hand (no GitHub Actions, any host), from the repo folder:

```
export TEXZEL_EXT_KEYS=$HOME/.config/texzel-repo/mine
.venv/bin/texzel ext package --path src/io.github.you.my-extension --out dist
.venv/bin/texzel ext sign dist/io.github.you.my-extension-0.2.0.tzx
```

Upload the `.tzx` and the `.minisig` to a stable https address, then:

```
.venv/bin/python tools/add_version.py dist/io.github.you.my-extension-0.2.0.tzx \
  --artifact-url https://example.com/files/io.github.you.my-extension-0.2.0.tzx \
  --signature-url https://example.com/files/io.github.you.my-extension-0.2.0.tzx.minisig \
  --commit "$(git rev-parse HEAD)"
```

Then build and sign the catalog:

```
export TEXZEL_REPO_SECRET_KEY_FILE=$HOME/.config/texzel-repo/mine/minisign.key
tools/fetch_previous.sh https://example.com/repo previous
.venv/bin/python tools/build_repo.py --previous previous/repo.json --out site
```

(`fetch_previous.sh` downloads the catalog that is published now into `previous/`, and writes nothing when nothing is published yet. For the very first publish leave out `--previous`. Later publishes need it, so the version number keeps growing.) Upload the `site` folder to your host. Renew it at least every 30 days, even when nothing changed. Running the same build again with `--previous` makes version N+1 with a new expiry.

The build checks every version of every extension. It refuses to build when a package is missing, when a SHA-256 or signature does not match, when a permission list or risk level does not match the package, when an extension key changed, or when a published version was removed or changed.

## An extension whose source lives somewhere else

An extension does not have to live in this repo. Keep it in its own code repository (or on your computer), and list its packages here.

1. Build and sign the package where the source is: `texzel ext package`, then `texzel ext sign`. Use the extension's own key. The key is pinned here at the first version.
2. Upload the `.tzx` and `.minisig` to a stable https address (a release of that repository is fine).
3. Run `tools/add_version.py` with the package, the two addresses, and `--commit` set to the full commit of the **other** repository that the package was built from. Add `--key RW...` with the extension's public key on the first version. Without `--key` the repo key is used.
4. Commit `extensions/<id>.yaml` to this repo and push to `main`. The `publish` workflow rebuilds and signs `repo.json`.

There is no `src/<id>` folder and no tag for such an extension. Tags in this repo are only for extensions in `src/`.

## A private repo for yourself

A repo for your own servers does not have to be public. What matters is that your Texzel server can fetch `repo.json`, `repo.json.minisig` and the packages over https. Format 1 has no sign in step, so a server fetches these addresses as they are.

* Keep the source repo private, and publish the site privately. Build locally or in your own CI, and host the `site` folder (and the packages) on something only you can reach: a web server on your LAN, a private network such as Tailscale, or a static host with its own access control. Package addresses in `extensions/<id>.yaml` can point at the same host.
* GitHub Pages for a private repo needs a paid plan, and the published site is public unless your plan supports private Pages. Check before you rely on it.
* The release workflow makes releases in the same repo and the tool downloads packages from the addresses in the entries, so with a private repo the package addresses would need a sign in. Use the manual flow above, or run `tools/build_repo.py --artifacts dist` in your own CI with the packages in a folder (the tool looks there first and downloads nothing).
* The trust model is the same: your server pins your repo key.

## Self hosting on any static host, and offline as a folder

The published result is a folder with three files:

```
site/
  repo.json
  repo.json.minisig
  index.html        (a human readable page, optional)
```

Any static host works: nginx, Caddy, S3, Cloudflare Pages, Netlify, a Raspberry Pi. Two rules: serve the files over https, and never serve an old `repo.json` after a new one is out (a long cache time delays updates and servers refuse to go back to a lower version). The `repo.json.minisig` must be next to `repo.json` with that exact name.

The address of the repo is the address of `repo.json`, or the folder that holds it.

Offline, `tools/build_repo.py --check ./site` reads a folder or a file, so you can verify a catalog that was copied on a USB stick. Put the packages in a folder and pass `--artifacts that-folder` (the tool matches the packages by file name, so the address in the entry can be the address you will host them at later). A Texzel server adds repos by address only. For a server with no network, install the `.tzx` file itself.

## Revoking a version

Revoking tells servers to stop running a version, for example one that sends data where it should not. Add its entry to `revoked.yaml`:

```yaml
revoked:
  - id: io.github.you.my-extension
    version: "0.1.0"
    sha256: 0d334288639c498bd9c9504b8093acba926c18d8aeef9e6e9292a7ee131a8225
    reason: Sends transcripts to a host it does not declare.
    at: "2026-12-05"
```

The `sha256` is the SHA-256 of the `.tzx` file (it is in the version's entry in `extensions/<id>.yaml`). Put the version in quotes. Commit and push to `main`. The `publish` workflow runs when `revoked.yaml` changes, so the new `repo.json` comes out within minutes. A server that sees its installed package on the list stops it.

Do not delete a version from `extensions/<id>.yaml` to take it away. The tool refuses that. Revoke it instead, and release a fixed version.

The list is inside the signed `repo.json`, so it is signed by your repo key and it expires with the catalog.

### Expiry of the list

`expires_days` in `repo.yaml` is on by default in this template (`expires_days: 30`). Each publish sets `expires` in `repo.json` that many days after `generated`, and the weekly publish job keeps renewing it, so an old copy of the catalog stops being used. This is what lets a server trust that the revocation list it sees is current.

* The value is a whole number from 1 to 90. The build refuses more, and `--check` refuses a published `repo.json` whose `expires` is more than 90 days after `generated`. Servers do the same.
* The expiry is optional. Without `expires_days` (and without `--days`), `repo.json` has no `expires` and is valid. `--check` then prints a notice: "This repo does not prove its list is current." A mirror or host could keep serving an old copy, and a revocation would not reach the server. Choose this only when something else already keeps the list current. Keep the weekly publish workflow if you set an expiry: it is what renews it.
* `--days N` overrides `expires_days` for one build.

## Rotating the repo key

Rotate the key when it may have leaked, or when you lose the password. Servers pinned the old key, so this is a visible event.

### What owners see

A server that follows your repo sees `repo.json` signed by a key that is not the pinned one. It stops using the repo (no updates), keeps running what is installed, and asks its owner to accept the new key, showing the old and the new fingerprint. Nothing changes until the owner accepts. Tell your users the new fingerprint **outside the repo** (your website, a message), because if the old key leaked, an attacker could publish a repo that says anything.

### Steps

1. Make a new key pair (`texzel ext keygen` with a new `TEXZEL_EXT_KEYS` folder).
2. Put the new public key in `repo.yaml`.
3. Extensions first signed with the old repo key stay pinned to it, and the key of a published extension never changes. If the old key leaked, those extensions need a new id, or a new repo. If you only want to move on, keep signing them with the old key: save the old secret key as the secret `TEXZEL_EXT_SECRET_KEY` (and its password as `TEXZEL_EXT_KEY_PASSWORD`). The release workflow signs with that key when it is set. A new extension after a rotation needs `--key` with the public key it is signed with when you run `tools/add_version.py` by hand.
4. Replace the secrets `TEXZEL_REPO_SECRET_KEY` and `TEXZEL_REPO_KEY_PASSWORD` with the new ones.
5. Set the repository variable `ACCEPT_REPO_KEY_CHANGE` to `true`, run the `publish` workflow, then delete the variable. The build refuses a key that differs from the published `repo.json` unless you pass `--accept-repo-key-change`. By hand: `tools/build_repo.py --previous previous/repo.json --accept-repo-key-change`.
6. Announce the new fingerprint.

The version number keeps growing across the rotation, so the new catalog is not older than the one servers hold.

## repo.json field reference

`repo.json` is UTF-8 JSON with 2 space indent and a final newline. The signature covers the exact bytes of the file, so a server must verify the file before it parses it.

| Field | Type | Meaning |
|---|---|---|
| `format` | integer | The repo format. This document defines `1`. A reader that does not know the number must not use the repo. |
| `name` | string | The repo name, up to 60 characters. |
| `description` | string | One or two sentences about the repo. |
| `maintainer` | object | `{name, url}`. `url` is an https address and may be left out. |
| `homepage` | string | An https address with more about the repo. |
| `key` | string | The repo public key: the base64 line of a minisign public key (starts with `RW`). Servers pin it when the repo is added. |
| `version` | integer | Starts at 1 and grows by 1 with every publish. A server refuses a version lower than the newest it has seen, and refuses the same number with different content. |
| `generated` | string | UTC time of the build, like `2026-12-11T08:00:00Z`. |
| `expires` | string | Optional. UTC time after which a server must not use this file, at most 90 days after `generated`. The template writes 30 days (`expires_days` in `repo.yaml`). A date without a time is not valid. Without it the file never expires, and a server shows that the repo does not prove its list is current. |
| `extensions` | list | One entry per extension, each in the format of an official Texzel index file (below). |
| `revoked` | list | Revoked versions (below). Can be empty. |

An entry of `extensions` has the same fields as an official index file (`extensions/<id>.yaml`), described in the SDK README under [The extension index](https://github.com/Texzel/texzel-ext/tree/v0.7.0#the-extension-index):

* `id`, `name`, `kind` (`code`, `remote` or `no-code`), `author` (`{name, url}`), `source`, `licence`, `summary`.
* `key`: the extension's public key, **required in a repo**, pinned at the first version.
* `versions`: a list of entries with `version`, `released` (a date), `texzel` (the server versions it works with), `level` (always `community` here), `risk` (`safe`, `moderate` or `extreme`, computed from the manifest), `commit` (the full 40 character commit of the source; none for a remote extension), `artifact` (the https address of the `.tzx`), `sha256`, `signature` (the https address of the `.minisig`) and `permissions` (`data`, `network`, `hooks`, `outward_actions`).

An entry of `revoked` has `id`, `version`, `sha256` (64 lower case hex characters), `reason` and `at` (a date). All are text. The package is identified by `sha256`.

`repo.json.minisig` is a minisign signature (prehashed, `ED`) of the bytes of `repo.json`, made with the key in `key`. Its signed (trusted) comment is exactly

```
texzel-repo <version> <sha256 of repo.json>
```

so a signature belongs to one version of one file. The fingerprint a server shows is the SHA-256 of the 42 bytes inside the `key` line, in upper case hex in groups of 8 characters.

A server should do this, in this order. `--check` covers steps 1 to 4. `--deep` adds the package checks of step 5, but not the lookup in `revoked`.

1. Fetch `repo.json` and `repo.json.minisig`.
2. If a key is pinned, require that `key` is that key. If not, the owner confirms the fingerprint (first use).
3. Verify the signature with that key. Only then read the file.
4. Check `format`, the signed comment (version and SHA-256), that `now` is before `expires` (when there is one) and that `expires` is at most 90 days after `generated`, and that `version` is not lower than the cached one. With no `expires`, say that the repo does not prove its list is current.
5. At install or update of an extension version: download the package, check its SHA-256 and its signature with the extension's pinned `key`, check that the permissions and risk in the manifest match the entry, and show the owner the permissions before they confirm. Look for the package's SHA-256 in `revoked`.

## Command reference: tools/build_repo.py

Run it with the `.venv` Python (it needs the SDK): `.venv/bin/python tools/build_repo.py ...`

| Option | Meaning |
|---|---|
| (none) | Build: check everything, write `site/repo.json`, `site/repo.json.minisig`, `site/index.html`. Then check the result as a server would. |
| `--validate-only` | Run every check, write nothing, need no secret key. Used for pull requests. |
| `--previous SRC` | The published repo.json (a path, a folder or an https address). Needed from the second publish on. Gives the version number, pins the extension keys, and finds removed or changed versions. |
| `--secret-key FILE` | The repo secret key. Or set `TEXZEL_REPO_SECRET_KEY_FILE` (a path) or `TEXZEL_REPO_SECRET_KEY` (the text of the key). The key is never printed and never written inside the repo. |
| password | `TEXZEL_REPO_KEY_PASSWORD` (an empty value means no password), or a prompt. |
| `--artifacts DIR` | A folder with `.tzx` and `.minisig` files. Packages are looked up here by file name before any download. |
| `--days N` | Days until `repo.json` expires, 1 to 90. Default: `expires_days` of `repo.yaml` (30 in the template). With neither, `repo.json` has no `expires`. |
| `--out DIR` | Output folder. Default `site`. |
| `--url URL` | The address of the published site, shown in `index.html`. |
| `--accept-repo-key-change` | Allow `repo.yaml` to hold a different key than the published repo.json. See [Rotating the repo key](#rotating-the-repo-key). |
| `--now TIME` | Pretend it is this UTC time. For tests. |
| `--check SRC` | Verify a published repo.json like a server (a path, a folder, or an https address). |
| `--cache FILE` | With `--check`: remembers the pinned key and the newest version. A lower version or another key then fails. |
| `--pin KEY` | With `--check`: require this repo public key (the `RW...` line). |
| `--deep` | With `--check`: also download and verify every package. |

Exit code 0 means fine, 1 means a check failed (the reasons are on standard error), 2 means a bad command line.

## Gitea and Forgejo Actions

The workflows are written for GitHub. Gitea and Forgejo run most GitHub Actions workflows, with these differences:

* The workflow folder is `.gitea/workflows` or `.forgejo/workflows`. Gitea also reads `.github/workflows` when `.gitea/workflows` does not exist, Forgejo should be checked for the version you run.
* There is no GitHub Pages. Remove the `environment`, `actions/upload-pages-artifact` and `actions/deploy-pages` steps from `publish.yml`, and publish `site/` another way: push it to a `pages` branch and serve it with Codeberg Pages or a Forgejo pages setup, copy it to a web server with `rsync` or `scp`, or upload it to an object store. Set `SITE_URL` to where it ends up so `fetch_previous.sh` can find the previous catalog.
* There is no `gh` command. Make the release with the API of your instance (`curl` with a token), or with the `tea` tool, and upload the `.tzx` and `.minisig` as release assets. The download address of a Gitea release asset is `https://HOST/OWNER/REPO/releases/download/TAG/FILE`, so `add_version.py` gets the same style of address.
* `github.token`, `github.repository` and similar expressions also exist in Gitea Actions, but pushing to the default branch needs a token with write access (a repository secret) if branch protection is on. The release workflow starts `publish.yml` with `gh workflow run`. Without `gh`, put the publish steps at the end of `release.yml` instead.
* Runners are your own. `ubuntu-latest` must match a label of a runner you registered, and the runner needs Python 3.12 and `curl`.
* Secrets work the same way: `TEXZEL_REPO_SECRET_KEY` and `TEXZEL_REPO_KEY_PASSWORD`.

## Troubleshooting

### "repo.yaml: `key` is not a minisign public key line."

You did not replace the placeholder. Paste the second line of `minisign.pub`.

### "The secret key is not the key in repo.yaml."

The secret in `TEXZEL_REPO_SECRET_KEY` and the `key` in `repo.yaml` are from different pairs. Check both.

### "The password is not right, or the key file is damaged."

The password secret is wrong. For a key made without a password, delete the secret `TEXZEL_REPO_KEY_PASSWORD` (GitHub does not store empty secrets).

### "No password."

The tool could not ask. Set `TEXZEL_REPO_KEY_PASSWORD`.

### "The package does not match the SHA-256 of the index."

The `.tzx` at the address is not the file that was listed. Never upload a different file for a published version. Release a new version.

### "The extension key changed."

`extensions/<id>.yaml` has another `key` than the published catalog. Put the old key back. A published extension keeps its key.

### "This version was published and is now missing."

Someone removed a version from `extensions/<id>.yaml`. Put it back and use `revoked.yaml` instead.

### "The previous repo.json does not verify against its own key."

`--previous` points at a file that was changed, or at the wrong file, or the `.minisig` is missing next to it.

### "That is a rotation of the repo key."

`repo.yaml` has a different key than the published catalog. If you rotate on purpose, follow [Rotating the repo key](#rotating-the-repo-key).

### "The repo went back from version N to M."

(from `--check` with a cache). The server or mirror serves an older catalog. Check your host's cache and your last publish. Delete the cache file only if you are sure.

### "repo.json ran out on ..."

The catalog expired. Run the `publish` workflow. The weekly schedule renews it. GitHub pauses scheduled workflows in a repo with no activity for 60 days, so run it by hand if that happens.

### A tag did nothing

The tag must look like `<id>-v<version>` and the commit must be on the default branch. Check the Actions tab. "The tag ... is not <id>-v<version>" means the shape is wrong. "the tag says ... but ... says ..." means the manifest and the tag differ: fix the manifest, commit, and use a new tag.

### The publish workflow cannot push to `main`

Branch protection blocks the bot. Allow the Actions bot to push, or turn the protection off for that branch, or list the version by hand with `tools/add_version.py` in a pull request.

### `texzel ext test` fails in CI but not here

CI uses the SDK from `requirements.txt` (tag `v0.7.0`). Install the same: `tools/ci.sh` makes `.venv` from it.

### A version uses hooks or credentials and is refused

The SDK only allows these in Verified versions, and a community repo cannot have any. Remove them from the manifest.

## Licence

Apache License 2.0, see `LICENSE`. Change what you like. The name Texzel and its logo are not open licensed: you can say "for Texzel", but do not present your repo as an official one ([trademark policy](https://github.com/Texzel/texzel-ext/blob/main/TRADEMARKS.md)).
