#!/usr/bin/env bash
# Launch packaged, bare-metal ForAssum client/server ISO in QEMU.
# This launcher runs on the HOST. The guest OS is native assembly, no Linux guest.
set -euo pipefail
cd "$(dirname "$0")/.."
role=${1:-}
firmware=${2:-uefi}
case "$role" in client|server);; *) echo 'Usage: tools/launch.sh client|server bios|uefi' >&2;exit 2;;esac
case "$firmware" in bios|uefi);; *) echo 'Use bios or uefi' >&2;exit 2;;esac
command -v qemu-system-x86_64 >/dev/null || { echo 'Install qemu-system-x86 (Debian/Ubuntu)' >&2;exit 1; }
iso="isos/ForAssum-${role^}-Live.iso"
[[ -r "$iso" ]] || { echo "Missing packaged $iso" >&2; exit 1; }
mkdir -p state
args=(-m 256M -boot order=d -no-reboot)
if [[ $firmware == uefi ]]; then
  code=${OVMF_CODE:-}
  if [[ -z "$code" ]]; then
    for p in /usr/share/OVMF/OVMF_CODE.fd /usr/share/OVMF/OVMF_CODE_4M.fd /usr/share/edk2/ovmf/OVMF_CODE.fd /usr/share/edk2/x64/OVMF_CODE.4m.fd; do
      if [[ -f $p ]]; then code=$p;break;fi
    done
  fi
  [[ -n "$code" && -f "$code" ]] || { echo 'Install ovmf and/or set OVMF_CODE' >&2;exit 1; }
  args+=(-drive "if=pflash,format=raw,readonly=on,file=$code")
  vars=${OVMF_VARS:-}
  if [[ -z "$vars" ]]; then
    for p in /usr/share/OVMF/OVMF_VARS.fd /usr/share/OVMF/OVMF_VARS_4M.fd /usr/share/edk2/ovmf/OVMF_VARS.fd /usr/share/edk2/x64/OVMF_VARS.4m.fd; do
      if [[ -f $p ]]; then vars=$p;break;fi
    done
  fi
  if [[ -n $vars && -f $vars ]]; then
    if [[ ! -e "state/ovmf-${role}.fd" ]]; then cp "$vars" "state/ovmf-${role}.fd";fi
    args+=(-drive "if=pflash,format=raw,file=state/ovmf-${role}.fd")
  fi
fi
if [[ $role == server ]]; then
  if [[ ! -e state/forum-data.img ]]; then
    cp images/Blank-Forum-State.img state/forum-data.img
    echo 'Created persistent state/forum-data.img. Never delete this to keep posts/accounts.'
  fi
  args+=(-drive 'file=state/forum-data.img,format=raw,if=ide,index=0,media=disk')
  bind=${FORASSUM_BIND:-127.0.0.1}
  port=${FORASSUM_PORT:-9099}
  net=(-netdev "user,id=net0,hostfwd=tcp:${bind}:${port}-10.0.2.15:8080" -device e1000,netdev=net0)
  echo "Server host access: http://${bind}:${port}/"
else
  net=(-netdev user,id=net0 -device e1000,netdev=net0)
  echo 'Client opens offline about:home. Click [URL] to browse HTTP sites or forum: http://10.0.2.2:9099/'
  echo 'For virt-manager click [URL] and enter http://SERVER-VM-IP:8080/'
fi
args+=(-drive "file=$iso,format=raw,if=ide,index=2,media=cdrom,readonly=on")
args+=("${net[@]}")
args+=(-debugcon "file:state/${role}-debug.log" -global isa-debugcon.iobase=0xe9)
exec qemu-system-x86_64 "${args[@]}" "${@:3}"
