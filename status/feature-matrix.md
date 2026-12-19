# App verification matrix · 0.3.1 alpha 4

All 51 modules are partial. The tests below cover local tasks under Debian 13 amd64 and Xvfb. An engine name is a declared Debian dependency. Its presence in this list does not establish end-to-end operation. See docs/validation.md for limits and tests.

## 01 MallowDrop

**In progress** · kdeconnect

Tested subset — SHA-256 of selected file.

Open examples — pairing and LAN transfer.

Full target — discover peers on a local network, pair using QR or short authenticated codes, send/receive multiple files and folders with progress, pause/resume when possible, verified hashes, safe filenames, collision handling and explicit approval. Linux/Windows companion clients, Android client, iOS compatible local browser workflow or native companion where feasible. Works without internet over the same LAN or compatible hotspot; do not promise direct communication across unrelated networks without transport. Provide manual connection and explain firewall/AP isolation. Encrypted authenticated communications; never silently accept files.

## 02 MallowPDF

**In progress** · pdfarranger poppler-utils

Tested subset — PDF merge and two-page count.

Open examples — editing, forms, OCR, redaction.

Full target — open/render PDFs, thumbnails, page reorder/rotate/remove, split/merge, crop, annotations and forms where supported, images-to-PDF, PDF-to-image, searchable OCR, lossless or user-selected compression, page watermarks, password protection and owner-authorized decryption. Visual handwritten signature is not a certified digital signature; identify both correctly. Use maintained PDF engines and distinguish true text editing from overlays and conversion. Confirm irreversible redaction by checking removed content is not recoverable in output. Preserve originals by default.

## 03 MallowOffice

**In progress** · libreoffice-writer libreoffice-calc libreoffice-impress

Tested subset — ODT creation and XML parsing.

Open examples — editing, sheets, slides and LibreOffice round trip.

Full target — create/open/save documents, spreadsheets, presentations, tables, charts and exports using an established office engine/product integration; support ODF as native and common formats with documented fidelity limits; templates, printing, autosave, crash recovery, undo/redo, search, styles and local collaboration where implemented.

## 04 MallowNotes

**In progress** · Mallow code

Tested subset — Markdown save, reopen, update, search and refusal cases.

Open examples — notebooks, tags, attachments, reminders and export UI.

Full target — notebooks, Markdown/plaintext, checklists, tags, local search, attachments, reminders, export and optional sync.

## 05 MallowMail

**In progress** · evolution

Tested subset — EML and attachment round trip.

Open examples — mail provider authentication and send/receive.

Full target — standard IMAP/SMTP with TLS and supported authentication, offline cached mail, compose, drafts, attachments, local search, account deletion and privacy controls. Fetching/sending external mail requires connectivity.

## 06 MallowCalendar

**In progress** · gnome-calendar

Tested subset — ICS date and escaping.

Open examples — recurrence, reminders and imports.

Full target — local calendars, recurring events, tasks, time zones, reminders, import/export ICS and optional CalDAV.

## 07 MallowBoard

**In progress** · xournalpp

Tested subset — SVG list board and markup escaping.

Open examples — drawing, layers and collaboration.

Full target — canvas, drawing, shapes, text, images, undo/redo, layers, PDF/image export and authenticated LAN collaboration with conflict handling.

## 08 MallowConvert

**In progress** · handbrake ffmpeg

Tested subset — PNG conversion and WAV extraction.

Open examples — batch jobs, presets and cancellation.

Full target — safely convert supported images, audio, video, documents and archives using real engines. Batch mode, queue, parameters, presets, preview, destination selection, cancellation, actual format verification and output reporting. Clearly distinguish supported conversions from unsupported ones.

## 09 MallowSearch

**In progress** · catfish

Tested subset — Text matches and hidden/link exclusions.

Open examples — indexing, PDFs and filters.

Full target — user-scoped local indexing, metadata and content search for supported documents/PDFs, optional OCR, thumbnails, query filters, exclusions, resource limits and index deletion. Do not index secret or encrypted directories by default.

## 10 MallowScan

**In progress** · simple-scan sane-utils

Tested subset — SANE test device PNG and image to grayscale PDF.

Open examples — physical scanner.

Full target — scanner support through standard Linux interfaces, image/PDF import, document crop, rotate, OCR using downloadable/offline language packs, multi-page scan, searchable PDF/text export.

## 11 MallowPrint

**In progress** · system-config-printer cups-client

Tested subset — One-page color test PDF.

Open examples — actual printers, CUPS queue and job controls.

Full target — printer discovery, job queue, status, settings, default printer, test print, accessible errors, cancel and print-to-PDF through maintained printing subsystem.

## 12 MallowTranslate

**In progress** · apertium-eng-spa apertium

