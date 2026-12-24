# breezeOS build folder

The source project is currently stored in the repository root as
`breezeOS-file-click-support.zip`. The GitHub Actions workflow expands that ZIP
into this build directory on the runner, overlays the Waydroid integration below,
and runs Debian Live Build.

## Build the ISO

1. Open **Actions → Build breezeOS ISO**.
2. Select **Run workflow** (or push a change to the ZIP/workflow).
3. When the run completes, open its **Artifacts** section and download
   **breezeOS-amd64-ISO**.

The ISO is an Actions artifact, not committed back into the repository.

## Waydroid

The ISO contains an installer at `/usr/local/sbin/breezeos-waydroid-install`
and an APK helper at `/usr/local/bin/breezeos-install-apk`. Install Waydroid
after booting the ISO, from the desktop's **breezeOS Waydroid Setup** launcher.

Waydroid requires a working Wayland session and Linux kernel binder/binderfs
support. The build includes labwc and a Wayland session entry, but hardware,
kernel configuration, GPU support, and display-manager session selection vary.
If the host kernel lacks binder support or the desktop is running only X11,
Waydroid will not start. Android system images are downloaded during first
initialization; they are not baked into the ISO.

The ISO build itself does not install or initialize Android in the GitHub runner.
