import cv2
import numpy as np
import subprocess
import time

# ----------------------------
# Inputs
# ----------------------------

BG_IMAGE_PATH = "bg_frame_small.png"   # static background frame
ROOM_STREAMS = [
    "http://localhost:5080/LiveApp/streams/room1.m3u8",
    "http://localhost:5080/LiveApp/streams/room2.m3u8",
    "http://localhost:5080/LiveApp/streams/room3.m3u8",
]

OUT_STREAM = "rtmp://localhost/LiveApp/merged"

OUT_W = 2048
OUT_H = 1024
OUT_FPS = 5.0
DIFF_THRESHOLD = 25

KERNEL = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))


def open_cap(url: str):
    cap = cv2.VideoCapture(url)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open stream: {url}")
    return cap


def main():
    # ---- Load static background ----
    bg = cv2.imread(BG_IMAGE_PATH, cv2.IMREAD_COLOR)
    if bg is None:
        raise RuntimeError(f"Cannot load background image: {BG_IMAGE_PATH}")

    bg = cv2.resize(bg, (OUT_W, OUT_H), interpolation=cv2.INTER_AREA)
    bg_gray = cv2.cvtColor(bg, cv2.COLOR_BGR2GRAY)

    # ---- Open room streams ----
    room_caps = [open_cap(u) for u in ROOM_STREAMS]

    # ---- Start ffmpeg publisher ----
    ffmpeg = subprocess.Popen(
        [
            "ffmpeg",
            "-loglevel", "warning",
            "-f", "rawvideo",
            "-pix_fmt", "bgr24",
            "-s", f"{OUT_W}x{OUT_H}",
            "-r", str(OUT_FPS),
            "-i", "-",
            "-an",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-tune", "zerolatency",
            "-pix_fmt", "yuv420p",
            "-f", "flv",
            OUT_STREAM,
        ],
        stdin=subprocess.PIPE,
    )

    print("Merge service started (static bg image)")

    try:
        while True:
            frames = []
            for i, cap in enumerate(room_caps):
                ok, f = cap.read()
                if not ok:
                    print(f"[warn] stream {i} ended/stalled")
                    time.sleep(0.1)
                    continue

                f = cv2.resize(f, (OUT_W, OUT_H), interpolation=cv2.INTER_AREA)
                frames.append(f)

            if len(frames) != len(room_caps):
                continue

            merged = bg.copy()

            for f in frames:
                f_gray = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
                diff = cv2.absdiff(f_gray, bg_gray)

                _, mask = cv2.threshold(diff, DIFF_THRESHOLD, 255, cv2.THRESH_BINARY)
                mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, KERNEL)

                mask3 = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
                merged = np.where(mask3 == 255, f, merged)

            ffmpeg.stdin.write(merged.tobytes())

    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        for cap in room_caps:
            cap.release()
        try:
            ffmpeg.stdin.close()
        except Exception:
            pass
        ffmpeg.wait(timeout=5)


if __name__ == "__main__":
    main()
