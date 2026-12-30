import getpass
import time
from urllib.parse import quote

import av

from camera_settings import HOST


def test(profile, password):
    url = f"rtsp://admin:{quote(password, safe='')}@{HOST}:8554/profile{profile}"
    with av.open(url, options={"rtsp_transport": "tcp"}, timeout=(6, 5)) as source:
        counts = {"audio": 0, "video": 0}
        for s in source.streams:
            if s.type in counts:
                print(
                    profile,
                    s.type,
                    s.codec_context.name,
                    s.codec_context.sample_rate
                    if s.type == "audio"
                    else (s.codec_context.width, s.codec_context.height),
                )
        start = time.monotonic()
        for packet in source.demux():
            if packet.size and packet.stream.type in counts:
                counts[packet.stream.type] += 1
            if time.monotonic() - start >= 10:
                break
        print("Pacotes em 10 s", counts)


if __name__ == "__main__":
    password = getpass.getpass("Senha ONVIF: ")
    for i in (0, 1):
        try:
            test(i, password)
        except (av.error.FFmpegError, OSError, ValueError) as exc:
            print(i, type(exc).__name__)

