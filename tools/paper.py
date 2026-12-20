"""Look for dark marker dots on a bright sheet. Never generate robot targets."""

import time
import urllib.request

import cv2
import numpy as np


def locate(image):
    h, w = image.shape[:2]
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    white = cv2.inRange(hsv, (0, 0, 205), (179, 90, 255))
    contours, _ = cv2.findContours(white, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return dict(points=[], corners=[], edges=[], ready=False)
    sheet = max(contours, key=cv2.contourArea)
    if cv2.contourArea(sheet) < 0.045 * w * h:
        return dict(points=[], corners=[], edges=[], ready=False)
    x, y, width, height = cv2.boundingRect(sheet)
    edges = [
        name
        for name, clipped in zip(
            ("left", "top", "right", "bottom"),
            (x < 3, y < 3, x + width > w - 3, y + height > h - 3),
        )
        if clipped
    ]
    mask = np.zeros_like(gray)
    cv2.drawContours(mask, [sheet], -1, 255, -1)
    dark = cv2.inRange(gray, 0, 192) & mask
    blobs, _ = cv2.findContours(dark, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    pts = []
    for blob in blobs:
        area = cv2.contourArea(blob)
        if not 4 <= area <= 0.012 * cv2.contourArea(sheet):
            continue
        box = cv2.minAreaRect(blob)
        if min(box[1]) < 0.32 * max(box[1]) or area < 0.52 * np.prod(box[1]):
            continue
        if cv2.pointPolygonTest(sheet, box[0], True) < 2:
            continue
        outer = np.zeros_like(gray)
        cv2.drawContours(outer, [blob], -1, 255, -1)
        ring = cv2.dilate(outer, np.ones((7, 7), np.uint8)) > outer
        if np.mean(white[ring]) > 158:
            pts.append(box[0])
    hull = cv2.convexHull(sheet)
    approx = cv2.approxPolyDP(hull, 0.035 * cv2.arcLength(hull, True), True)
    corners = []
    if not edges and len(approx) == 4 and cv2.isContourConvex(approx):
        q = approx[:, 0].astype(np.float32)
        q = np.roll(q, -int(q.sum(axis=1).argmin()), axis=0)
        if q[1, 0] < q[-1, 0]:
            q = q[[0, 3, 2, 1]]
        corners = q.tolist()

    def norm(points):
        return [[round(float(x / w), 4), round(float(y / h), 4)] for x, y in points]

    ready = False
    if corners and pts:
        transform = cv2.getPerspectiveTransform(
            q, np.float32([[0, 0], [297, 0], [297, 210], [0, 210]])
        )
        xy = cv2.perspectiveTransform(np.float32([pts]), transform)[0]
        candidates = []
        for a, b in ((0, 0), (297, 0), (297, 210), (0, 210)):
            distances = np.linalg.norm((xy - [a, b]) / [297, 210], axis=1)
            if distances.min() < 0.22:
                candidates.append(pts[int(distances.argmin())])
        pts = candidates
        ready = len(pts) == 4
    else:
        pts = []
    return dict(points=norm(pts), corners=norm(corners), edges=edges, ready=ready)


def observe(url):
    try:
        with urllib.request.urlopen(url, timeout=0.65) as response:
            stamp = int(response.headers.get("x-captured-at-unix-ns", "0"))
            if abs(time.time_ns() - stamp) > 2_000_000_000:
                return None
            image = cv2.imdecode(
                np.frombuffer(response.read(), np.uint8), cv2.IMREAD_COLOR
            )
            return locate(image) if image is not None else None
    except (OSError, ValueError, cv2.error):
        return None
