# MallowOS network installer · developer alpha

This is a Debian 13 network installer with Mallow applications and desktop defaults. It boots directly on a compatible blank x86-64 UEFI computer. No previous Windows or Linux installation is required by the design. Only the virtual USB boot and initial setup screens have been verified. **Do not rely on this alpha as the sole OS for a new laptop.** It has no recovery guarantee. Keep a working computer and a separate, official Debian installer available.

## What to prepare

- A second working computer to download the ISO and create a bootable USB. A blank laptop generally cannot download this itself.
- A spare USB drive of 1 GB or more. Writing the image erases that USB. A larger drive will work.
- Ethernet with internet access is recommended. The image downloads Debian packages and is not an offline or live desktop. Wi-Fi, storage, GPU and USB controllers may need firmware the installer lacks. This image does not target ARM, Apple silicon or Chromebooks.
- A disposable virtual machine for the first test. Create one with UEFI, a blank virtual disk, NAT networking and no host disk access. As test settings, try 4 GB RAM and a 64 GB virtual disk. These are not measured hardware requirements.

## Check the image

Use the file MallowOS-0.3.1-alpha4-net-amd64.iso. The source ZIP cannot boot. Compare its SHA-256 with the value in status/network-SHA256SUMS and the release checksum. On Windows use PowerShell Get-FileHash with -Algorithm SHA256. On Linux run the following in the download folder.

    sha256sum -c MallowOS-0.3.1-alpha4-net-amd64.iso.sha256

The build verified Debian's signed manifest and source image. The customized ISO itself is unsigned. A matching download hash detects corruption and does not by itself establish trust. Secure Boot compatibility is unverified. If firmware rejects it, stop and use a supported signed installer. Leave security protections enabled.

## First test in a VM

1. Attach the ISO and boot. Select “Install MallowOS alpha 4 (Internet required)”. Check language, location and keyboard.
2. Configure the test network, account, password, time zone and Debian mirror. Keep GNOME selected. If the mirror cannot supply the matching installer components, stop and rebuild from the current Debian trixie installer.
3. Verify that the **only** target is the disposable virtual disk, by size and device. Confirm erase only for that disk. Review the full write summary. Never approve changes to a disk containing files you need. Avoid dual boot or resizing with this alpha.
4. Finish installation and eject the virtual ISO. Boot the installed OS, sign in, test Mallow Browser, Notes and Welcome. Save a note, reboot and reopen it. Test Debian security updates and recovery before considering physical testing.
5. The installer requests GNOME and Firefox ESR and runs a final step to install Browser, Notes and Welcome. The other alpha packages should be under /opt/mallow. Verify and simulate them before installing any. Additional dependencies download from Debian.

    cat /etc/mallow-release
    cd /opt/mallow
    sha256sum -c SHA256SUMS
    apt-get -s install ./*alpha4_all.deb

## Physical test only after VM installation passes

Write the ISO directly as a disk image with GNOME Disks → Restore Disk Image, or Rufus in DD image mode if offered. Do not copy the ISO as a normal file. Recheck the target USB model and capacity. Safely eject and insert it in the powered-off test PC. Use the manufacturer's one-time boot menu to select its UEFI USB entry. Connect power and Ethernet. Disconnect other drives first. Follow the same checks as the VM, confirming only a positively identified empty internal drive. If no target is visible, power down and investigate drivers. Never guess which drive to format.

## Build and verification

On Debian 13 install make, dpkg-dev, python3, debian-archive-keyring, sqv, curl, gzip, cpio and xorriso. Run make netinst unprivileged. It fetches the current signed trixie installer manifest and verifies its mini.iso. It adds a second cpio archive to the initramfs and replays hybrid boot metadata. The build is sensitive to upstream installer layout and is not bit reproducible. Inspect distro/netinst/preseed.cfg and distro/netinst/install. No partitioning or disk-write approvals are preconfigured. The separate make full-iso live-build approach remains unverified.

The boot smoke test uses QEMU with OVMF and a read-only emulated USB stick. With qemu-system-x86 and ovmf installed run bash tooling/usb-vm. This deliberately leaves out disks and networking. Only the initial screens can be tested there. The full VM installation above needs a separate VM with a blank disk and networking.
