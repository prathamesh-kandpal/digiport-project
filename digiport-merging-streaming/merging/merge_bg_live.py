import os
import cv2
import numpy as np
import subprocess
import time

# ----------------------------
# Inputs
# ----------------------------
BG_IMAGE_PATH = "bg_frame.png"

ROOM_STREAMS = [
    "http://localhost:5080/LiveApp/streams/room1.m3u8",
    "http://localhost:5080/LiveApp/streams/room2.m3u8",
    "http://localhost:5080/LiveApp/streams/room3.m3u8",
]

OUT_STREAM = "rtmp://localhost/LiveApp/merged"

OUT_W = 2048
OUT_H = 1024

DIFF_THRESHOLD = 25
OUT_FPS = 5.0

USE_GAUSSIAN_BLUR = True
BLUR_KSIZE = (5, 5)

USE_MASK_TEMPORAL_SMOOTH = True
MASK_SMOOTH_ALPHA = 0.6  # higher = smoother, more lag

# Morphology
KERNEL = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))


def open_cap(url: str) -> cv2.VideoCapture:
    cap = cv2.VideoCapture(url)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open stream: {url}")
    return cap


def start_ffmpeg_writer():
    return subprocess.Popen(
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
            "-g", str(int(OUT_FPS)),          # keyframe every ~1s (helps HLS/WebRTC)
            "-keyint_min", str(int(OUT_FPS)),
            "-pix_fmt", "yuv420p",
            "-f", "flv",
            OUT_STREAM,
        ],
        stdin=subprocess.PIPE,
    )


def main():
    # Improve OpenCV+FFmpeg behavior for live HLS
    os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = (
        "fflags;nobuffer|flags;low_delay|max_delay;0|rw_timeout;5000000"
    )

    # ----------------------------
    # Load static background image
    # ----------------------------
    bg = cv2.imread(BG_IMAGE_PATH, cv2.IMREAD_COLOR)
    if bg is None:
        raise RuntimeError(f"Could not load {BG_IMAGE_PATH}")
    bg = cv2.resize(bg, (OUT_W, OUT_H), interpolation=cv2.INTER_AREA)
    bg_gray = cv2.cvtColor(bg, cv2.COLOR_BGR2GRAY)

    # ----------------------------
    # Open room streams
    # ----------------------------
    room_caps = [open_cap(u) for u in ROOM_STREAMS]

    # Separate temporal mask state per stream (FIXES GHOSTING)
    prev_masks = [None] * len(room_caps)

    # ----------------------------
    # Start ffmpeg output
    # ----------------------------
    ffmpeg = start_ffmpeg_writer()
    if ffmpeg.stdin is None:
        raise RuntimeError("FFmpeg stdin pipe not created")

    print("Merge service started (static bg)")

    frame_count = 0
    last_print = time.time()

    try:
        while True:
            # If ffmpeg died, stop early with a clear error
            if ffmpeg.poll() is not None:
                raise RuntimeError("FFmpeg exited (AMS may have rejected stream). Check ffmpeg output / AMS logs.")

            frames = []
            for i, cap in enumerate(room_caps):
                ok, f = cap.read()
                if not ok:
                    print(f"[warn] Stream {i} read failed, retrying in 0.2s...")
                    time.sleep(0.2)
                    ok2, f2 = cap.read()
                    if not ok2:
                        raise RuntimeError(f"Stream {i} repeatedly failed: {ROOM_STREAMS[i]}")
                    f = f2

                f = cv2.resize(f, (OUT_W, OUT_H), interpolation=cv2.INTER_AREA)
                frames.append(f)

            merged = bg.copy()

            for i, f in enumerate(frames):
                f_gray = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
                diff_gray = cv2.absdiff(f_gray, bg_gray)

                if USE_GAUSSIAN_BLUR:
                    diff_gray = cv2.GaussianBlur(diff_gray, BLUR_KSIZE, 0)

                _, mask = cv2.threshold(diff_gray, DIFF_THRESHOLD, 255, cv2.THRESH_BINARY)

                # Morphology: open then close (clean noise + fill holes)
                mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, KERNEL)
                mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, KERNEL)

                if USE_MASK_TEMPORAL_SMOOTH:
                    mask_f = mask.astype(np.float32) / 255.0
                    if prev_masks[i] is None:
                        prev_masks[i] = mask_f
                    else:
                        prev_masks[i] = (MASK_SMOOTH_ALPHA * prev_masks[i]) + ((1.0 - MASK_SMOOTH_ALPHA) * mask_f)
                    mask = (prev_masks[i] > 0.5).astype(np.uint8) * 255

                mask3 = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
                merged = np.where(mask3 == 255, f, merged)

            try:
                ffmpeg.stdin.write(merged.tobytes())
            except BrokenPipeError:
                raise RuntimeError("FFmpeg pipe broke (AMS rejected stream or ffmpeg exited).")

            frame_count += 1

            now = time.time()
            if now - last_print > 5:
                print(f"frames_out={frame_count}")
                last_print = now

    except KeyboardInterrupt:
        print("\nStopping merge service...")
    finally:
        for cap in room_caps:
            cap.release()
        try:
            if ffmpeg.stdin:
                ffmpeg.stdin.close()
        except Exception:
            pass
        try:
            ffmpeg.wait(timeout=5)
        except Exception:
            pass


if __name__ == "__main__":
    main()
