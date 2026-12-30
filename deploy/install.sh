#!/usr/bin/env bash
set -euo pipefail

if [[ "${EUID}" -ne 0 ]]; then
  echo "Run with sudo: sudo bash deploy/install.sh" >&2
  exit 1
fi

if [[ -f /usr/lib/systemd/system/pinpilot.service ]]; then
  echo 'PinPilot is already installed as a package. Upgrade it with APT.' >&2
  exit 1
fi

SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
INSTALL_DIR="/opt/pinpilot"
STATE_DIR="/var/lib/pinpilot"
APP_USER="pinpilot"

if command -v apt-get >/dev/null 2>&1; then
  DEBIAN_FRONTEND=noninteractive apt-get update
  DEBIAN_FRONTEND=noninteractive apt-get install -y ca-certificates curl gnupg
  install -d -m 0755 /etc/apt/keyrings
  curl -fsSL https://deb.nodesource.com/gpgkey/nodesource-repo.gpg.key | gpg --dearmor --yes -o /etc/apt/keyrings/nodesource.gpg
  chmod a+r /etc/apt/keyrings/nodesource.gpg
  echo "deb [signed-by=/etc/apt/keyrings/nodesource.gpg] https://deb.nodesource.com/node_22.x nodistro main" > /etc/apt/sources.list.d/nodesource.list
  apt-get update
  DEBIAN_FRONTEND=noninteractive apt-get install -y python3 python3-venv python3-pip python3-dev nodejs build-essential swig iputils-ping openssh-client bluez rsync
elif command -v dnf >/dev/null 2>&1; then
  dnf install -y python3 python3-pip python3-devel nodejs npm gcc gcc-c++ make swig iputils openssh-clients bluez rsync
else
  echo "Install Python 3, pip/venv, Node.js, npm, and a C build toolchain first." >&2
  exit 1
fi

if ! getent group gpio >/dev/null; then groupadd --system gpio; fi
if ! getent group i2c >/dev/null; then groupadd --system i2c; fi
if ! getent group spi >/dev/null; then groupadd --system spi; fi
if ! getent group dialout >/dev/null; then groupadd --system dialout; fi
if ! getent passwd "${APP_USER}" >/dev/null; then
  useradd --system --home-dir "${STATE_DIR}" --shell /usr/sbin/nologin "${APP_USER}"
fi
usermod -a -G gpio,i2c,spi,dialout "${APP_USER}"

node -e 'const [major, minor] = process.versions.node.split(".").map(Number); if (major < 22 || (major === 22 && minor < 22)) { console.error("Node.js 22.22 or newer is required."); process.exit(1); }'

mkdir -p "${INSTALL_DIR}/backend" "${INSTALL_DIR}/frontend" "${STATE_DIR}"
cp -a "${SOURCE_DIR}/backend/"*.py "${INSTALL_DIR}/backend/"
cp -a "${SOURCE_DIR}/backend/requirements.txt" "${INSTALL_DIR}/backend/"
(
  cd "${SOURCE_DIR}"
  python3 -c 'from backend.version import APP_VERSION; print(APP_VERSION)'
) > "${INSTALL_DIR}/backend/VERSION"
for package in api automation devices runtime security sql storage; do
  cp -a "${SOURCE_DIR}/backend/${package}" "${INSTALL_DIR}/backend/"
done
# Drop retired bundled plugins. The recovery tree is regenerated after the frontend build.
rsync -a --checksum --delay-updates --delete-delay --exclude='/bundled-recovery/' \
  "${SOURCE_DIR}/backend/plugins/" "${INSTALL_DIR}/backend/plugins/"
cp -a "${SOURCE_DIR}/frontend/package.json" "${SOURCE_DIR}/frontend/package-lock.json" "${SOURCE_DIR}/frontend/nuxt.config.ts" "${INSTALL_DIR}/frontend/"
cp -a "${SOURCE_DIR}/frontend/app" "${SOURCE_DIR}/frontend/i18n" "${INSTALL_DIR}/frontend/"
if [[ -d "${SOURCE_DIR}/frontend/public" ]]; then cp -a "${SOURCE_DIR}/frontend/public" "${INSTALL_DIR}/frontend/"; fi
cp -a "${SOURCE_DIR}/README.md" "${SOURCE_DIR}/LICENSE" "${INSTALL_DIR}/"
cd "${INSTALL_DIR}/frontend"
npm ci
npm run build
python3 "${SOURCE_DIR}/deploy/bundled-recovery.py" "${INSTALL_DIR}/backend/plugins" "${INSTALL_DIR}/frontend/.output/public"

python3 -m venv "${INSTALL_DIR}/.venv"
"${INSTALL_DIR}/.venv/bin/pip" install --upgrade pip
# Build lgpio with its bundled C library when no wheel is available.
case "$(uname -m)" in
  aarch64|armv*l) PYPI=1 "${INSTALL_DIR}/.venv/bin/pip" install 'lgpio>=0.2.2.0,<0.3' ;;
esac
"${INSTALL_DIR}/.venv/bin/python" "${INSTALL_DIR}/backend/install_requirements.py"

chown -R root:root "${INSTALL_DIR}"
chmod -R a+rX "${INSTALL_DIR}"
chown "${APP_USER}:${APP_USER}" "${STATE_DIR}"
install -m 0644 "${SOURCE_DIR}/deploy/pinpilot.service" /etc/systemd/system/pinpilot.service
install -m 0644 "${SOURCE_DIR}/deploy/pinpilot-mosquitto.socket" "${SOURCE_DIR}/deploy/pinpilot-mosquitto@.service" /etc/systemd/system/
install -m 0644 "${SOURCE_DIR}/deploy/pinpilot-pi-interfaces.socket" "${SOURCE_DIR}/deploy/pinpilot-pi-interfaces@.service" /etc/systemd/system/
install -d -m 0755 /usr/local/bin
install -m 0755 "${SOURCE_DIR}/deploy/pinpilot" /usr/local/bin/pinpilot
systemctl daemon-reload
systemctl enable pinpilot.service
systemctl restart pinpilot.service

echo "PinPilot is running at http://$(hostname -I | awk '{print $1}'):8000"
echo "On a new installation, create the administrator with: sudo pinpilot admin init"
echo "For an existing account, reset the password with: sudo pinpilot admin reset-password"
