#!/usr/bin/env python3
"""OPTIONAL HOST-SIDE HTTPS bridge for ForAssum ServerOS.

This is a development aid, not native TLS inside the assembly kernel.
TLS terminates on the Linux host; the final hop to the bare-metal guest is
HTTP and MUST stay on a trusted local/private network.
Requires only Python's stdlib and a PEM X.509 certificate/key.
"""
import argparse
import socket
import socketserver
import ssl
from contextlib import closing

MAX_REQUEST = 1900


def parse_endpoint(s):
    host, separator, port = s.rpartition(":")
    if not separator or not host:
        raise argparse.ArgumentTypeError("Use HOST:PORT")
    try:
        number = int(port)
        if not 0 < number < 65536:
            raise ValueError()
    except ValueError:
        raise argparse.ArgumentTypeError("Port must be 1..65535")
    return (host, number)


class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.settimeout(15)
        incoming = bytearray()
        try:
            while b"\r\n\r\n" not in incoming:
                piece = self.request.recv(1024)
                if not piece:
                    return
                incoming.extend(piece)
                if len(incoming) > MAX_REQUEST:
                    return self.reject(413)
            header, body = incoming.split(b"\r\n\r\n", 1)
            lines = header.split(b"\r\n")
            # Assembly ServerOS is an HTTP/1.0 application with no chunked parser.
            if not lines[0].startswith((b"GET ", b"POST ")):
                return self.reject(405)
            content_length = 0
            for line in lines[1:]:
                low = line.lower()
                if low.startswith(b"transfer-encoding:"):
                    return self.reject(501)
                if low.startswith(b"content-length:"):
                    try:
                        content_length = int(line.split(b":", 1)[1].strip())
                    except (ValueError, OverflowError):
                        return self.reject(400)
            if content_length < 0 or len(header) + 4 + content_length > MAX_REQUEST:
                return self.reject(413)
            while len(body) < content_length:
                part = self.request.recv(min(1024, content_length - len(body)))
                if not part:
                    return self.reject(400)
                body.extend(part)
            message = header + b"\r\n\r\n" + body[:content_length]
            with closing(socket.create_connection(self.server.backend, timeout=8)) as upstream:
                upstream.settimeout(12)
                upstream.sendall(message)
                while True:
                    part = upstream.recv(8192)
                    if not part:
                        break
                    self.request.sendall(part)
        except (OSError, ssl.SSLError):
            try:
                self.reject(502)
            except OSError:
                pass

    def reject(self, status):
        texts = {400: "Bad Request", 405: "Method Not Allowed", 413: "Payload Too Large",
                 501: "Not Implemented", 502: "Bad Gateway"}
        message = texts[status].encode()
        self.request.sendall(b"HTTP/1.0 " + str(status).encode() + b" " + message +
                             b"\r\nContent-Type: text/plain\r\nConnection: close\r\nContent-Length: " +
                             str(len(message)).encode() + b"\r\n\r\n" + message)


class Server(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 12

    def get_request(self):
        sock, addr = super().get_request()
        try:
            sock.settimeout(8)
            return self.tls.wrap_socket(sock, server_side=True), addr
        except (OSError, ssl.SSLError):
            sock.close()
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--listen", type=parse_endpoint, default=("127.0.0.1", 8443))
    parser.add_argument("--backend", type=parse_endpoint, default=("127.0.0.1", 9099))
    parser.add_argument("--cert", required=True, help="PEM certificate")
    parser.add_argument("--key", required=True, help="PEM private key")
    args = parser.parse_args()
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    ctx.load_cert_chain(args.cert, args.key)
    with Server(args.listen, Handler) as server:
        server.backend = args.backend
        server.tls = ctx
        print(f"Host TLS: https://{args.listen[0]}:{args.listen[1]} -> "
              f"guest HTTP {args.backend[0]}:{args.backend[1]}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
