# Revoking a version and changing the key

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
