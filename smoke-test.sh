#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
./client/smoke-test.sh
./server/build.sh
./host/test-gateway.sh
python3 tools/test_https_gateway.py
python3 tools/test_v053_source_regressions.py
cmp client/build/forassum-live.iso isos/ForAssum-Client-Live.iso
cmp server/build/forassum-server-live.iso isos/ForAssum-Server-Live.iso
[[ $(stat -c%s images/Blank-Forum-State.img) -eq 8388608 ]]
(cd . && sha256sum -c SHA256SUMS)
echo 'FORASSUM_DUAL_OS_v019_RSA4096_ECDSA_CA_STORE_RELEASE_TESTS_OK'
