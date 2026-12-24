"""TLS-verified public downloads through the native proxy, without Fake-IP DNS."""

import ipaddress
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.parse import urlencode, urljoin, urlsplit

MAX_BYTES = 64 * 1024 * 1024
CURL = "/usr/bin/curl" if sys.platform == "darwin" else "curl"


def public_address(host):
    try:
        address = ipaddress.ip_address(host)
        if not address.is_global: raise ValueError("Only public addresses are supported")
        return str(address)
    except ValueError:
        # A malformed/private IP literal must not be reinterpreted as a domain.
        if ":" in host or host.replace(".", "").isdigit(): raise ValueError("Only public addresses are supported")
    url = "https://dns.google/resolve?" + urlencode({"name": host, "type": "A"})
    result = subprocess.run([CURL, "--silent", "--show-error", "--fail", "--max-time", "20",
                             "--max-filesize", "1048576", "--connect-to", "dns.google:443:8.8.8.8:443", url],
                            capture_output=True, timeout=25)
    if result.returncode: raise ValueError("Public DNS lookup failed: " + result.stderr.decode(errors="replace")[:2000])
    if len(result.stdout) > 1048576: raise ValueError("DNS response exceeds limit")
    answer = json.loads(result.stdout)
    for item in answer.get("Answer", []):
        if item.get("type") == 1:
            address = ipaddress.ip_address(item["data"])
            if address.is_global: return str(address)
    raise ValueError("Public DNS did not return a public IPv4 address")


def fetch(url, destination):
    workspace = Path(os.environ["BENCHSAGE_DOCKER_WORKSPACE"]).resolve()
    destination = Path(destination).resolve()
    if not destination.is_relative_to(workspace): raise ValueError("Downloads must stay inside this role's workspace")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=workspace / ".tmp", prefix="fetch-") as temporary:
        output, headers = Path(temporary) / "body", Path(temporary) / "headers"
        for _ in range(6):
            parts = urlsplit(url)
            if parts.scheme not in {"http", "https"} or not parts.hostname or parts.username or parts.password or any(ord(c) < 32 for c in url):
                raise ValueError("Use an anonymous HTTP(S) URL")
            host = parts.hostname.encode("idna").decode(); port = parts.port or (443 if parts.scheme == "https" else 80)
            if port not in {80, 443}: raise ValueError("Only public HTTP(S) ports 80 and 443 are supported")
            address = public_address(host)
            connect_host = "[" + host + "]" if ":" in host else host
            connect_address = "[" + address + "]" if ":" in address else address
            # --connect-to changes routing, while curl still validates the TLS
            # certificate and SNI against the original URL hostname.
            command = [CURL, "--silent", "--show-error", "--max-time", "30", "--max-filesize", str(MAX_BYTES),
                       "--connect-to", f"{connect_host}:{port}:{connect_address}:{port}",
                       "--dump-header", str(headers), "--output", str(output), "--write-out", "%{http_code}", url]
            result = subprocess.run(command, capture_output=True, timeout=35)
            if result.returncode: raise ValueError("Download failed: " + result.stderr.decode(errors="replace")[:2000])
            status = int(result.stdout)
            if output.stat().st_size > MAX_BYTES: raise ValueError("Download exceeds 64 MiB")
            if status in {301, 302, 303, 307, 308}:
                location = [line.split(":", 1)[1].strip() for line in headers.read_text().splitlines() if line.lower().startswith("location:")]
                if not location: raise ValueError("Redirect has no Location")
                url = urljoin(url, location[-1]); continue
            if not 200 <= status < 300: raise ValueError(f"Download returned HTTP {status}")
            size = output.stat().st_size
            os.replace(output, destination)
            return {"url": url, "status": status, "bytes": size, "destination": str(destination)}
    raise ValueError("Too many download redirects")


def main():
    try:
        if len(sys.argv) != 3: raise ValueError("Usage: benchsage-fetch PUBLIC_URL WORKSPACE_FILE")
        print(json.dumps(fetch(sys.argv[1], sys.argv[2])))
        return 0
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
        print(f"benchsage-fetch: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__": sys.exit(main())
