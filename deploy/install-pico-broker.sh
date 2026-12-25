#!/bin/sh
# Grant one local group access to the fixed Mosquitto provisioning operation.
set -eu
group=${1:-pinpilot}
case "$group" in *[!a-zA-Z0-9_-]*|-*) exit 2;; esac
getent group "$group" >/dev/null
apt-get update
apt-get install -y mosquitto mosquitto-clients iproute2
install -o root -g root -m 0755 "$(dirname "$0")/../backend/plugins/hardware_interfaces/pico_interface/linux_broker.py" /usr/local/sbin/pinpilot-mosquitto
cat > /etc/systemd/system/pinpilot-mosquitto.socket <<EOF
[Socket]
ListenStream=/run/pinpilot-mosquitto.sock
SocketGroup=$group
SocketMode=0660
Accept=yes
RemoveOnStop=yes

[Install]
WantedBy=sockets.target
EOF
cat > /etc/systemd/system/pinpilot-mosquitto@.service <<'EOF'
[Service]
ExecStart=/usr/local/sbin/pinpilot-mosquitto
StandardInput=socket
StandardOutput=socket
StandardError=journal
RuntimeMaxSec=90
PrivateTmp=true
EOF
systemctl daemon-reload
systemctl enable --now pinpilot-mosquitto.socket
systemctl restart pinpilot-mosquitto.socket
