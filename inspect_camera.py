from camera_settings import HOST

"""Read only ONVIF device and media metadata for the confirmed TKXA."""
import base64
import datetime
import getpass
import hashlib
import http.client
import os
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit

DEVICE = "/onvif/device_service"


def query(path, method, body=""):
    ns = "device" if path == DEVICE else "media"
    uri = f"http://www.onvif.org/ver10/{ns}/wsdl"
    nonce = os.urandom(16)
    now = datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    b64 = lambda b: base64.b64encode(b).decode()
    digest = b64(hashlib.sha1(nonce + now.encode() + password.encode()).digest())
    prefix = "http://docs.oasis-open.org/wss/2004/01/oasis-200401-wss-"
    xml = f"""<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope" xmlns:m="{uri}" xmlns:w="{prefix}wssecurity-secext-1.0.xsd" xmlns:u="{prefix}wssecurity-utility-1.0.xsd">
    <s:Header><w:Security><w:UsernameToken><w:Username>admin</w:Username>
    <w:Password Type="{prefix}username-token-profile-1.0#PasswordDigest">{digest}</w:Password>
    <w:Nonce EncodingType="{prefix}soap-message-security-1.0#Base64Binary">{b64(nonce)}</w:Nonce>
    <u:Created>{now}</u:Created></w:UsernameToken></w:Security></s:Header>
    <s:Body><m:{method}>{body}</m:{method}></s:Body></s:Envelope>"""
    c = http.client.HTTPConnection(HOST, 6688, timeout=5)
    try:
        c.request(
            "POST",
            path,
            xml.encode(),
            {
                "Content-Type": f'application/soap+xml; charset=utf-8; action="{uri}/{method}"'
            },
        )
        r = c.getresponse()
        print(method, r.status)
        root = ET.fromstring(r.read(262144))
        if root.find(".//{*}Fault") is not None:
            print("SOAP fault", root.findtext(".//{*}Subcode/{*}Value"))
            return ET.Element("empty")
        return root
    finally:
        c.close()


if __name__ == "__main__":
    password = getpass.getpass("Senha ONVIF: ")
    info = query(DEVICE, "GetDeviceInformation")
    for tag in ("Manufacturer", "Model", "FirmwareVersion", "HardwareId"):
        print(tag, info.findtext(".//{*}" + tag))
    caps = query(DEVICE, "GetCapabilities", "<m:Category>All</m:Category>")
    for service in caps.findall(".//{*}Capabilities/*"):
        url = urlsplit(service.findtext("{*}XAddr") or "")
        print(service.tag.split("}")[-1], url.path)
        if (
            service.tag.endswith("}Media")
            and url.hostname == HOST
            and url.port == 6688
            and url.path.startswith("/onvif/")
        ):
            profiles = query(url.path, "GetProfiles")
            for i, p in enumerate(profiles.findall(".//{*}Profiles")):
                print("Profile", i)
                for kind in ("VideoEncoderConfiguration", "AudioEncoderConfiguration"):
                    for enc in p.findall("{*}" + kind):
                        print(
                            kind,
                            [
                                (k, enc.findtext(".//{*}" + k))
                                for k in (
                                    "Encoding",
                                    "Width",
                                    "Height",
                                    "FrameRateLimit",
                                    "BitrateLimit",
                                    "SampleRate",
                                )
                                if enc.findtext(".//{*}" + k)
                            ],
                        )
