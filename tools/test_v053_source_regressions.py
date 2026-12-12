#!/usr/bin/env python3
"""Build-level invariants for the patched native assembly paths, not a VM test."""
from pathlib import Path
import re
r=Path(__file__).resolve().parents[1]
for side in ('client','server'):
    kernel=(r/side/'src'/'kernel.S').read_text()
    dhcp=(r/side/'src'/'dhcp.S').read_text()
    test=(r/side/'tests'/'hosted_dhcp.c').read_text()
    assert '24000000000' in dhcp
    assert 'dhcp_udp68_seen' in kernel and 'dhcp_ipv4_bad' in kernel
    assert 'dhcp_ui_port68' in dhcp and 'dhcp_ui_ipv4' in dhcp
    assert 'OPT4(28,ip(192,168,122,255))' in test
    if side == 'client':
        assert 'mov dword ptr [rdi], r12d' in kernel  # v0.7 themed repaint clears glyph backgrounds
        assert 'call fb_paint_window' in kernel
    else:
        assert 'mov dword ptr [rdi], 0       # erase old pixels' in kernel
server=(r/'server/src/kernel.S').read_text()
rows=[int(x) for x in re.findall(r'mov word ptr \[cur_y\],(\d+)',server.split('server_monitor_update:')[1].split('# VGA:')[0])]
assert rows==[17,18,19,20,21],rows
assert 'server_monitor_clear_line:' in server
print('FORASSUM_V053_DHCP_DIAGNOSTICS_AND_CONSOLE_LAYOUT_SOURCE_OK')
