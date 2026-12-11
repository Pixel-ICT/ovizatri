# Update repositories (dnf and apt)

Served at https://ovizatri.prithusanyal.com from prithuzserver:

- `/srv/ovizatri/www` – the site (nginx container `ovizatri-web` on 127.0.0.1:8099,
  published through the Cloudflare tunnel).
- `/srv/ovizatri/bin/publish.sh <dir>` – signs and adds the .rpm/.deb files in `<dir>`.
- `/srv/ovizatri/bin/fetch.sh` – publishes the newest successful `build`/`package`
  CI run (needs `gh` logged in on the server); run by `ovizatri-fetch.timer`.
- Signing key: `~/.ovizatri-gnupg` on the server, fingerprint
  `1C57599CE898B0F7D7957CE217D53BCDF264C6C7`. Public key: `/ovizatri.asc`.

Every package build gets a release number from its UTC build time
(`scripts/package.sh`), so dnf and apt see each build as an update.
