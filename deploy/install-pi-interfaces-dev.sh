#!/bin/sh
# Install only the Raspberry Pi interface helper for a local development account.
set -eu

if [ "$(id -u)" -ne 0 ] || [ "$#" -gt 1 ] || [ -z "${1:-${SUDO_USER:-}}" ]; then
    echo "Usage: sudo sh deploy/install-pi-interfaces-dev.sh [development-user]" >&2
    exit 2
fi

dev_uid=$(id -u -- "${1:-$SUDO_USER}")
if [ "$dev_uid" -eq 0 ]; then
    echo "Select the unprivileged user running the development backend." >&2
    exit 2
fi
if [ ! -x /usr/bin/raspi-config ] || ! grep -aq '^Raspberry Pi ' /sys/firmware/devicetree/base/model; then
    echo "This helper requires a Raspberry Pi with raspi-config installed." >&2
    exit 1
fi

deploy_dir=$(dirname "$0")
helper=/usr/local/lib/pinpilot/pi_interfaces.py
unit_dir=/etc/systemd/system
install -d -o root -g root -m 0755 "$(dirname "$helper")"
install -o root -g root -m 0644 "$deploy_dir/../backend/runtime/pi_interfaces.py" "$helper"

unit_files=$(mktemp -d)
trap 'rm -rf -- "$unit_files"' EXIT
{
    sed -e '/^PartOf=/d' \
        -e 's|^ListenStream=.*|ListenStream=/run/pinpilot-pi-interfaces-dev.sock|' \
        -e "s/^SocketGroup=.*/SocketUser=$dev_uid/" \
        -e 's/^SocketMode=.*/SocketMode=0600/' \
        "$deploy_dir/pinpilot-pi-interfaces.socket"
    printf '\n[Install]\nWantedBy=sockets.target\n'
} > "$unit_files/pinpilot-pi-interfaces-dev.socket"
sed "s|/opt/pinpilot/backend/runtime/pi_interfaces.py|$helper|" \
    "$deploy_dir/pinpilot-pi-interfaces@.service" > "$unit_files/pinpilot-pi-interfaces-dev@.service"
install -o root -g root -m 0644 "$unit_files/"* "$unit_dir/"
systemctl daemon-reload
systemctl enable pinpilot-pi-interfaces-dev.socket
systemctl restart pinpilot-pi-interfaces-dev.socket
