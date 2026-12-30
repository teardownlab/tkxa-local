import getpass
import os
import sys
from urllib.parse import quote

from camera_settings import HOST

os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp"
os.environ["OPENCV_LOG_LEVEL"] = "SILENT"
import cv2


def main():
    profile = 1 if "--leve" in sys.argv else 0
    password = quote(getpass.getpass("Senha ONVIF do aplicativo: "), safe="")
    url = f"rtsp://admin:{password}@{HOST}:8554/profile{profile}"
    cap = cv2.VideoCapture(
        url,
        cv2.CAP_FFMPEG,
        [cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 7000, cv2.CAP_PROP_READ_TIMEOUT_MSEC, 5000],
    )
    title = "TKXA - Esc para sair"
    try:
        if not cap.isOpened():
            sys.exit("Falha ao conectar. Confira IP, senha e servico ONVIF.")
        cv2.namedWindow(title, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(title, 960, 540)
        while True:
            ok, frame = cap.read()
            if not ok:
                sys.exit("Fluxo interrompido.")
            cv2.imshow(title, frame)
            if (
                cv2.waitKey(1) & 255 in (27, ord("q"))
                or cv2.getWindowProperty(title, cv2.WND_PROP_VISIBLE) < 1
            ):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
