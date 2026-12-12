ForAssum
The bare-metal forum server OS that exists because apparently PHP was too normal.
No Linux. No Apache. No Nginx. No systemd. No database server.

Just a bootable ISO, an x86-64 kernel, a network card, and a forum.

Yes, I made an operating system to host a forum.

No, that was not the sensible solution.

Welcome to ForAssum, an experiment in taking the simple concept of an internet message board and escalating it into an operating-system development problem.

Most people install a forum on an existing server. I decided that was for cowards, so I made the forum be the server. You boot the ISO, the machine initializes its network hardware, obtains an IPv4 address, and starts answering HTTP requests. It has its own kernel and networking code. It does not boot into a Linux distribution and run somebody else's web stack.

A forum should not need a bootloader. This one has more than one.
What the actual hell is this?
ForAssum's native server component is a bare-metal x86-64 forum OS, built around assembly-language kernel, networking, account, and forum logic. The build also includes a small C-based UEFI loader. Python and conventional compilers are used on the development machine to produce and test the images, not as a web application runtime inside the guest.

The current standalone server package comes from the ForAssum DualOS v0.22.8 bundle. Its own server version is v0.3.1. Those numbers describe different things, because even the versioning needs adult supervision.

What it actually does:
- Boots as a server OS from an ISO, with BIOS and UEFI launch paths.
- Runs a native Intel E1000 network driver and a minimal IPv4, DHCP, and TCP stack.
- Serves an HTML forum over HTTP/1.0 on TCP port 8080.
- Handles categories/threads, creating threads, replies, registration, login, logout, and prototype moderation/account controls.
- Uses an attached 8 MiB writable IDE disk image for persistent forum state.
- Can run under QEMU or on compatible real hardware with the supported peripherals.
Things you don't need inside the server OS: a shell, a package manager, a web server daemon, or the comforting illusion that this was a reasonable project.
The architecture of a cry for help
          YOUR WEB BROWSER
                 |
                 | HTTP, because we enjoy danger
                 v
       +---------------------+
       |    FORASSUM ISO     |
       |---------------------|
       |  BIOS / UEFI boot   |
       |  x86-64 kernel      |
       |  Intel E1000 driver |
       |  DHCP + IPv4 + TCP  |
       |  HTTP forum logic   |
       |  Accounts + posts   |
       +---------------------+
                 |
                 | IDE disk I/O
                 v
          forum-data.img
        (8 MiB of destiny)
This is not a PHP forum running in a container. This is not a custom skin over an existing web server. The forum server is part of the thing you boot. If the forum goes down, you don't restart Apache. You have a much more interesting problem.
Run the disaster in QEMU
From the standalone server directory, with QEMU installed:
./run.sh
Then open:
http://127.0.0.1:9099/
The QEMU launcher forwards host port 9099 to guest port 8080, and binds that host port to loopback by default.

To try UEFI instead, install OVMF firmware and run:
./run-uefi.sh
To rebuild the ISO and run the hosted checks:
./build.sh
./smoke-test.sh
For a boot-level QEMU test with network and persistence checks, when QEMU and curl are available:
./smoke-test-qemu.sh
Build tooling requires Python 3, GNU binutils, GCC, Clang, and lld-link. The guest forum runtime is not a Python program. Please let me have this one.

Important: build/forum-data.img holds persistent state. Back it up before replacing, resetting, or rebuilding your test environment. Accidentally deleting your entire forum because it lives in an eight-megabyte disk image is an especially efficient form of self-harm to your data.
Run it on actual hardware, you absolute menace
The goal is to boot the ISO on compatible x86-64 hardware, not depend on QEMU forever. QEMU is a test machine here, not a secret Linux host doing the forum's work.

For the current server build you need:
- The bootable build/forassum-server-live.iso.
- A writable IDE primary-master state disk initialized from build/forum-data.img.
- A supported Intel E1000-compatible network interface. This implementation does not magically support whatever NIC you found in a drawer.
- A network providing DHCP, or an explicitly understood fallback network configuration.
- A client that can reach the guest's TCP port 8080.
Consult VM-QUICKSTART.txt and the launch scripts for the exact disk and NIC layout. The quickstart file contains historical version text, so prefer this README for current package information.

A note for the aspiring datacenter operator: an ISO is not your persistent database. Keep the writable state disk attached, or your posts will experience a surprise reincarnation.
What's in this repository?
Path	What it contains
src/kernel.S	Kernel, drivers, and low-level networking code.
src/server_logic.S	HTTP and forum request handling.
src/accounts.S	Prototype account and session implementation.
src/boot.S, src/bios-stage2.S	Native boot code.
src/uefi-loader.c	Minimal UEFI loader.
build/forassum-server-live.iso	Bootable server image.
build/forum-data.img	Writable persistent state disk image.
run.sh, run-uefi.sh	QEMU launchers.
build.sh, tools/, tests/	Host-side builds and tests.
TODO.md, IMPROVEMENTS.md	The outstanding technical debt, carefully preserved for future suffering.


Known horrors, also known as limitations
This is an experimental alpha and not safe to expose directly to the public internet.
- No native HTTPS. Traffic is plain HTTP. Do not send meaningful passwords or private data through it on an untrusted network.
- Prototype password hashing. The current account code uses salted FNV-1a, which is not an appropriate password hashing algorithm. This needs replacing before real-world use.
- Eight-account capacity. At present, the account implementation has a small fixed limit. We built a whole OS and then gave it fewer seats than a minivan.
- Limited TCP concurrency. The current server design is small and single-peer-oriented, not a production-grade multitasking web server.
- Limited hardware support. The implemented NIC target is Intel E1000. Bare metal means you get to care about hardware again. Congratulations.
- Minimal web support. The forum serves HTML over its own HTTP stack. It is not a general-purpose browser, a modern web framework, or a full replacement for hardened server software.
Keep it in QEMU or on an isolated test LAN. The presence of login forms is not proof of secure authentication. The presence of an ISO is not proof of production readiness. The presence of me building this is arguably proof of the opposite.
Why?
Because somebody asked whether a forum could run without the usual software stack, and instead of saying "yes" and going home, I apparently took that as a challenge to remove the operating system too.

The result is a forum that can require bootloader debugging, network driver debugging, TCP debugging, and disk-image debugging before you can argue with a stranger about programming languages.

Most forums have an installation guide. This one has a boot procedure.

If this project teaches anything, it's that "can we?" and "should we?" are questions best kept in separate rooms.
License and credits
See the accompanying project files and any applicable upstream license notices for distribution terms. This README does not invent a license for code whose licensing status has not been verified.
ForAssum: Because apt install was apparently an insult to my bloodline.

Please do not deploy your arguments to bare metal without adult supervision.
