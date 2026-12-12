# ForAssum DualOS v0.22.8 - TCP reassembly queue lifecycle repair

This release builds on the supplied v0.22.7 source. Navigator and its TCP/TLS/browser logic remain x86-64 Assembly. C is confined to the existing UEFI loader and host-side test harnesses.

## Reproduced defect and Assembly fix

The v0.22.7 out-of-order receive queue did not retire entries that had become **fully covered by a later, longer in-order TCP retransmission**. Its drain loop only removed an entry when the expected receive sequence pointed *inside* that entry (or exactly at its end), not when the contiguous stream had already advanced **past** its end. Those stale entries permanently occupied one of the 32 slots. A sustained TLS certificate flight could then run out of queue slots, dropping future segments, leaving the TLS record incomplete even though the NIC continued receiving traffic.

The v0.22.8 Assembly code now retires such obsolete entries, preserving FIN sequence handling and never ACKing bytes it has not buffered. An exact regression is included: it **fails against the original v0.22.7 kernel**, passes against the patched kernel, and stresses all 32 queue entries being superseded before accepting new TCP data. Existing reverse-order full-size TLS record, duplicate, overlap, and delayed FIN tests also pass.

On TLS incomplete-record timeouts, Navigator now reports `received` (contiguous TCP bytes), `complete` (end of the latest complete TLS record), and `queue` (out-of-order slot count). That makes a further stage-4 stall diagnosable without guessing at its cause. No certificate, AES-GCM, Finished, or CA validation gates have been disabled.

## Testing and limits

Run `cd client && ./smoke-test.sh`. The browser/TLS suite, including cryptographic validation and HTML parsing, passes. The hybrid USB/UEFI ISO is rebuilt with an updated v0.22.8 title and image metadata. The forum server is unchanged. QEMU/OVMF is unavailable in this build environment, so this release is **not** certified to complete a live 4chan connection; the specific queue-staleness defect is reproduced and fixed in the Assembly receive handler.

Under virt-manager use the existing UEFI + one-core + Intel E1000 configuration and navigate to `https://boards.4chan.org/g/`. If stage 4 fails again, the numeric `received`, `complete`, and `queue` values are the decisive next evidence. ForAssum remains experimental software, not a security-audited production browser.
