> **Current combined release: v0.5.2.** Please read the top-level [`README.md`](../README.md) and [`docs/VM_DHCP_AND_MOUSE.md`](../docs/VM_DHCP_AND_MOUSE.md). Older instructions below describe the previous baseline.

# ForAssum Server OS v0.3

An independent native assembly x86-64 OS which boots directly into an HTTP forum server. No Linux in the guest. E1000 and DHCP determine the IP, forum TCP listener uses guest port 8080, and persistent accounts/posts live in an attached 8 MiB IDE state disk.

Assembly source: `src/kernel.S`, `src/server_logic.S`, `src/accounts.S`. The first registered account is the admin. The admin can ban other accounts. The server monitor displays current TCP peer, last peer IP, last account involved, and connection/request counters. One in-flight TCP peer only.

Run `./build.sh` to compile and run native assembly unit tests; run `./smoke-test-qemu.sh` for a real VM boot/network/persistence test on your machine. Authentication is a proof of concept with an inadequate salted FNV hash, not production secure.

To boot alongside the client with preserved state use the root package's `../run-server-uefi.sh`, not a raw extracted file without an IDE data disk. See `../README.md` and `../docs/SECURITY.md`.
