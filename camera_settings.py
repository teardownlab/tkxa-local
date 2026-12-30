import os
from ipaddress import IPv4Address

ip = IPv4Address(os.environ.get("TKXA_IP") or input("IPv4 local da camera: ").strip())
if (
    not ip.is_private
    or ip.is_loopback
    or ip.is_unspecified
    or ip.is_multicast
    or ip.is_reserved
):
    raise SystemExit("Use o IPv4 privado da sua camera.")
HOST = str(ip)
