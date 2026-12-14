# Developing and publishing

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
