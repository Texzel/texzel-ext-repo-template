# Trust model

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
* `repo.json` expires (30 days by default, set by `expires_days` in `repo.yaml`, never more than 90). A server does not use an expired catalog, so a stale copy cannot hide a revocation. The weekly publish job renews it. The expiry is optional: remove `expires_days` and `repo.json` has no `expires`. That is valid, but the repo then does not prove its list is current, and `--check` says so (see [Expiry](keys.md#expiry-of-the-list)).
