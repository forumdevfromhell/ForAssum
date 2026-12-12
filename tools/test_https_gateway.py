#!/usr/bin/env python3
"""Verified, CA-trusted TLS handshake to the optional host bridge and back."""
import http.server
import os
import pathlib
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]

class Backend(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"FROM FORASSUM TEST BACKEND"
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *args): pass

with tempfile.TemporaryDirectory(prefix="forassum-tls-") as temp:
    temp = pathlib.Path(temp)
    key, cert = temp/'key.pem', temp/'cert.pem'
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
                    "-keyout", str(key), "-out", str(cert), "-subj", "/CN=localhost",
                    "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Backend) as backend:
        th = threading.Thread(target=backend.serve_forever, daemon=True)
        th.start()
        port = socket.socket()
        port.bind(("127.0.0.1",0)); chosen=port.getsockname()[1];port.close()
        process = subprocess.Popen([sys.executable, str(ROOT/'tools/https_gateway.py'),
                                   '--cert', str(cert), '--key', str(key),
                                   '--listen', f'127.0.0.1:{chosen}',
                                   '--backend', f'127.0.0.1:{backend.server_address[1]}'],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            ctx = ssl.create_default_context(cafile=str(cert))
            for attempt in range(40):
                try:
                    with socket.create_connection(('127.0.0.1',chosen),timeout=.5) as sock:
                        with ctx.wrap_socket(sock,server_hostname='localhost') as tls:
                            assert tls.version() in ('TLSv1.3','TLSv1.2')
                            tls.sendall(b"GET / HTTP/1.0\r\nHost: localhost\r\n\r\n")
                            result=b''
                            while True:
                                piece=tls.recv(4096)
                                if not piece:break
                                result+=piece
                            assert b"FROM FORASSUM TEST BACKEND" in result
                            print('FORASSUM_OPTIONAL_TLS_GATEWAY_REAL_VERIFIED_HANDSHAKE_OK')
                            break
                except (ConnectionError, TimeoutError):
                    time.sleep(.1)
            else:
                raise RuntimeError('Could not negotiate a TLS connection with the bridge')
        finally:
            process.terminate()
            process.wait(timeout=6)
            backend.shutdown()
