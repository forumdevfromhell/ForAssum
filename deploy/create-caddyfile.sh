#!/usr/bin/env bash
# Generates host-side TLS reverse-proxy config, does not install it.
set -euo pipefail
if [[ $# -ne 1 || ! "$1" =~ ^[a-zA-Z0-9][a-zA-Z0-9.-]*[a-zA-Z0-9]$ || "$1" != *.* ]]; then
  echo "Usage: $0 your-real-forum-domain.example" >&2
  exit 2
fi
# Prevent accidental leading/trailing dot, consecutive dots, or any shell interpolation.
if [[ "$1" == *..* || "$1" == .* || "$1" == *. ]]; then
  echo "Invalid domain" >&2; exit 2
fi
repo_root="$(cd "$(dirname "$0")/.." && pwd)"
output="$repo_root/deploy/Caddyfile.generated"
sed "s/forum\.example\.org/$1/g" "$repo_root/deploy/Caddyfile.example" > "$output"
printf 'Wrote %s\nRun: sudo caddy validate --adapter caddyfile --config %s\n' "$output" "$output"
