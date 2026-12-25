# breezeOS build folder

The source project is stored at the repository root as `breezeOS-file-click-support.zip`. The GitHub Actions workflow extracts the full archive into this directory and builds the OS from its package lists, configuration, scripts, assets, and applications. BreezeOS desktop, login, and app-format integrations are layered onto that extracted source before Debian Live Build creates the ISO.

## Desktop

BreezeOS uses a dedicated Wayfire Wayland session and a custom BreezeOS desktop shell. Wayfire's compositor blur plugin is enabled for translucent desktop surfaces. Blur quality depends on the graphics driver and display backend; QEMU software rendering may look different from physical hardware.

## App formats

Linux apps run natively. DEB packages install through apt with authorization. AppImage and RUN files are launched as Linux executables. EXE files are launched with Wine, with application-dependent compatibility. APK files are sent to the Waydroid installer and require kernel binder support.

DMG contents and APP bundles can be extracted or copied, but macOS binaries do not run natively on Linux. IPA contents can be extracted for inspection; iOS apps generally cannot run on Linux.

## Account management

The BreezeOS Accounts application provides local account creation using a privileged helper. SDDM's documented QML theme API exposes authentication and power-management calls, not account creation. A separate privileged greeter service is needed before a secure Create Account action can be wired directly into the login screen.

## System foundation

BreezeOS uses the Linux kernel and Debian Live base packages. Its custom identity is provided by its own desktop shell, Wayland session, login theme, app tools, and system configuration.
