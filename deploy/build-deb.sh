#!/usr/bin/env bash
set -euo pipefail
umask 022

if [[ $# -lt 1 || $# -gt 2 ]]; then
  echo "Usage: $0 VERSION [BUILT_FRONTEND]" >&2
  exit 2
fi
version="$1"
dpkg --validate-version "$version"
. /etc/os-release
if [[ "${VERSION_CODENAME:-}" != trixie ]]; then
  echo 'Build on Debian 13 (Trixie) or Raspberry Pi OS Trixie for the target architecture.' >&2
  exit 1
fi
source_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
arch="$(dpkg --print-architecture)"
build_dir="$(mktemp -d)"
trap 'rm -rf -- "$build_dir"' EXIT
package_dir="$build_dir/package"
app_dir="$package_dir/usr/lib/pinpilot"

frontend_dir="${2:-$build_dir/ui/frontend/.output/public}"
if [[ $# -eq 1 ]]; then
  node -e 'const [major, minor] = process.versions.node.split(".").map(Number); if (major < 22 || (major === 22 && minor < 22)) { console.error("Node.js 22.22 or newer is required."); process.exit(1); }'
  install -d "$build_dir/ui/frontend"
  cp "$source_dir/LICENSE" "$build_dir/ui/"
  cp -r "$source_dir/frontend/"{app,i18n,public,nuxt.config.ts,package.json,package-lock.json} "$build_dir/ui/frontend/"
  install -d "$build_dir/ui/backend"
  cp -r "$source_dir/backend/plugins" "$build_dir/ui/backend/"
  npm --prefix "$build_dir/ui/frontend" ci --no-audit --no-fund
  npm --prefix "$build_dir/ui/frontend" run build
fi
test -s "$frontend_dir/index.html"
install -d "$app_dir/frontend/.output/public"
cp -r "$frontend_dir/." "$app_dir/frontend/.output/public/"

rsync -r --exclude='/data/' --exclude='__pycache__/' --exclude='*.py[cod]' \
  --exclude='/tests/' --exclude='test_*.py' --exclude='.env*' --exclude='.DS_Store' \
  "$source_dir/backend/" "$app_dir/backend/"
printf '%s\n' "$version" > "$app_dir/backend/VERSION"
python3 "$source_dir/deploy/bundled-recovery.py" "$app_dir/backend/plugins" "$frontend_dir"

# Use the target's Python and bundle architecture-specific libraries with the app.
venv="$app_dir/.venv"
/usr/bin/python3.13 -m venv --without-pip "$venv"
requirements=()
pip_options=()
case "$arch" in
  arm64|armhf)
    # Build with the bundled C library so the package works on stock Debian.
    requirements+=('lgpio>=0.2.2.0,<0.3')
    pip_options+=(--no-binary lgpio)
    ;;
esac
if [[ "$arch" == armhf ]]; then
  # QuickJS needs libatomic for 64-bit atomic operations on 32-bit ARM.
  export LDFLAGS="${LDFLAGS:+$LDFLAGS }-Wl,--no-as-needed -latomic"
  pip_options+=(--extra-index-url https://www.piwheels.org/simple --prefer-binary --no-binary quickjs)
fi
PYPI=1 /usr/bin/python3.13 "$source_dir/backend/install_requirements.py" --python "$venv/bin/python" --no-compile "${pip_options[@]}" "${requirements[@]}"
# Entry points and activation scripts contain build paths. Use Python modules at runtime.
find "$venv/bin" -maxdepth 1 -type f -delete
sed -i '/^command = /d' "$venv/pyvenv.cfg"

install -d "$package_dir/DEBIAN" "$package_dir/usr/bin" \
  "$package_dir/usr/lib/systemd/system" "$package_dir/usr/lib/sysusers.d" \
  "$package_dir/usr/share/doc/pinpilot"
install -m 0755 "$source_dir/deploy/deb/"{preinst,postinst,prerm,postrm} "$package_dir/DEBIAN/"
sed 's|/opt/pinpilot|/usr/lib/pinpilot|g' "$source_dir/deploy/pinpilot" > "$package_dir/usr/bin/pinpilot"
chmod 0755 "$package_dir/usr/bin/pinpilot"
sed 's|/opt/pinpilot|/usr/lib/pinpilot|g' "$source_dir/deploy/pinpilot.service" > "$package_dir/usr/lib/systemd/system/pinpilot.service"
install -m 0644 "$source_dir/deploy/pinpilot-mosquitto.socket" "$package_dir/usr/lib/systemd/system/"
sed 's|/opt/pinpilot|/usr/lib/pinpilot|g' "$source_dir/deploy/pinpilot-mosquitto@.service" > "$package_dir/usr/lib/systemd/system/pinpilot-mosquitto@.service"
install -m 0644 "$source_dir/deploy/pinpilot-pi-interfaces.socket" "$package_dir/usr/lib/systemd/system/"
sed 's|/opt/pinpilot|/usr/lib/pinpilot|g' "$source_dir/deploy/pinpilot-pi-interfaces@.service" > "$package_dir/usr/lib/systemd/system/pinpilot-pi-interfaces@.service"
install -m 0644 "$source_dir/deploy/deb/sysusers.conf" "$package_dir/usr/lib/sysusers.d/pinpilot.conf"
install -m 0644 "$source_dir/LICENSE" "$package_dir/usr/share/doc/pinpilot/copyright"
{
  printf '\n%s\n\n' 'Bundled GPIO Zero (https://pypi.org/project/gpiozero/)'
  cat "$source_dir/frontend/app/assets/licenses/gpiozero.txt"
} >> "$package_dir/usr/share/doc/pinpilot/copyright"

cat > "$package_dir/DEBIAN/control" <<EOF
Package: pinpilot
Version: $version
Architecture: $arch
Maintainer: Mojtaba Esparham
Section: electronics
Priority: optional
Depends: python3.13, python3.13-venv, libc6 (>= 2.41), libgcc-s1, libstdc++6, libatomic1, libffi8, libssl3t64, libyaml-0-2, ca-certificates, util-linux, iputils-ping, openssh-client, systemd (>= 257), init-system-helpers
Recommends: bluez
Suggests: nodejs, npm
Homepage: https://github.com/esparham/PinPilot
Installed-Size: $(du -sk "$package_dir/usr" | cut -f1)
Description: GPIO automation and web dashboard for Raspberry Pi and Linux
 PinPilot runs workflows for GPIO devices, sensors and software data sources
 and serves its control panel through a local web service.
EOF

dpkg-deb --root-owner-group --build "$package_dir" "pinpilot_${version#*:}_${arch}.deb"
