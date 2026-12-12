import ipaddress
import logging
import socket
from dataclasses import dataclass
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import httpx

from app.core.exceptions import AppException

logger = logging.getLogger(__name__)

USER_AGENT = "SparkDigitBot/1.0 (+https://sparkdigit.local/bot)"
BLOCKED_HOSTNAMES = {"localhost", "localhost.localdomain", "ip6-localhost", "ip6-loopback"}
BLOCKED_SUFFIXES = (".local", ".internal", ".localhost", ".lan", ".home", ".corp")
MAX_REDIRECTS = 5
REQUEST_TIMEOUT_SECONDS = 12.0


@dataclass(frozen=True)
class ValidatedTarget:
    normalized_url: str
    final_url: str
    status_code: int
    robots_allowed: bool


def _is_unsafe_ip(ip_str: str) -> bool:
    """Return True if IP address is private, loopback, link-local, multicast, or reserved."""
    try:
        ip_obj = ipaddress.ip_address(ip_str)
    except ValueError:
        return True

    return (
        ip_obj.is_private
        or ip_obj.is_loopback
        or ip_obj.is_link_local
        or ip_obj.is_multicast
        or ip_obj.is_reserved
        or ip_obj.is_unspecified
    )


def validate_public_url(raw_url: str) -> str:
    """Validate URL syntax and block SSRF targets (private IPs, localhost, internal hosts)."""
    candidate = raw_url.strip()
    if not candidate:
        raise AppException("Please provide a website URL.", status_code=422, code="INVALID_URL")

    if not candidate.startswith(("http://", "https://")):
        candidate = f"https://{candidate}"

    parsed = urlparse(candidate)
    if parsed.scheme not in {"http", "https"}:
        raise AppException(
            "Only http and https URLs are supported.",
            status_code=422,
            code="INVALID_URL_SCHEME",
        )

    if parsed.username or parsed.password:
        raise AppException(
            "URLs containing embedded credentials are not allowed.",
            status_code=422,
            code="UNSAFE_URL",
        )

    hostname = (parsed.hostname or "").strip().lower()
    if not hostname:
        raise AppException("Website URL must include a valid domain name.", status_code=422, code="INVALID_URL")

    if hostname in BLOCKED_HOSTNAMES or any(hostname.endswith(suffix) for suffix in BLOCKED_SUFFIXES):
        raise AppException(
            "Internal or localhost URLs cannot be analyzed for security reasons.",
            status_code=400,
            code="SSRF_BLOCKED",
        )

    # Check if hostname is a direct IP literal
    try:
        ipaddress.ip_address(hostname)
        if _is_unsafe_ip(hostname):
            raise AppException(
                "Private or loopback IP addresses cannot be analyzed.",
                status_code=400,
                code="SSRF_BLOCKED",
            )
    except ValueError:
        # Resolve domain name and verify every resolved IP is public
        try:
            addr_info = socket.getaddrinfo(hostname, parsed.port or (443 if parsed.scheme == "https" else 80))
        except socket.gaierror as exc:
            raise AppException(
                f"Could not resolve domain '{hostname}'. Please verify the URL.",
                status_code=400,
                code="DNS_RESOLUTION_FAILED",
            ) from exc

        resolved_ips = {info[4][0] for info in addr_info if info[4]}
        if not resolved_ips:
            raise AppException(
                f"No network addresses resolved for '{hostname}'.",
                status_code=400,
                code="DNS_RESOLUTION_FAILED",
            )

        for ip_str in resolved_ips:
            if _is_unsafe_ip(ip_str):
                raise AppException(
                    "Target domain resolves to a restricted private or internal network address.",
                    status_code=400,
                    code="SSRF_BLOCKED",
                )

    return parsed.geturl()


def check_robots_txt(target_url: str) -> bool:
    """Check robots.txt politely; returns True if crawling is permitted."""
    parsed = urlparse(target_url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    rp = RobotFileParser()
    try:
        with httpx.Client(
            timeout=5.0,
            follow_redirects=False,
            headers={"User-Agent": USER_AGENT},
        ) as client:
            resp = client.get(robots_url)
            if resp.status_code == 200 and resp.text:
                rp.parse(resp.text.splitlines())
                allowed = rp.can_fetch(USER_AGENT, target_url) and rp.can_fetch("*", target_url)
                return allowed
            return True
    except httpx.HTTPError:
        # If robots.txt is unreachable, proceed cautiously with homepage-level checks
        return True


def validate_and_probe_website(raw_url: str) -> ValidatedTarget:
    """Validate URL, guard against unsafe redirects, check robots.txt, and confirm accessibility."""
    current_url = validate_public_url(raw_url)
    normalized_url = current_url

    with httpx.Client(
        timeout=REQUEST_TIMEOUT_SECONDS,
        follow_redirects=False,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        },
    ) as client:
        for _ in range(MAX_REDIRECTS + 1):
            try:
                resp = client.get(current_url)
            except httpx.TimeoutException as exc:
                raise AppException(
                    f"Timed out while connecting to {current_url}.",
                    status_code=504,
                    code="WEBSITE_TIMEOUT",
                ) from exc
            except httpx.HTTPError as exc:
                raise AppException(
                    f"Unable to reach {current_url}: {exc}",
                    status_code=502,
                    code="WEBSITE_UNREACHABLE",
                ) from exc

            if resp.status_code in {301, 302, 303, 307, 308}:
                location = resp.headers.get("location")
                if not location:
                    break
                next_url = urljoin(current_url, location)
                current_url = validate_public_url(next_url)
                continue

            if resp.status_code in {401, 403}:
                raise AppException(
                    f"Website returned HTTP {resp.status_code} (access restricted or blocked).",
                    status_code=403,
                    code="WEBSITE_BLOCKED",
                )

            if resp.status_code >= 400:
                raise AppException(
                    f"Website returned HTTP {resp.status_code} and could not be analyzed.",
                    status_code=400,
                    code="WEBSITE_HTTP_ERROR",
                )

            robots_allowed = check_robots_txt(current_url)
            if not robots_allowed:
                raise AppException(
                    "This website's robots.txt disallows automated crawling.",
                    status_code=403,
                    code="ROBOTS_DISALLOWED",
                )

            return ValidatedTarget(
                normalized_url=normalized_url,
                final_url=current_url,
                status_code=resp.status_code,
                robots_allowed=robots_allowed,
            )

    raise AppException(
        "Website exceeded the maximum number of safe redirects.",
        status_code=400,
        code="TOO_MANY_REDIRECTS",
    )
