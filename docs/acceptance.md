# Product requirements and release gates (unverified targets)

1. TECHNICAL FOUNDATION
Use a supported Debian stable release as the starting base unless inspecting the actual development environment gives a justified reason to select another maintained distribution. Verify currently supported versions and package names in official documentation at implementation time. Use Linux kernel and upstream drivers, systemd, APT/dpkg, NetworkManager, PipeWire/WirePlumber, Mesa, standard printing and Bluetooth services, and an existing supported desktop foundation such as KDE Plasma (Qt/QML) or another maintained environment. Prefer customizing an established desktop rather than writing a compositor, display server, installer or package manager from scratch.
- Primary target: x86_64 UEFI PCs and virtual machines; BIOS/legacy support only if tested. Later targets ARM64 and other architectures only after dedicated testing.
- Build reproducible, versioned live ISO images using a maintained distribution build tool such as Debian live-build and a supported installer integration. Provide live USB mode and persistent USB mode where safely supported.
- Primary desktop applications: Qt/PySide6, Qt/QML, Python, Rust or C++ where appropriate. Use native toolkits and maintained libraries. Avoid making all applications heavy web wrappers.
- Prefer Wayland; support X11 fallback where available and disclose differences.
- Keep OS configuration in source control; version pin build dependencies, archive checksums, package manifests, and license metadata. Document security update policy.
- Use standard Linux interoperability: freedesktop desktop entries, MIME associations, D-Bus, desktop portals, systemd user services, standard notifications and XDG data/config/cache directories.
- Never force users to abandon terminal tools or native Linux package management.
- Release OS components as independently packaged modules; offer a core image plus optional application bundles (Education, Creator, Developer, Connectivity, Security). Offline bundle installation must validate package signatures and dependencies.
- Run build steps in a dedicated disposable Linux VM/container with appropriate support; do not modify or repartition the developer's host. Use QEMU/KVM or an equivalent VM to exercise the ISO first.
- Document exact minimum and recommended hardware as measured, not invented. Initial engineering goal: aim for a responsive core desktop on 4 GB RAM, with 8 GB recommended for multitasking; multimedia and AI requirements depend on hardware and chosen models. Measure real startup, RAM, disk use and app launch times.
- No mandatory paid dependencies, telemetry, advertising SDKs, hosted APIs or cloud login.

2. ORIGINAL MALLOW DESKTOP EXPERIENCE
Design a consistent, polished desktop theme. Provide original boot splash, login and lock screen theme, desktop wallpaper collection, icon system, typography, color palette, spacing system, application launcher, searchable command palette, configurable bottom/top panel, task switching, notification center, quick toggles, system tray, calendar, window snapping, tiling, virtual desktops, full-screen behavior and multi-monitor arrangements. Support light/dark/high contrast, scaling, reduced motion, screen reader, keyboard navigation, focus indicators, input methods, language and region settings. Include Hindi/English and extensible translations. Make visual identity distinct from Windows, macOS and existing Linux desktop themes. Avoid fake screenshots, embedded mock controls and decorative UI that replaces real functions.

3. INSTALLER, BOOT AND FIRST-RUN
- Live boot menu, installer launch, language/locale, time zone, keyboard layout, accessibility, display test and network selection.
- Detect storage, report free space and supported partition formats, show the exact target disk and a clear destructive action warning; require explicit confirmation before writing.
- Support guided installation, manual partitioning through an established installer, encrypted disk setup when supported, user creation, strong passwords, optional offline installation, bootloader installation and clean boot into installed system.
- Never change the host or existing disks during development/tests. Do not implement untested dual-boot or promise safe partition resizing without backups and verification. Document dual-boot support boundaries and Secure Boot signing limitations; do not advise disabling security by default.
- Welcome app: choose theme, privacy defaults, application bundles, accessibility preferences and optional offline AI model downloads.
- Recovery: documented boot rescue, encrypted volume recovery using the owner's own credentials, restore from backups and safe recovery shell.
- Release artifacts: bootable ISO, SHA-256 checksum, build manifest, release notes, installation and recovery instructions. Sign artifacts with a locally managed release key where appropriate; protect private keys.