Tested subset — English and Spanish offline using Apertium.

Open examples — additional language packs and model management.

Full target — optional local language models, text translation, language selection, clipboard integration, downloadable language packs and explicit model license/size; offline after models installed.

## 13 MallowStudio

**In progress** · kdenlive ffmpeg

Tested subset — WebM trim, duration and independent decode.

Open examples — timeline editing and export profiles.

Full target — modular image, audio and video editing with actual media engines. Image crop/resize/color adjustments/layers for supported formats; audio trim/volume/fade/mix; video timeline, trim, split, reorder, transitions, subtitles, audio tracks, preview, proxies if available and render/export jobs. Nondestructive project files, autosave, undo, sample original or license-clear media. Reuse maintained editors/engines if building all components natively is not realistic.

## 14 MallowCapture

**In progress** · gnome-screenshot

Tested subset — Xvfb PNG capture.

Open examples — Wayland, recording and device permissions.

Full target — screen/window/region screenshots, annotation, screen/webcam/microphone recording, configurable resolution and format, preview, trim/export, visible recording indicator and portal-based consent on Wayland. Never record stealthily or bypass system prompts.

## 15 MallowPlay

**In progress** · vlc ffmpeg

Tested subset — FFplay WAV playback with a dummy audio output plus stream inspection.

Open examples — playback, subtitles and media keys.

Full target — audio/video playback, seek, speed, playlists, subtitles, tracks, media keys, accessible controls, local subtitle support and optional offline transcription using installed models.

## 16 MallowMusic

**In progress** · rhythmbox

Tested subset — M3U8 generation from WAV folder.

Open examples — playback and tags.

Full target — library scan, artist/album metadata, playlists, queue, audio player, supported tag edits, imports and exports; no unauthorized copyrighted-media download.

## 17 MallowPhotos

**In progress** · shotwell

Tested subset — JPEG rotation to PNG with dimensions.

Open examples — albums and import workflow.

Full target — import, folders/tags/albums, thumbnails, image viewer, basic edits, EXIF display/removal, duplicates detection with preview and no silent deletion.

## 18 MallowBeat

**In progress** · hydrogen

Tested subset — PCM loop rendering and frame count.

Open examples — pattern editor, MIDI and mixer.

Full target — local drum sequencer, tempo, pattern editor, mixer, metronome, MIDI where supported, original/license-clear samples, project save/load, WAV export.

## 19 MallowVoice

**In progress** · audacity ffmpeg

Tested subset — Noise reduction on generated WAV.

Open examples — microphone input and waveform UI.

Full target — explicit microphone recording, waveform, trim, noise reduction where supported, export and optional offline transcription; no impersonation functionality by default.

## 20 MallowCast

**In progress** · gnome-network-displays

Tested subset — Wireless interface inventory only.

Open examples — actual Miracast sessions.

Full target — screen mirroring to compatible receiver/client over supported LAN protocols, user approval, visible session, stop button, quality settings, platform and hardware limitations.

## 21 MallowGames

**In progress** · gnome-chess gnome-mahjongg

Tested subset — Desktop game search and rejection of unknown name.

Open examples — running a game, controllers and stopping.

Full target — game library, search, launch/stop, controller configuration where supported, performance settings and imported legitimate game installations; use open-source original sample games, no commercial asset redistribution.

## 22 MallowChat

**In progress** · qtox

Tested subset — Tox address checksum fixture.

Open examples — authenticated messaging, delivery, contacts and encryption.

Full target — encrypted local messaging, authenticated peer identity, friend approval, one-to-one and group chat, attachments, offline queue for reachable peers, message delivery status, local history deletion and optional secure export. Internet-free only when devices have a reachable local network path.

## 23 MallowConnect

**In progress** · kdeconnect

Tested subset — Local device-folder listing with fixture.

Open examples — physical pairing and phone actions.

Full target — companion phone discovery and secure pairing, file sharing, clipboard sharing with consent, device status and supported remote actions. Android/iOS feature parity is not guaranteed. Use supported platform APIs and disclose restricted functions; never bypass platform protections or read private messages remotely.

## 24 MallowVerify

**In progress** · local files only

Tested subset — Transfer manifest creation and mismatch detection.

Open examples — large files, removable media and malformed manifest handling.

Full target — create and check local file manifests offline using file size and SHA-256. No service account or network connection is involved.

## 25 MallowSpace

**In progress** · nautilus

Tested subset — Private local storage import and collision refusal.

Open examples — multi-user storage, authentication and LAN use.

Full target — self-hosted local personal storage on user's computer, upload/download, folders, authentication, permissions, conflict detection, optional LAN access, backup and restore. Do not expose network services publicly by default.

## 26 MallowDownload

**In progress** · uget

Tested subset — Loopback download with Unicode, zero bytes and truncated response.

