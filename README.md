# Texzel extension repo template

A template for your own Texzel extension repo. Copy it, put in your key and your extension, push a tag, and you have a signed catalog at a web address. Texzel servers cannot add such catalogs yet (see [Status](#status-servers-cannot-add-repos-yet)).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/flow-dark.png">
    <img src="docs/img/flow-light.png" alt="Four steps: your repo made from the template, a pushed tag that makes GitHub Actions build and sign repo.json, GitHub Pages serving repo.json and its signature, and a Texzel server that pins your key, checks the signature and installs when the owner says yes. Adding a repo on a server is planned." width="90%">
  </picture>
</p>

## What this is

**Texzel** is a server that turns recordings into tasks, notes and other results. An **extension** is a small add on for a Texzel server. It can react to events (for example "a task was confirmed"), call other services, or add actions. Each extension declares what it may touch (its permissions), and the owner of a Texzel server decides what to install.

A **repo** is a list of extensions that one maintainer publishes, the same idea as an apt source. It is two files on a web address:

* `repo.json`, the catalog: the repo's name, the maintainer, every extension with every version, the address and SHA-256 of each package, the permissions each version asks for, and a list of revoked versions.
* `repo.json.minisig`, a signature of `repo.json` made with the maintainer's **repo key** (a [minisign](https://jedisct1.github.io/minisign/) key).

A Texzel server that has the repo added reads `repo.json`, checks the signature against the key it pinned when the repo was added, and offers the extensions and their updates. The packages themselves (`.tzx` files) live wherever each entry says, usually a release of your code repository.

This template includes: the build tool, the signing, the checks, the GitHub Actions that publish on a tag, and one placeholder extension to start from.

## Status: servers cannot add repos yet

Texzel servers do **not** support adding repos yet. It is planned. This template defines **repo format 1**, so that server support and repos can be built against the same description.

You can test everything today without a server. `tools/build_repo.py --check` does what a server will do with a repo address:

```
.venv/bin/python tools/build_repo.py --check https://you.github.io/your-repo/repo.json --cache ~/.cache/my-repo.json
```

It checks the signature with the repo key, that the version did not go back, and that the list has not expired (a repo with no expiry passes, with a notice). Add `--deep` to also download every package and check its SHA-256, its signature and its permissions. Until servers can add repos, the way to put an extension on a server is `texzel ext install` from the [SDK](https://github.com/Texzel/texzel-ext/tree/v0.7.0#readme).

## Quick start

You need Python 3.12 or 3.13 (the SDK does not run on 3.14 yet), git, and a GitHub account (see [Gitea and Forgejo Actions](docs/hosting.md#gitea-and-forgejo-actions) for other hosts). [uv](https://docs.astral.sh/uv/) is used when it is installed, and plain `venv` otherwise.

### 1. Copy the template

On GitHub press "Use this template", or copy the folder and run `git init`. Name the new repo what you like, for example `texzel-extensions`. Make it **public** (see [A private repo for yourself](docs/hosting.md#a-private-repo-for-yourself) for the private case).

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

Set `name`, `description`, `maintainer` and `homepage`. For `key`, paste the second line of `minisign.pub` (the line that starts with `RW`). Leave `expires_days: 30` as it is (see [Expiry](docs/keys.md#expiry-of-the-list)).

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

## Documentation

| Page | What is in it |
|---|---|
| [Trust model](docs/trust.md) | What a server checks, and what the owner of a server sees |
| [Developing and publishing](docs/publishing.md) | Work on the extension, publish a version, or publish code that lives in another repo |
| [Other ways to host](docs/hosting.md) | A private repo, any static host, an offline folder, Gitea and Forgejo |
| [Revoking a version and changing the key](docs/keys.md) | Take back a bad version, or move to a new key |
| [Reference](docs/reference.md) | Every field of `repo.json` and every option of `tools/build_repo.py` |
| [Troubleshooting](docs/troubleshooting.md) | Each error message, its cause and its fix |

## Licence

Apache License 2.0, see `LICENSE`. Change what you like. The name Texzel and its logo are not open licensed: you can say "for Texzel", but do not present your repo as an official one ([trademark policy](https://github.com/Texzel/texzel-ext/blob/main/TRADEMARKS.md)).
