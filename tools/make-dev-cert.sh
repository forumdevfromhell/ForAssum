#!/usr/bin/env bash
# Creates a self-signed test cert for localhost HTTPS. Not a public certificate.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p state
openssl req -x509 -newkey rsa:3072 -nodes -days 3 -sha256 \
  -keyout state/dev-localhost-key.pem -out state/dev-localhost-cert.pem \
  -subj '/CN=localhost' -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1'
chmod 600 state/dev-localhost-key.pem
printf 'TEST certificate ready. Trust explicitly only in an isolated test setup.\n'