5. SHARED SYSTEM FEATURES AND APP INTEGRATION
Implement common Mallow UI library, themes and preferences, application IDs and branding, OS-supported file chooser/clipboard, MIME default applications, notification integration, translation catalog, updater, unified documentation, common progress/error components, opt-in indexing and local storage conventions.
- Right-click document -> MallowPDF, Convert and Drop; media -> Studio/Play; source files -> Code; archives -> safely open/extract; screenshots -> annotate/share.
- Use explicit desktop intents / supported D-Bus methods to hand off file paths only when authorized. Do not send every file to AI, search or network services.
- Unified app launcher and search, device status panel, transfer center and permission controls.
- Standard exports instead of file-format lock-in. Open project locations in MallowExplorer without duplicating files unnecessarily.
- Independent app updates; do not block essential desktop use when optional apps fail or are absent.
- Smart repair, rollback, local automation, student mode, privacy dashboard and safe app testing as integrated desktop workflows.
- Optional safe application test environment with isolation backend, visible restrictions, no default host filesystem/credential access or privileged devices. Isolation is not guaranteed protection from a malicious kernel exploit; document trust boundary.
- Support original extension/plugin API only after core stability; permissions, version compatibility and signing where applicable.

6. SECURITY, PRIVACY AND RELIABILITY (NON-NEGOTIABLE)
Threat-model local malicious files, untrusted LAN peers, rogue apps, compromised updates, secret leakage, unsafe privilege escalation and disk/data loss. Follow least privilege and secure-by-default configuration.
- All apps run as ordinary users by default. Small audited privileged helper using polkit and narrowly scoped, typed, validated actions rather than broad sudo access. Never set passwordless sudo globally.
- Do not allow shell injection, unsafe eval, path traversal, symlink attacks, unsafe archive extraction or arbitrary file overwrite. Validate inputs and use argument arrays, not command concatenation.
- Store passwords/tokens in OS keyring or protected local secrets storage. No plaintext keys in repo, telemetry, logs or UI.
- Use maintained crypto and TLS implementations, verified certificates/key pinning as appropriate, strong peer authentication and replay-resistant sessions. No custom crypto protocols.
- Default-deny inbound optional services until explicitly enabled, LAN scope by default, clear active sessions, trust revocation and rate limits.
- Trusted signed distribution repositories, artifact checksums, SBOM and dependency/license inventory. Patch security issues using upstream maintained packages. Reject bad signatures.
- No mandatory telemetry, trackers, analytics, ads or account requirement. Optional diagnostics require explicit consent, preview and redaction. Do not upload logs or files automatically.
- Atomic saves where possible, temp files with safe permissions, crash recovery, disk-full handling, cancel handling and robust backups before system changes.
- No guaranteed claims such as "unhackable", "recovers all data" or "fully anonymous".
- Publish responsible disclosure/security update documentation. Perform security tests only in authorized local labs or on owned systems.

7. OFFLINE-FIRST, PLATFORM COMPATIBILITY AND ZERO-COST RULES
- Core installed functionality must be usable with networking disabled. Offline apps use local engines and shipped/bundled optional assets. Installation media/bundles must include all dependencies advertised as offline.
- Browsing public websites, sending external email, downloading from the internet and cross-internet sessions inherently require connectivity. Store offline drafts and queued jobs where appropriate; display accurate status.
- Local network transfers require reachable devices, network permission and authenticated transport, even without Internet. Hotspot/AP isolation and mobile background restrictions must be communicated.
- Windows/Android/iOS companion support must use real tested platform workflows. Start with authenticated local browser access where full native parity is impractical. iOS signing/distribution may have developer tooling/account costs, limitations and platform requirements; do not assume free App Store publication, iOS device testing, or universal background support. Provide local web experience or source-level companion as feasible without misrepresenting capabilities.
- Offline translation, OCR, media codecs, and AI model packs require separately available, compatible and legally redistributable local resources. Never present an empty model selector as implemented AI.
- Use local Git and local builds without mandatory cloud resources; optional free-tier CI is allowed only if genuinely accessible without charges and documented as optional. Avoid resource abuse or evasion of free-tier restrictions.
- Respect GPL/LGPL/Apache/MIT/BSD and other upstream licenses, source-distribution requirements, trademark policies, fonts/art/model licenses, codecs and distribution restrictions. Include attribution, license texts, modifications and required source offers. Do not relabel third-party work as fully original. Verify before redistribution.
- No commercial app assets, copied proprietary interface or unlicensed media. Use original branding and legally compatible open resources; verify the MallowOS name before public distribution.

8. REPOSITORY AND BUILD DELIVERABLES
Create a clean monorepo or coordinated repository structure, adapting to existing project files rather than overwriting:
  README.md, LICENSE, CONTRIBUTING.md, SECURITY.md, CHANGELOG.md
  docs/architecture, installation, app-guide, build, recovery, privacy, accessibility, known-issues
  distro/ (build configuration, package lists, hooks, installer, desktop defaults)
  branding/ (original artwork, legal notices, icon/theme sources)
  shared/ (UI library, safe APIs, translations, integration)
  apps/ (one real package per Mallow app or declared integration)
  services/ (local services and restricted privileged helpers)
  companions/ (web/mobile/desktop clients where feasible)
  packaging/ (Debian packages, desktop files, MIME, policies, optional bundles)
  tooling/ (build, validation, launch, test, release scripts)
  tests/ (unit, integration, security, VM and end-to-end)
  releases/ (manifests, checksums, release notes; avoid committing large binary artifacts)
  status/feature-matrix (all 51 apps, features and verified platform scope)
