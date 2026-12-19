# MallowOS 0.3.1 alpha 4

Mallow Verify works entirely offline. It creates and checks file manifests without requiring a service, sign-in or companion project. Use only the matching alpha 4 packages for this build.
[Blank PC and USB guide](docs/blank-pc.md) · [Verification](docs/validation.md) · [All 51 application targets](status/feature-matrix.md) · [Task audit](status/task-audit.csv)

The new network installer boots under QEMU UEFI. It reached language selection and verified its 53 bundled package checksums. Full installation, installed boot, physical devices and internet search results remain unverified. The ISO needs network access during installation. The ZIP contains source and packages and cannot boot. The project is an experimental Debian derivative with 51 partial modules.

## Mallow Browser

To try the search page before installing Linux, open releases/Mallow-Search.html in a current browser. This portable page uses the existing browser and its profile.

Open Mallow Browser from the desktop or run mallow-browser. Use the central search field, choose DuckDuckGo, Google, Brave or Bing and press Enter. Enter a website such as debian.org to open it directly. Alt+Home returns to Mallow. Firefox ESR provides tabs, private windows, site permissions, history, bookmarks and downloads. The Mallow home page controls only searches made on that page. Firefox's address bar and new tab page have their own settings. The profile lives in ~/.config/mallow-browser/profile unless XDG_CONFIG_HOME is set. The first launch writes profile preferences in user.js. Provider storage uses browser localStorage when available. The search provider receives the submitted query. No independent search index or crawler is included.

![Mallow Browser in a headless Firefox VM](docs/screens/browser.png)

## Try the software

Use a disposable Debian 13 graphical VM. Open the extracted MallowOS directory. The source is GPL-3.0-or-later. The unsigned release archive includes separate packages for each app, Welcome and the shared runtime. External engines are installed by APT and need network access for initial setup. Review the simulation before installing anything.

    (cd releases && sha256sum -c SHA256SUMS)
    sudo apt update
    apt-get -s install ./releases/*alpha4_all.deb

To try Mallow Browser, Notes and PDF, install these four packages.

    sudo apt install ./releases/mallow-{browser,runtime,notes,pdf}_0.3.1~alpha4_all.deb
    mallow-browser
    mallow-notes
    mallow-pdf

To install the entire experimental suite in that disposable VM, use the following instead.

    sudo apt install ./releases/*alpha4_all.deb

Search the desktop menu for Mallow. Choose a task, use Browse to select files, select an unused output path and press Ctrl+Enter. Additional buttons launch installed upstream desktop applications. The apps/engines file lists package dependencies. Offline functions and online boundaries vary. Do not rely on untested features. Keep backups.

Notes uses Ctrl+S and stores Markdown under XDG_DATA_HOME/mallow-notes, normally ~/.local/share/mallow-notes. The Welcome package adds a GNOME wallpaper default and autostart until Finish setup. These two apps also run directly using /usr/bin/python3 apps/notes.py or /usr/bin/python3 apps/welcome.py with GTK installed. After bootstrap, try /usr/bin/python3 apps/panel.py Beat with pattern K.H.K.H. at 120 BPM and a new WAV output.

The optional full-iso target requests all suite packages. The smaller make iso target includes only Browser, Welcome and Notes from Mallow. Both targets remain untested. Do not publish either as a finished OS. Rebuild any source checkout with make package before using the installation commands.

## Experimental live desktop build

Untested instructions for a fresh disposable Debian 13 amd64 graphical VM with sudo, internet and no host disks attached. Budget 60 GiB free and 8 GiB RAM for building as a planning estimate. These are not measured system requirements. Review scripts before running as root. Do not run live-build inside your everyday system.

    sudo apt update
    sudo apt install make
    make bootstrap
    bash tooling/check-suite
    MALLOW_DISPOSABLE_VM=yes make full-iso

If the pinned live-build version has left the mirror, review a supported replacement and update both Makefile and tooling/iso before retesting. Do not disable archive signature checks. The build uses a new build.* directory and writes releases/media once. Preserve logs privately and move existing media aside before rebuilding. Never publish the build directory. Discard the builder VM after retrieving verified results.

## Verify installation before distribution

On a Debian graphical test host with qemu-system-x86, qemu-utils and ovmf, copy this project including releases/media and run make vm. It attaches a new blank 48 GiB virtual disk, UEFI firmware and the ISO, with networking off. Software emulation may be slow. Never attach a real disk.

1. Boot live, check language, keyboard, GNOME, audio, display, app menus, first run and files. Check live session data is disposable.
2. Launch Calamares. Check the only target is the empty 48 GiB virtual disk. Stop if anything differs. Choose locale, time zone and keyboard, create a normal account with a unique password, review the erase summary and confirm only for the blank test disk. Power off after installation.
3. Run make installed to boot without the ISO. Verify login, save a note, log out, reboot, reopen it, and shut down. Confirm installer removal, no automatic privileged login and no unexpected listeners. Repeat with encryption in a fresh VM before making encryption claims.
4. In separate isolated tests enable NAT, verify DHCP, signed updates, rejection of untrusted packages, recovery, accessibility and performance. Record package manifest, RAM, disk, startup and launch times. Complete docs/acceptance.md before claiming full coverage.

Secure Boot, persistence, physical hardware, partition resizing, dual boot and recovery are unverified. Leave security settings intact. For recovery, stop writes, use trusted Debian rescue media, identify volumes with lsblk -f, unlock only with owner credentials, mount read-only and copy to a separate disk. Verify backups before reinstalling. Seek qualified help for failing disks.

## How to make it public

1. Review the source and licensing, replace the reserved maintainer address in tooling/package with a monitored address and set up security reporting. Rebuild, rerun tests and regenerate checksums. Publish only this project, never its parent workspace.
2. Create a public repository at https://github.com/new named MallowOS. Upload the source folders, Makefile and project documents through Add file → Upload files. Keep generated binaries out of Git. Enable private vulnerability reporting.
3. Under Releases → Draft a new release, create tag v0.3.1-alpha4. Mark it as a pre-release. For the source pre-release, state “Developer packages only. Network installer distributed separately after review.” Attach all 53 rebuilt .deb files, SHA256SUMS and its detached signature. GitHub supplies source archives. Share the release URL and test it signed out.
4. For a later OS release, first pass VM gates, review Debian branding and redistribution terms, collect corresponding source and license notices for all distributed packages, publish known issues and provide a security support contact. Host large ISOs on a project mirror such as SourceForge Files if they exceed GitHub's per-file limit. Link the exact ISO, signed checksums, package manifest, source and installation guide from the tagged release. Test a clean download and boot it again.
5. Sign on your own trusted machine with your private release key. In the relevant artifact directory run gpg --armor --detach-sign SHA256SUMS. Publish the public key and verify its fingerprint via an independent channel. Downloaders run gpg --verify SHA256SUMS.asc SHA256SUMS followed by sha256sum -c SHA256SUMS with all listed files present. Never upload private keys.

See status/feature-matrix.md for all 51 targets and docs/engineering.md for evidence.
Original MallowOS code and artwork are licensed GPL-3.0-or-later. See LICENSE.
