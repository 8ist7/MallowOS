.PHONY: test package iso vm installed dev lint bootstrap
bootstrap:
	sudo apt-get update
	sudo apt-get install live-build=1:20250505+deb13u1 debootstrap debian-archive-keyring xorriso squashfs-tools qemu-system-x86 qemu-utils ovmf python3-gi gir1.2-gtk-3.0 xvfb xauth make firefox-esr nodejs sqv cpio curl python3-xlib python3-pil python3-cryptography ffmpeg poppler-utils apertium apertium-eng-spa sane-utils procps gsettings-desktop-schemas libglib2.0-bin
lint:
	bash -n tooling/package
	bash -n tooling/check-suite
	bash -n tooling/netinst
	bash -n tooling/usb-vm
	sh -n distro/netinst/install
	bash -n tooling/iso
	bash -n tooling/vm
	sh -n distro/configure
test:
	node tests/search.cjs
	xvfb-run -a /usr/bin/python3 -B -m unittest discover -v
dev:
	/usr/bin/python3 apps/notes.py
package:
	/usr/bin/python3 tooling/start-page
	bash tooling/package
iso: package
	bash tooling/iso
vm:
	bash tooling/vm live
installed:
	bash tooling/vm installed
.PHONY: launch-test check full-iso release-check
launch-test: package
	xvfb-run -a /usr/bin/python3 -B tests/launch.py
check: lint test launch-test
	cd releases && sha256sum -c SHA256SUMS
full-iso: package
	MALLOW_FULL_SUITE=yes bash tooling/iso
release-check: check
	/usr/bin/python3 tooling/gate

.PHONY: netinst
netinst: package
	bash tooling/netinst
