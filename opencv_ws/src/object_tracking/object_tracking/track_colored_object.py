# import rclpy
# from rclpy.node import Node
# from sensor_msgs.msg import Image
# from std_msgs.msg import String
# from cv_bridge import CvBridge
# import cv2 as cv
# import numpy as np
# import json
# from math import hypot


# class ColorTracker(Node):

#     def __init__(self):
#         super().__init__('color_tracker')

#         self.bridge = CvBridge()

#         self.subscription = self.create_subscription(
#             Image,
#             '/camera/image_raw',
#             self.image_callback,
#             10
#         )

#         self.publisher = self.create_publisher(
#             String,
#             '/detected_objects',
#             10
#         )

#         # Tracking storage
#         self.objects = {}
#         self.next_id = 0

#     # ---------------- TRACKING ----------------
#     def update_tracking(self, detections):
#         updated_objects = {}

#         for (cx, cy) in detections:
#             matched = False

#             for obj_id, (px, py) in self.objects.items():
#                 dist = hypot(cx - px, cy - py)

#                 if dist < 50:  # distance threshold
#                     updated_objects[obj_id] = (cx, cy)
#                     matched = True
#                     break

#             if not matched:
#                 updated_objects[self.next_id] = (cx, cy)
#                 self.next_id += 1

#         self.objects = updated_objects

#     # ---------------- IMAGE CALLBACK ----------------
#     def image_callback(self, msg):
#         frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

#         hsv = cv.cvtColor(frame, cv.COLOR_BGR2HSV)

#         # ----------- COLOR RANGE (RED example) -----------
#         lower1 = np.array([0, 120, 70])
#         upper1 = np.array([10, 255, 255])

#         lower2 = np.array([170, 120, 70])
#         upper2 = np.array([180, 255, 255])

#         mask1 = cv.inRange(hsv, lower1, upper1)
#         mask2 = cv.inRange(hsv, lower2, upper2)
#         mask = mask1 + mask2

#         # ----------- MORPHOLOGY (robustness) -----------
#         kernel = np.ones((5, 5), np.uint8)
#         mask = cv.erode(mask, kernel, iterations=1)
#         mask = cv.dilate(mask, kernel, iterations=2)

#         # ----------- CONTOURS -----------
#         contours, _ = cv.findContours(mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)

#         detections = []

#         for cnt in contours:
#             area = cv.contourArea(cnt)

#             if area > 500:  # filter noise
#                 x, y, w, h = cv.boundingRect(cnt)
#                 cx = int(x + w / 2)
#                 cy = int(y + h / 2)

#                 detections.append((cx, cy))

#                 # Draw
#                 cv.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
#                 cv.circle(frame, (cx, cy), 5, (255, 0, 0), -1)

#         # ----------- TRACKING -----------
#         self.update_tracking(detections)

#         # ----------- PUBLISH -----------
#         output = []

#         for obj_id, (cx, cy) in self.objects.items():
#             output.append({
#                 "id": obj_id,
#                 "x": cx,
#                 "y": cy
#             })

#             cv.putText(frame, f"ID {obj_id}", (cx, cy - 10),
#                        cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

#         msg_out = String()
#         msg_out.data = json.dumps(output)
#         self.publisher.publish(msg_out)

#         cv.imshow("Tracking", frame)
#         cv.imshow("Mask", mask)
#         cv.waitKey(1)


# def main(args=None):
#     rclpy.init(args=args)
#     node = ColorTracker()
#     rclpy.spin(node)
#     node.destroy_node()
#     rclpy.shutdown()

