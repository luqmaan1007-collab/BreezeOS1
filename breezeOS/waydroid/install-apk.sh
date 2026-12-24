#!/bin/sh
set -eu
if [ "$#" -ne 1 ] || [ ! -f "$1" ]; then
  echo "Usage: breezeos-install-apk /path/to/app.apk" >&2
  exit 2
fi
if ! command -v waydroid >/dev/null 2>&1; then
  echo "Waydroid is not installed. Run breezeos-waydroid-install first." >&2
  exit 1
fi
exec waydroid app install "$1"