Open examples — internet services, pause and resume.

Full target — HTTP/HTTPS jobs, queue, pause/resume when server supports ranges, retries, speed limits, schedule, metadata, safe destinations, checksum verification and error display. No DRM bypass, credential theft or piracy-oriented features.

## 27 MallowMeet

**In progress** · qtox

Tested subset — Tox address checksum fixture.

Open examples — microphone, camera, calls and consent.

Full target — local-network audio/video calls using maintained real-time media technologies; invite and authorize participants, mute/camera controls, device selection, visible call indicators, screen-share consent, secure signaling and clear connection failures.

## 28 MallowRemote

**In progress** · remmina remmina-plugin-rdp

Tested subset — RDP profile creation and newline rejection.

Open examples — remote connection, consent and revocation.

Full target — remote desktop for owned or explicitly authorized machines through maintained protocols; authenticated pairing, consent, session expiry, revoke, permissions and visible monitoring. No unattended hidden access by default.

## 29 MallowSync

**In progress** · syncthing-gtk

Tested subset — One-level local folder sync, conflict preservation and repeat.

Open examples — remote sync, nested folders and recovery.

Full target — selected folder sync, checksums, incremental updates, conflict copies, offline resumption, filters, deletion preview, device trust and version history where supported.

## 30 MallowBrowser

**In progress** · firefox-esr

Tested subset — Firefox ESR home page rendering in a test VM, dedicated profile creation, private launch arguments, Unicode URL handling and four search URL formats.

Open examples — Live search results, default handler registration, tab management, site permissions, history, bookmarks, updates and downloads.

Full target — integrate an actively maintained browser/browser engine with tabs, bookmarks, downloads, history, privacy controls, permission prompts and security updates. Do not build an unmaintained custom browser engine; do not weaken sandbox or certificate validation.

## 31 MallowCode

**In progress** · geany

Tested subset — Python parsing without execution.

Open examples — editor, Git and debugging.

Full target — file tree, editor, syntax highlight, search/replace, terminal, Git integration, diagnostics through LSP, build/run/debug integration where real tools exist. Include Python, HTML/CSS/JS, PHP, C/C++, Java and common shell workflows.

## 32 MallowTerminal

**In progress** · gnome-terminal

Tested subset — Executable login shell listing.

Open examples — terminal session and controls.

Full target — shell sessions, tabs/splits, profiles, themes, copy/paste, search, history controls, working directory integration and safe confirmation for operations proposed by AI.

## 33 MallowLab

**In progress** · Mallow code

Tested subset — Disposable permissions lesson and feedback.

Open examples — further practicals and sandboxing.

Full target — interactive Linux subject practicals on filesystem, permissions, users/groups, shells, process control, packages, networking, services, configuration, logs and shell scripting. Disposable sandbox for risky exercises, theory + actual execution + feedback, offline lessons and example data.

## 34 MallowDB

**In progress** · sqlitebrowser

Tested subset — CSV to SQLite with query and Unicode.

Open examples — DB GUI, external servers and administration.

Full target — connect to SQLite and optional installed PostgreSQL, MariaDB/MySQL and MongoDB servers using maintained clients when available; browse schemas/collections, run queries, CRUD, CSV/JSON export, confirmations for destructive operations and secure credential storage. Do not assume unsupported local drivers or bundle database licenses improperly.

## 35 MallowWeb

**In progress** · Mallow code

Tested subset — Static HTML, local preview and denial of other paths.

Open examples — server profiles and project management.

Full target — local development profiles for PHP, Python, Node.js, static sites and databases, localhost default, process start/stop/logs, project templates and clear port conflicts. Do not expose development servers publicly by default.

## 36 MallowAuto

**In progress** · actiona

Tested subset — Plan then verified copy.

Open examples — workflow editor and scheduling.

Full target — drag/drop workflows for file actions, schedules, scripts, data conversion and app actions; validate input/output, permission boundaries, dry run where feasible, log, cancel and approval before destructive or sensitive operations.

## 37 MallowAPI

**In progress** · Mallow code

Tested subset — Loopback JSON POST and GET.

Open examples — authenticated APIs, variables and request history.

Full target — request builder, HTTP methods, headers/body, variables/environments, authentication options, request history, collection import/export, response formatting and basic automated assertions; secrets stay local.

## 38 MallowXRay

**In progress** · gnome-system-monitor

Tested subset — Current-user process tree.

Open examples — live visualization and traces.

Full target — visualize process trees, CPU/memory, files, network activity and supported safe system-call traces for owned processes, using existing Linux instrumentation and clearly scoped permissions. Include example traces and educational explanations.

## 39 MallowAI

**In progress** · Mallow code

Tested subset — Resource summary and malformed model refusal.

