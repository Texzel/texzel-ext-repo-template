# Other ways to host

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

## Gitea and Forgejo Actions

The workflows are written for GitHub. Gitea and Forgejo run most GitHub Actions workflows, with these differences:

* The workflow folder is `.gitea/workflows` or `.forgejo/workflows`. Gitea also reads `.github/workflows` when `.gitea/workflows` does not exist, Forgejo should be checked for the version you run.
* There is no GitHub Pages. Remove the `environment`, `actions/upload-pages-artifact` and `actions/deploy-pages` steps from `publish.yml`, and publish `site/` another way: push it to a `pages` branch and serve it with Codeberg Pages or a Forgejo pages setup, copy it to a web server with `rsync` or `scp`, or upload it to an object store. Set `SITE_URL` to where it ends up so `fetch_previous.sh` can find the previous catalog.
* There is no `gh` command. Make the release with the API of your instance (`curl` with a token), or with the `tea` tool, and upload the `.tzx` and `.minisig` as release assets. The download address of a Gitea release asset is `https://HOST/OWNER/REPO/releases/download/TAG/FILE`, so `add_version.py` gets the same style of address.
* `github.token`, `github.repository` and similar expressions also exist in Gitea Actions, but pushing to the default branch needs a token with write access (a repository secret) if branch protection is on. The release workflow starts `publish.yml` with `gh workflow run`. Without `gh`, put the publish steps at the end of `release.yml` instead.
* Runners are your own. `ubuntu-latest` must match a label of a runner you registered, and the runner needs Python 3.12 and `curl`.
* Secrets work the same way: `TEXZEL_REPO_SECRET_KEY` and `TEXZEL_REPO_KEY_PASSWORD`.
