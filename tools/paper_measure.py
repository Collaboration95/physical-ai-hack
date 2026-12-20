"""Measure manually identified image points in A4 coordinates only."""
import argparse
import cv2
import numpy as np
from paper import locate


def measure(path, pixels):
    video = cv2.VideoCapture(path)
    planes = []
    frames = 0
    while True:
        ok, frame = video.read()
        if not ok:
            break
        frames += 1
        paper = locate(frame)
        if not paper["ready"]:
            continue
        h, w = frame.shape[:2]
        corners = np.float32(paper["corners"]) * np.float32([w, h])
        planes.append(corners)
    video.release()
    if not planes:
        raise ValueError("No complete paper detections")
    corners = np.median(planes, axis=0)
    error = np.max(np.linalg.norm(planes - corners, axis=2), axis=1)
    print(len(planes), "complete detections in", frames, "frames")
    print("95th percentile corner deviation in pixels", round(float(np.percentile(error,95)),2))
    if np.percentile(error,95) > 5:
        raise ValueError("Unstable paper or camera")
    H = cv2.getPerspectiveTransform(corners, np.float32([[0,0],[297,0],[297,210],[0,210]]))
    return cv2.perspectiveTransform(np.float32([pixels]), H)[0]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("video")
    parser.add_argument("xy", type=float, nargs="+")
    args = parser.parse_args()
    print("Sheet-plane estimates only, millimetres from image upper left paper corner")
    print(measure(args.video, np.array(args.xy).reshape(-1, 2)).round(1))
