#!/bin/sh
# Install Waydroid from its official Debian/Ubuntu repository.
set -eu

if [ "$(id -u)" -ne 0 ]; then
  echo "Please run: sudo /usr/local/sbin/breezeos-waydroid-install" >&2
  exit 1
fi

if ! grep -qiE 'wayland|labwc' /proc/1/environ 2>/dev/null; then
  echo "Note: Waydroid needs a Wayland desktop session; switch to the breezeOS Wayland session before launching Android."
fi

export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y curl ca-certificates

# Follow the current official Waydroid Debian/Ubuntu repository instructions.
curl -fsSL https://repo.waydro.id | bash
apt-get update
apt-get install -y waydroid

if ! command -v waydroid >/dev/null 2>&1; then
  echo "Waydroid package installation did not complete." >&2
  exit 1
fi

# Binder support is provided by the running Linux kernel, not by this package.
if modprobe binder_linux 2>/dev/null; then
  echo "Loaded binder_linux kernel module."
else
  echo "WARNING: binder_linux could not be loaded. Check that the host kernel has binder/binderfs support."
fi

systemctl enable --now waydroid-container
if [ ! -e /var/lib/waydroid/waydroid.cfg ]; then
  echo "Initializing the default VANILLA Android image..."
  waydroid init
fi

echo
echo "Waydroid is installed. Log into a Wayland session, then run:"
echo "  waydroid session start"
echo "  waydroid show-full-ui"
echo "Install an APK with: waydroid app install /path/to/app.apk"
