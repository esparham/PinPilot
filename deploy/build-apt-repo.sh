#!/usr/bin/env bash
set -euo pipefail

: "${PINPILOT_APT_SIGNING_KEY:?Set PINPILOT_APT_SIGNING_KEY to the armored repository private key}"
cd "${1:?Usage: build-apt-repo.sh REPOSITORY_DIRECTORY}"
export GNUPGHOME
GNUPGHOME=$(mktemp -d)
trap 'rm -rf -- "$GNUPGHOME"' EXIT
printf '%s\n' "$PINPILOT_APT_SIGNING_KEY" | gpg --batch --import
unset PINPILOT_APT_SIGNING_KEY
fingerprint=$(gpg --batch --with-colons --list-secret-keys | awk -F: '$1 == "fpr" && !found++ { print $10 }')
test -n "$fingerprint"

distribution=dists/trixie
for architecture in armhf arm64; do
    index="$distribution/main/binary-$architecture/Packages"
    mkdir -p "$(dirname "$index")"
    dpkg-scanpackages --multiversion --arch "$architecture" pool /dev/null > "$index"
    gzip -n -k -f "$index"
done

release=$(apt-ftparchive \
    -o APT::FTPArchive::Release::Origin=PinPilot \
    -o APT::FTPArchive::Release::Label=PinPilot \
    -o APT::FTPArchive::Release::Suite=trixie \
    -o APT::FTPArchive::Release::Codename=trixie \
    -o 'APT::FTPArchive::Release::Architectures=armhf arm64' \
    -o APT::FTPArchive::Release::Components=main \
    release "$distribution")
printf '%s\n' "$release" > "$distribution/Release"
gpg --batch --yes --local-user "$fingerprint" --clearsign \
    --output "$distribution/InRelease" "$distribution/Release"
gpg --batch --yes --local-user "$fingerprint" --armor --detach-sign \
    --output "$distribution/Release.gpg" "$distribution/Release"
gpg --batch --armor --export "$fingerprint" > pinpilot-archive-keyring.asc
