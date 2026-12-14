# Reference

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
| `--accept-repo-key-change` | Allow `repo.yaml` to hold a different key than the published repo.json. See [Rotating the repo key](keys.md#rotating-the-repo-key). |
| `--now TIME` | Pretend it is this UTC time. For tests. |
| `--check SRC` | Verify a published repo.json like a server (a path, a folder, or an https address). |
| `--cache FILE` | With `--check`: remembers the pinned key and the newest version. A lower version or another key then fails. |
| `--pin KEY` | With `--check`: require this repo public key (the `RW...` line). |
| `--deep` | With `--check`: also download and verify every package. |

Exit code 0 means fine, 1 means a check failed (the reasons are on standard error), 2 means a bad command line.
