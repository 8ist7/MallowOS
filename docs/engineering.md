# Current architecture changes

Alpha 2 extends the original baseline below. See validation.md and status/feature-matrix.md for current evidence. The panel modules use a shared Python GTK runtime, task library and declared Debian engine dependencies. APT resolves these at installation. Welcome and Notes stay standalone.

# Historical alpha 1 architecture and evidence

Debian trixie main → live-build hybrid image → Linux/systemd/live-config → GDM/GNOME with Wayland preference → GTK apps. GNOME provides established accessibility, window management, software, settings and file handling. Calamares is requested only in the live list. The installed desktop must be verified independently. No Mallow daemon, remote service or custom privilege helper. Original dawn wallpaper and mark use plum #422766 and cream #ffe1b1 with system typography. GNOME retains upstream identity.

Verified on Debian 13 amd64, unprivileged, 8 GiB memory limit, 7.5 GiB free, no /dev/kvm, no installed QEMU or live-build. Verified stable codename and direct package names using https://deb.debian.org/debian/dists/stable/Release and trixie/main/binary-amd64/Packages.xz. status/packages.txt is a reference snapshot, not a dependency lock. Live APT repositories drift. The builder is pinned. Full ISO reproducibility remains open.

Executed make lint, make package twice, checksum comparison, make test with locally extracted Xvfb, and DISPLAY=:94 bash tests/smoke. Four tests passed covering GTK windows, first-run flag, Markdown save/reopen/update, Unicode, text queries, denied writes, traversal, link, duplicate and stale version errors. Extracted package processes stayed alive for two seconds before termination. No installed package, export dialog or full desktop session test. Schema compilation passed against host schemas. Debian live-build 1:20250505+deb13u1 generated the config tree after redirecting its installed VERSION path to the locally extracted copy. No privileged bootstrap, ISO build, QEMU or physical tests. No benchmark claims.

## Risks and next gates

- First verify image dependencies, installer removal, boot, offline installation, shutdown and reboot. No host disk tests. Main-only archive may omit firmware. Calamares and upstream branding need review.
- Add desktop polish, Hindi localization, accessible keyboard and screen reader tests. Test Notes external changes, large files, export, recovery and failed writes before entrusting important data.
- Follow the staged plan in acceptance.md. Ten targets have partial work, comprising Notes and nine package selections. Forty-one have no work in this tree. Welcome is separate. No finished applications, optional bundles or companion clients.
- Original source and SVG artwork use GPL-3.0-or-later. Python uses PSF terms, PyGObject and GTK use LGPL terms. Debian components retain their own licenses. No upstream binaries are bundled in the kit. Audit /usr/share/doc/*/copyright and archive corresponding sources before distributing an image.