Provide documented commands or Makefile targets for bootstrap, development, lint, unit tests, integration tests, packaging, ISO build, VM launch and release checks. Commands must be tested or marked not executed with reason. Use deterministic configurations and explicitly record system dependencies.
Provide a working runnable desktop application development environment before assembling ISO. Deliver source and exact build steps for environments not capable of running VM or privileged distro builds. Never pretend that a generated configuration is an already-built ISO.

9. TESTING AND ACCEPTANCE
Automated tests and manual VM/hardware verification are part of implementation. For each app track: Not started / In progress / Implemented / Tested / Blocked; list specific features and evidence, not one generic tick. Track the OS baseline, packages, bundle presence, licensing, offline behavior, and supported device matrix. Every finished app must pass a launch-and-quit test, actual functional round trip, invalid-input test, and permission/error test.
- Boot live ISO in VM, install onto a blank virtual disk, boot installed OS, create ordinary user, login/logout, reboot and shutdown; test offline installation bundle.
- Confirm DHCP/network settings, audio, display and keyboard, removable media, package management and system logs. Hardware not tested must be marked unverified.
- Verify settings persist, updates work, corrupt/unsigned packages rejected, failed updates recover within supported limitations, no default insecure network listening or sensitive logging.
- Real sample round trips: PDF merge then validate output; media trim and decode export; office save/reopen; search known files; transfer actual files/folders between supported devices and compare hashes; interrupted/rejected transfers; authorized peer and untrusted peer attempts; backup and restore a test file; safe repair only within disposable VM; workflow dry-run/execute; AI with installed model if available.
- Test mobile file downloads with correct names, contents and sizes, including large files, Unicode, zero-byte input and nonzero file hash checks. Verify no falsely successful 0 KB file.
- Test LAN without internet, local-browser iOS workflow only where actually tested, authentication/revocation, incomplete downloads, wrong passwords, offline queue and disconnected peer.
- Security checks for path traversal, unsafe archive contents, overly broad permissions, helper authorization, secrets, package trust, port exposure and script injection using benign fixtures on owned test systems.
- Accessibility checks: keyboard-only, screen reader where possible, high contrast, scaling and reduced motion.
- Performance: measure boot time, memory/disk footprint, large file/transfer behavior, CPU use, app responsiveness, load and graceful failure on low resource environments. Report hardware, tool versions, measurements and exceptions.
- Test every supported claim on actual target where possible. Simulations are not real platform compatibility tests. No fake screenshots, success messages, placeholder output or invented results.

10. IMPLEMENTATION ROADMAP AND RELEASE GATES
Phase 0 — inspect actual workspace, tool availability, disk/RAM, privileges, network access, base distro and dependencies. Select supported foundation, publish decisions, risk register, license inventory and 51-app feature matrix. Create original brand/design system and working build scripts.
Phase 1 — bootable core: desktop shell, login, Settings, Explorer, Terminal, Monitor, Store, installer/live media, secure updates and first-run experience. VM boot/install/reboot tests.
Phase 2 — core offline productivity: Drop, PDF, Convert, Notes, Search, Print, Scan, basic Office integration, backup; verify input/output and local transfer. Include real supported file operations, not demos.
Phase 3 — developer/education: Code, Lab, DB, Web, API, Auto, XRay, VM. Deliver real practicals and tested toolchain.
Phase 4 — media: Studio, Capture, Play, Music, Photos, Beat, Voice, Games. Validate exports and accessible UI.
Phase 5 — connectivity: Chat, Connect, Verify, Space, Download, Meet, Cast, Remote, Sync, Browser, Mail and Calendar. Test reachability, security, offline/online boundaries and peer/client compatibility.
Phase 6 — security/advanced: Shield, Vault, Undo, Fix, Privacy, Rescue, Translate, AI, Board; complete all remaining work, integration/security hardening, verify 51-app matrix against the original requirements. Work on security from phase 0; this phase adds advanced modules and final review.
Phase 7 — release: package all finished modules, offline bundle media, ISO, checksums, signatures, clean VM installation, upgrade/recovery tests, docs, license audit and measured benchmarks. Verify all 51 apps if calling the release complete. Report unsupported and untested scope. Produce smaller alpha/beta/milestone releases honestly when the complete scope exceeds available time or resources.
Each phase must produce a runnable, verifiable artifact and preserve previously passing tests. Do not spend entire effort on planning. Start implementation after inspection. Do not regenerate established code needlessly. Prioritize functional quality and maintainability over decorative UI.