Open examples — model inference, local chat and Q&A.

Full target — optional locally installed open models via maintained local runtime, chat, local document Q&A with explicit selection and command explanation. Models may require several GB and more RAM; offer model tiers and CPU/GPU detection. Treat documents as untrusted content. Read-only by default; tool/command actions via typed allowlisted capabilities, preview and explicit user approval. Never execute raw model-generated shell automatically, nor promise perfect accuracy.

## 40 MallowVM

**In progress** · gnome-boxes qemu-utils

Tested subset — QCOW2 creation, check and size inspection.

Open examples — ISO boot, guests and management.

Full target — manage supported virtualization engine, create/import VMs, ISO attach, resource selection, NAT by default, start/stop, snapshots if backend supports them, guest console and safe storage management. Display virtualization hardware requirements.

## 41 MallowShield

**In progress** · gnome-logs

Tested subset — Digest verification, mismatch refusal and dpkg audit.

Open examples — wider security signals.

Full target — inspect trusted local system signals, package/update state, authentication logs, firewall status, suspicious changes and enabled services; show reason/evidence and remediation suggestions. Do not claim to detect all malware or perform unauthorized scanning.

## 42 MallowVault

**In progress** · keepassxc-full

Tested subset — Scrypt and AES-GCM file round trip, wrong key and tamper rejection.

Open examples — independent security audit and larger storage.

Full target — encrypted local storage using established audited encryption/container solutions; unlock/lock, create/import/export vault, secure credential handling and recovery instructions. No custom cryptography, hidden backdoors or universal password recovery.

## 43 MallowUndo

**In progress** · meld

Tested subset — Text difference and preserved copy.

Open examples — configuration snapshots and recovery.

Full target — snapshots or supported configuration backups, preview changes, restore selected configurations and verify. Clearly state filesystem prerequisites and that not all actions can be undone; preserve personal files and external data according to explicit scope.

## 44 MallowFix

**In progress** · gnome-logs

Tested subset — Read-only dpkg audit and resource report.

Open examples — service diagnostics and repair.

Full target — structured diagnostics for broken packages, service failures, DNS/network problems, disk space, permissions and audio. Preview evidence and exact actions; use allowlisted privileged operations via polkit, safe backup and confirmation before applying repair. No blanket permission changes or indiscriminate deletion.

## 45 MallowBackup

**In progress** · deja-dup

Tested subset — Versioned file backup, restore and hash comparison.

Open examples — scheduling, retention and large backups.

Full target — user-selected file backup, scheduling, versioned backups, encrypted backup option, retention, checksum validation, preview restore and safe destinations. Test restoration; ensure backups to local disks don't masquerade as protection from disk failure.

## 46 MallowMonitor

**In progress** · gnome-system-monitor

Tested subset — Load, memory and home disk measurements.

Open examples — live charts, GPU and process control.

Full target — CPU, memory, disk, battery, GPU where supported, temperature, network, process list, filters, logs and controlled owned-process termination. Distinguish missing sensors.

## 47 MallowPrivacy

**In progress** · gnome-control-center

Tested subset — Autostart entry listing with fixture.

Open examples — permissions and policy enforcement.

Full target — report applicable permission controls, user-configured network access, telemetry settings, startup apps, search-index exclusions and session data. Do not promise universal app sandboxing; identify app package type and available enforcement.

## 48 MallowStore

**In progress** · gnome-software

Tested subset — Installed package search.

Open examples — catalog, installation and signed upgrades.

Full target — browse/search configured trusted repositories, install/remove/update signed packages, permissions, disk usage, progress and rollback limitations; apt/deb support and optional Flatpak integration. Never bypass package signatures or trust arbitrary repositories silently.

## 49 MallowSettings

**In progress** · gnome-control-center

Tested subset — GNOME preferences read.

Open examples — live settings changes and persistence.

Full target — accounts, display, audio, network, Bluetooth, language, time, power, printers, accessibility, appearance, keyboard, notifications, privacy and updates via supported system APIs.

## 50 MallowRescue

**In progress** · gnome-disk-utility

Tested subset — Read-only block inventory and a file copy.

Open examples — rescue media and disk recovery.

Full target — separate offline rescue tools, inspect logs, verify disks read-only first, mount read-only by default, recover user files with documented limits, assist with supported backup restore and boot repair. Destructive operations require separate explicit authorization.

## 51 MallowExplorer

**In progress** · nautilus

Tested subset — Verified file copy and collision refusal.

Open examples — tabs, navigation and file management.

Full target — local file manager with tabs, split view, navigation, search, preview, copy/move, trash, permissions, removable devices, compression/archive handling and integration with sharing/conversion. Safely handle filenames, symbolic links, archive traversal, conflicts and large transfers; respect Linux permissions.
