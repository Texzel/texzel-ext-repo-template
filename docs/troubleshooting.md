# Troubleshooting

## "repo.yaml: `key` is not a minisign public key line."

You did not replace the placeholder. Paste the second line of `minisign.pub`.

## "The secret key is not the key in repo.yaml."

The secret in `TEXZEL_REPO_SECRET_KEY` and the `key` in `repo.yaml` are from different pairs. Check both.

## "The password is not right, or the key file is damaged."

The password secret is wrong. For a key made without a password, delete the secret `TEXZEL_REPO_KEY_PASSWORD` (GitHub does not store empty secrets).

## "No password."

The tool could not ask. Set `TEXZEL_REPO_KEY_PASSWORD`.

## "The package does not match the SHA-256 of the index."

The `.tzx` at the address is not the file that was listed. Never upload a different file for a published version. Release a new version.

## "The extension key changed."

`extensions/<id>.yaml` has another `key` than the published catalog. Put the old key back. A published extension keeps its key.

## "This version was published and is now missing."

Someone removed a version from `extensions/<id>.yaml`. Put it back and use `revoked.yaml` instead.

## "The previous repo.json does not verify against its own key."

`--previous` points at a file that was changed, or at the wrong file, or the `.minisig` is missing next to it.

## "That is a rotation of the repo key."

`repo.yaml` has a different key than the published catalog. If you rotate on purpose, follow [Rotating the repo key](keys.md#rotating-the-repo-key).

## "The repo went back from version N to M."

(from `--check` with a cache). The server or mirror serves an older catalog. Check your host's cache and your last publish. Delete the cache file only if you are sure.

## "repo.json ran out on ..."

The catalog expired. Run the `publish` workflow. The weekly schedule renews it. GitHub pauses scheduled workflows in a repo with no activity for 60 days, so run it by hand if that happens.

## A tag did nothing

The tag must look like `<id>-v<version>` and the commit must be on the default branch. Check the Actions tab. "The tag ... is not <id>-v<version>" means the shape is wrong. "the tag says ... but ... says ..." means the manifest and the tag differ: fix the manifest, commit, and use a new tag.

## The publish workflow cannot push to `main`

Branch protection blocks the bot. Allow the Actions bot to push, or turn the protection off for that branch, or list the version by hand with `tools/add_version.py` in a pull request.

## `texzel ext test` fails in CI but not here

CI uses the SDK from `requirements.txt` (tag `v0.7.0`). Install the same: `tools/ci.sh` makes `.venv` from it.

## A version uses hooks or credentials and is refused

The SDK only allows these in Verified versions, and a community repo cannot have any. Remove them from the manifest.