#!/usr/bin/env python3
"""
color_detector_node.py
Subscribes to an existing camera topic, runs HSV detection + Kalman tracking,
publishes /object_coords and /detected_image.

Run:
    ros2 run <your_pkg> color_detector_node.py
    # or with a different camera topic:
    ros2 run <your_pkg> color_detector_node.py --ros-args -p image_topic:=/your/camera/topic
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Point
from cv_bridge import CvBridge
import cv2
import numpy as np


# ── Tune these HSV ranges for your environment ────────────────────────────────
COLORS = {
    "red": {
        "lower1": (0,   100, 80),  "upper1": (10,  255, 255),
        "lower2": (165, 100, 80),  "upper2": (179, 255, 255),
        "draw":   (0, 0, 255),
    },
    "blue": {
        "lower": (100, 80, 60),    "upper": (130, 255, 255),
        "draw":  (255, 80, 0),
    },
    "green": {
        "lower": (40, 60, 60),     "upper": (80, 255, 255),
        "draw":  (0, 200, 50),
    },
}

MIN_AREA   = 800   # px² — ignore small blobs
MIN_CIRC   = 0.3   # circularity filter (0=any, 1=perfect circle)
MAX_MISSED = 20    # frames before dropping a track
ASSOC_DIST = 100   # px — max distance to link detection → track


# ── Kalman filter: state = [x, y, vx, vy] ────────────────────────────────────
def make_kalman(cx, cy):
    kf = cv2.KalmanFilter(4, 2)
    kf.measurementMatrix   = np.eye(2, 4, dtype=np.float32)
    kf.transitionMatrix    = np.array([[1,0,1,0],[0,1,0,1],
                                        [0,0,1,0],[0,0,0,1]], np.float32)
    kf.processNoiseCov     = np.eye(4, dtype=np.float32) * 0.03
    kf.measurementNoiseCov = np.eye(2, dtype=np.float32) * 0.1
    kf.errorCovPost        = np.eye(4, dtype=np.float32)
    kf.statePost           = np.array([[cx],[cy],[0.],[0.]], np.float32)
    return kf


class Track:
    _id = 0
    def __init__(self, cx, cy, color):
        self.id     = Track._id; Track._id += 1
        self.color  = color
        self.kf     = make_kalman(cx, cy)
        self.cx, self.cy = cx, cy
        self.bbox   = None
        self.missed = 0
        self.hits   = 0


# ── Main node ─────────────────────────────────────────────────────────────────
class ColorDetectorNode(Node):

    def __init__(self):
        super().__init__('color_detector')

        self.declare_parameter('image_topic', '/camera/image_raw')
        image_topic = self.get_parameter('image_topic').value

        self.bridge  = CvBridge()
        self.clahe   = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        self.kernel  = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        self.tracks  = {}

        # Subscriber — your existing camera node
        self.sub = self.create_subscription(
            Image, image_topic, self.callback, 10
        )

        # Publishers
        self.coord_pub = self.create_publisher(Point, '/object_coords',   10)
        self.image_pub = self.create_publisher(Image, '/detected_image',  10)

        self.get_logger().info(f'Subscribed to {image_topic}')
        self.get_logger().info('Publishing → /object_coords  /detected_image')

    # ── Main callback ─────────────────────────────────────────────────────────
    def callback(self, msg: Image):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        detections = self.detect(frame)
        self.update_tracks(detections)

        annotated = self.draw(frame.copy())

        # Publish coords for every confirmed track
        for t in self.tracks.values():
            if t.hits >= 2:
                self.coord_pub.publish(
                    Point(x=t.cx, y=t.cy, z=float(t.id))
                )

        # Publish annotated image
        out = self.bridge.cv2_to_imgmsg(annotated, encoding='bgr8')
        out.header = msg.header
        self.image_pub.publish(out)

    # ── Detection ─────────────────────────────────────────────────────────────
    def detect(self, frame):
        blurred = cv2.GaussianBlur(frame, (7, 7), 0)
        h, s, v = cv2.split(cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV))
        hsv = cv2.merge([h, s, self.clahe.apply(v)])   # CLAHE on V only

        found = []
        for name, cfg in COLORS.items():
            if "lower1" in cfg:
                mask = cv2.bitwise_or(
                    cv2.inRange(hsv, cfg["lower1"], cfg["upper1"]),
                    cv2.inRange(hsv, cfg["lower2"], cfg["upper2"]),
                )
            else:
                mask = cv2.inRange(hsv, cfg["lower"], cfg["upper"])

            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN,   self.kernel, iterations=2)
            mask = cv2.morphologyEx(mask, cv2.MORPH_DILATE, self.kernel, iterations=1)

            for c in cv2.findContours(mask, cv2.RETR_EXTERNAL,
                                       cv2.CHAIN_APPROX_SIMPLE)[0]:
                area = cv2.contourArea(c)
                if area < MIN_AREA:
                    continue
                p = cv2.arcLength(c, True)
                if p == 0 or (4 * np.pi * area / p**2) < MIN_CIRC:
                    continue
                M = cv2.moments(c)
                if M["m00"] == 0:
                    continue
                cx = M["m10"] / M["m00"]
                cy = M["m01"] / M["m00"]
                found.append((cx, cy, cv2.boundingRect(c), name))

        return found

    # ── Kalman track update ───────────────────────────────────────────────────
    def update_tracks(self, detections):
        # Predict
        for t in self.tracks.values():
            p = t.kf.predict()
            t.cx, t.cy = float(p[0][0]), float(p[1][0])

        matched_t, matched_d = set(), set()
        pairs = []
        for di, (cx, cy, _, col) in enumerate(detections):
            for tid, t in self.tracks.items():
                if t.color != col:
                    continue
                if np.hypot(cx - t.cx, cy - t.cy) < ASSOC_DIST:
                    pairs.append((np.hypot(cx - t.cx, cy - t.cy), di, tid))

        for _, di, tid in sorted(pairs):
            if di in matched_d or tid in matched_t:
                continue
            cx, cy, bbox, _ = detections[di]
            t = self.tracks[tid]
            t.kf.correct(np.array([[cx],[cy]], np.float32))
            s = t.kf.statePost
            t.cx, t.cy = float(s[0][0]), float(s[1][0])
            t.bbox = bbox; t.missed = 0; t.hits += 1
            matched_d.add(di); matched_t.add(tid)

        # New tracks
        for di, (cx, cy, bbox, col) in enumerate(detections):
            if di not in matched_d:
                t = Track(cx, cy, col)
                t.bbox = bbox; t.hits = 1
                self.tracks[t.id] = t

        # Drop lost tracks
        for tid in [k for k, t in self.tracks.items() if k not in matched_t]:
            self.tracks[tid].missed += 1
        for tid in [k for k, t in self.tracks.items() if t.missed > MAX_MISSED]:
            del self.tracks[tid]

    # ── Draw ─────────────────────────────────────────────────────────────────
    def draw(self, frame):
        for t in self.tracks.values():
            if t.hits < 2 or t.bbox is None:
                continue
            col = COLORS[t.color]["draw"]
            x, y, w, h = t.bbox
            cv2.rectangle(frame, (x, y), (x+w, y+h), col, 2)
            cv2.drawMarker(frame, (int(t.cx), int(t.cy)),
                           col, cv2.MARKER_CROSS, 14, 2)
            cv2.putText(frame, f'#{t.id} {t.color} ({int(t.cx)},{int(t.cy)})',
                        (x, y - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.55, col, 2)
        cv2.putText(frame,
                    f'Tracks: {sum(1 for t in self.tracks.values() if t.hits>=2)}',
                    (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200,200,200), 2)
        return frame


# ─────────────────────────────────────────────────────────────────────────────
def main(args=None):
    rclpy.init(args=args)
    node = ColorDetectorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()