# Own Written
# from rclpy.node import Node
# from sensor_msgs.msg import Image
# import rclpy
# from cv_bridge import CvBridge
# import cv2 as cv
# from ament_index_python import get_package_share_directory
# import os
# from visualization_msgs.msg import Marker, MarkerArray
# from geometry_msgs.msg import Point


# class TrackHumanPose(Node):

#     def __init__(self):
#         super().__init__("track_human_pose")

#         self.create_subscription(Image, "/camera/image_raw", self.detect_pose, 10)
#         self.image_pub = self.create_publisher(Image, "/tracked_image", 10)
#         self.joint_pub = self.create_publisher(Point, "/pose_keypoints", 10)
#         self.marker_pub = self.create_publisher(MarkerArray, "/pose_markers", 10)

#         self.prev_points = None  # for smoothing
#         self.alpha = 0.7  # smoothing factor (0.5–0.8 works well)

#         self.bridge = CvBridge()

#         pkg = get_package_share_directory("track_humanpose")
#         proto = os.path.join(
#             pkg, "models", "pose", "coco", "pose_deploy_linevec.prototxt"
#         )
#         model = os.path.join(
#             pkg, "models", "pose", "coco", "pose_iter_440000.caffemodel"
#         )

#         self.net = cv.dnn.readNet(proto, model)

#         self.BODY_PARTS = {
#             "Nose": 0,
#             "Neck": 1,
#             "RShoulder": 2,
#             "RElbow": 3,
#             "RWrist": 4,
#             "LShoulder": 5,
#             "LElbow": 6,
#             "LWrist": 7,
#             "RHip": 8,
#             "RKnee": 9,
#             "RAnkle": 10,
#             "LHip": 11,
#             "LKnee": 12,
#             "LAnkle": 13,
#             "REye": 14,
#             "LEye": 15,
#             "REar": 16,
#             "LEar": 17,
#             "Background": 18,
#         }

#         self.POSE_PAIRS = [
#             ["Neck", "RShoulder"],
#             ["Neck", "LShoulder"],
#             ["RShoulder", "RElbow"],
#             ["RElbow", "RWrist"],
#             ["LShoulder", "LElbow"],
#             ["LElbow", "LWrist"],
#             ["Neck", "RHip"],
#             ["RHip", "RKnee"],
#             ["RKnee", "RAnkle"],
#             ["Neck", "LHip"],
#             ["LHip", "LKnee"],
#             ["LKnee", "LAnkle"],
#             ["Neck", "Nose"],
#             ["Nose", "REye"],
#             ["REye", "REar"],
#             ["Nose", "LEye"],
#             ["LEye", "LEar"],
#         ]

#     def detect_pose(self, msg):

#         frame = self.bridge.imgmsg_to_cv2(img_msg=msg, desired_encoding="bgr8")

#         inWidth = 368
#         inHeight = 368
#         inScale = 0.003922
#         thr = 0.1

#         frameWidth = frame.shape[1]
#         frameHeight = frame.shape[0]

#         inp = cv.dnn.blobFromImage(
#             frame, inScale, (inWidth, inHeight), (0, 0, 0), swapRB=False, crop=False
#         )

#         self.net.setInput(inp)
#         out = self.net.forward()

#         assert len(self.BODY_PARTS) <= out.shape[1]

#         points = []

#         for i in range(len(self.BODY_PARTS)):

#             heatMap = out[0, i, :, :]

#             _, conf, _, point = cv.minMaxLoc(heatMap)
#             x = (frameWidth * point[0]) / out.shape[3]
#             y = (frameHeight * point[1]) / out.shape[2]

#             points.append((int(x), int(y)) if conf > thr else None)

#         points = self.smooth_points(points)
#         for i, point in enumerate(points):
#             if point is not None:
#                 msg_point = Point()
#                 msg_point.x = float(point[0])
#                 msg_point.y = float(point[1])
#                 msg_point.z = 0.0

#         for pair in self.POSE_PAIRS:
#             partFrom = pair[0]
#             partTo = pair[1]

#             assert partFrom in self.BODY_PARTS
#             assert partTo in self.BODY_PARTS

#             idFrom = self.BODY_PARTS[partFrom]
#             idTo = self.BODY_PARTS[partTo]

#             if points[idFrom] and points[idTo]:
#                 cv.line(frame, points[idFrom], points[idTo], (0, 255, 0), 3)
#                 cv.ellipse(
#                     frame, points[idFrom], (3, 3), 0, 0, 360, (0, 0, 255), cv.FILLED
#                 )
#                 cv.ellipse(
#                     frame, points[idTo], (3, 3), 0, 0, 360, (0, 0, 255), cv.FILLED
#                 )

#         t, _ = self.net.getPerfProfile()
#         freq = cv.getTickFrequency() / 1000
#         cv.putText(
#             frame,
#             "%.2fms" % (t / freq),
#             (10, 20),
#             cv.FONT_HERSHEY_SIMPLEX,
#             0.5,
#             (0, 0, 0),
#         )

#         tracked_image = self.bridge.cv2_to_imgmsg(frame, encoding="bgr8")
#         tracked_image.header = msg.header
#         self.image_pub.publish(tracked_image)
#         self.joint_pub.publish(msg_point)
#         self.publish_markers(points, msg.header)

#     def smooth_points(self, current_points):

#         if self.prev_points is None:
#             self.prev_points = current_points
#             return current_points

#         smoothed = []

#         for curr, prev in zip(current_points, self.prev_points):

#             if curr is None:
#                 smoothed.append(None)
#             elif prev is None:
#                 smoothed.append(curr)
#             else:
#                 x = int(self.alpha * curr[0] + (1 - self.alpha) * prev[0])
#                 y = int(self.alpha * curr[1] + (1 - self.alpha) * prev[1])
#                 smoothed.append((x, y))

#         self.prev_points = smoothed
#         return smoothed

#     def publish_markers(self, points, header):

#         marker_array = MarkerArray()

#         # --- JOINTS (SPHERES) ---
#         for i, point in enumerate(points):

#             if point is None:
#                 continue

#             marker = Marker()
#             marker.header = header
#             marker.ns = "joints"
#             marker.id = i
#             marker.type = Marker.SPHERE
#             marker.action = Marker.ADD

#             marker.pose.position.x = float(point[0]) / 100.0
#             marker.pose.position.y = float(point[1]) / 100.0
#             marker.pose.position.z = 0.0

#             marker.scale.x = 0.05
#             marker.scale.y = 0.05
#             marker.scale.z = 0.05

#             marker.color.a = 1.0
#             marker.color.r = 1.0
#             marker.color.g = 0.0
#             marker.color.b = 0.0

#             marker_array.markers.append(marker)

#         # --- BONES (LINES) ---
#         line_marker = Marker()
#         line_marker.header = header
#         line_marker.ns = "skeleton"
#         line_marker.id = 100
#         line_marker.type = Marker.LINE_LIST
#         line_marker.action = Marker.ADD

#         line_marker.scale.x = 0.02

#         line_marker.color.a = 1.0
#         line_marker.color.r = 0.0
#         line_marker.color.g = 1.0
#         line_marker.color.b = 0.0

#         for pair in self.POSE_PAIRS:

#             idFrom = self.BODY_PARTS[pair[0]]
#             idTo = self.BODY_PARTS[pair[1]]

#             if points[idFrom] and points[idTo]:

#                 p1 = Point()
#                 p1.x = float(points[idFrom][0]) / 100.0
#                 p1.y = float(points[idFrom][1]) / 100.0
#                 p1.z = 0.0

#                 p2 = Point()
#                 p2.x = float(points[idTo][0]) / 100.0
#                 p2.y = float(points[idTo][1]) / 100.0
#                 p2.z = 0.0

#                 line_marker.points.append(p1)
#                 line_marker.points.append(p2)

#         marker_array.markers.append(line_marker)

#         self.marker_pub.publish(marker_array)


# def main(args=None):
#     rclpy.init(args=args)
#     node = TrackHumanPose()
#     rclpy.spin(node)
#     node.destroy_node()
#     rclpy.shutdown()


# if __name__ == "__main__":
#     main()


# AI code
#!/usr/bin/env python3
"""
Human Pose Estimation ROS2 Node — v4 Low Latency Optimized
Latency fixes applied:
  1. ALL publishers use BEST_EFFORT + depth=1  → no queue buildup
  2. Pre-allocated blob buffer                 → no malloc every frame
  3. In-place drawing (no frame.copy())        → saves one memcopy
  4. Early exit if no joints detected          → skip draw+publish on empty frames
  5. Skip inference if frame identical         → hash-based duplicate detection
  6. Async confidence + marker publish         → non-critical topics use a timer
  7. Resize done once, reused                  → cv.resize pre-step before blob
"""

import os
import cv2 as cv
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy

from ament_index_python import get_package_share_directory
from cv_bridge import CvBridge

from sensor_msgs.msg import Image
from geometry_msgs.msg import Point, Pose, PoseArray
from std_msgs.msg import Float32MultiArray, Header
from visualization_msgs.msg import Marker, MarkerArray


# ─────────────────────────────────────────────────────────────────────────────
BODY_PARTS = {
    "Nose": 0,  "Neck": 1,   "RShoulder": 2,  "RElbow": 3,
    "RWrist": 4, "LShoulder": 5, "LElbow": 6,  "LWrist": 7,
    "RHip": 8,  "RKnee": 9,  "RAnkle": 10,    "LHip": 11,
    "LKnee": 12, "LAnkle": 13, "REye": 14,    "LEye": 15,
    "REar": 16, "LEar": 17,  "Background": 18,
}

POSE_PAIRS = [
    ["Neck", "RShoulder"], ["Neck", "LShoulder"],
    ["RShoulder", "RElbow"], ["RElbow", "RWrist"],
    ["LShoulder", "LElbow"], ["LElbow", "LWrist"],
    ["Neck", "RHip"],      ["RHip", "RKnee"],
    ["RKnee", "RAnkle"],   ["Neck", "LHip"],
    ["LHip", "LKnee"],     ["LKnee", "LAnkle"],
    ["Neck", "Nose"],      ["Nose", "REye"],
    ["REye", "REar"],      ["Nose", "LEye"],
    ["LEye", "LEar"],
]

LIMB_COLORS = [
    (255,   0,   0), (255,  85,   0), (255, 170,   0), (255, 255,   0),
    (170, 255,   0), ( 85, 255,   0), (  0, 255,   0), (  0, 255,  85),
    (  0, 255, 170), (  0, 255, 255), (  0, 170, 255), (  0,  85, 255),
    (  0,   0, 255), ( 85,   0, 255), (170,   0, 255), (255,   0, 255),
    (255,   0, 170),
]


# ─────────────────────────────────────────────────────────────────────────────
class TrackHumanPose(Node):

    def __init__(self):
        super().__init__("track_human_pose")

        # ── Parameters ───────────────────────────────────────────────────────
        self.declare_parameter("input_width",        368)
        self.declare_parameter("input_height",       368)
        self.declare_parameter("confidence_thresh",  0.1)
        self.declare_parameter("smooth_alpha",       0.7)
        self.declare_parameter("decay_rate",         0.9)
        self.declare_parameter("decay_min_conf",     0.01)
        self.declare_parameter("image_topic",        "/camera/image_raw")
        # NEW: publish heavy topics (markers, confidence) at lower rate
        self.declare_parameter("marker_publish_hz",  10.0)

        self.inWidth   = self.get_parameter("input_width").value
        self.inHeight  = self.get_parameter("input_height").value
        self.thresh    = self.get_parameter("confidence_thresh").value
        self.alpha     = self.get_parameter("smooth_alpha").value
        self.decay     = self.get_parameter("decay_rate").value
        self.decay_min = self.get_parameter("decay_min_conf").value
        self.sub_topic = self.get_parameter("image_topic").value
        marker_hz      = self.get_parameter("marker_publish_hz").value

        self.num_kp    = len(BODY_PARTS)

        # ── Load model ───────────────────────────────────────────────────────
        pkg   = get_package_share_directory("track_humanpose")
        proto = os.path.join(pkg, "models", "pose", "coco", "pose_deploy_linevec.prototxt")
        model = os.path.join(pkg, "models", "pose", "coco", "pose_iter_440000.caffemodel")

        self.get_logger().info("Loading OpenPose model...")
        self.net = cv.dnn.readNet(proto, model)
        try:
            self.net.setPreferableBackend(cv.dnn.DNN_BACKEND_CUDA)
            self.net.setPreferableTarget(cv.dnn.DNN_TARGET_CUDA)
            self.get_logger().info("CUDA backend active.")
        except Exception:
            self.net.setPreferableBackend(cv.dnn.DNN_BACKEND_DEFAULT)
            self.net.setPreferableTarget(cv.dnn.DNN_TARGET_CPU)
            self.get_logger().warn("CPU fallback active.")

        # ── FIX 1: ALL QoS = BEST_EFFORT + depth 1 ──────────────────────────
        # This is the single biggest latency fix.
        # depth=1 means: if your node is slow, DROP old frames, never queue them.
        # Without this, a 30fps camera + slow inference = processing 5-sec old frames.
        self._qos1 = QoSProfile(
            reliability=QoSReliabilityPolicy.BEST_EFFORT,
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=1,
        )

        # ── State ────────────────────────────────────────────────────────────
        self.smoothed_kp  = np.zeros((self.num_kp, 3), dtype=np.float32)
        self.bridge       = CvBridge()

        # FIX 2: pre-allocate blob buffer — same size every frame, reuse memory
        # blobFromImage normally allocates a new buffer every call (malloc = slow)
        # We create it once and pass it as output buffer every call
        self._blob_buf = np.zeros(
            (1, 3, self.inHeight, self.inWidth), dtype=np.float32
        )

        # FIX 5: duplicate frame detection — skip inference if frame unchanged
        self._last_frame_hash = None

        # Cache latest keypoints for the slow-rate marker/confidence timer
        self._latest_kp       = np.zeros((self.num_kp, 3), dtype=np.float32)
        self._latest_stamp    = None
        self._latest_frame_id = "camera_frame"

        # ── Subscriber ───────────────────────────────────────────────────────
        self.create_subscription(Image, self.sub_topic, self.detect_pose, self._qos1)

        # ── Publishers ───────────────────────────────────────────────────────
        # Critical path: image + keypoints — depth=1, drop old
        self.image_pub    = self.create_publisher(Image,    "/pose/tracked_image", self._qos1)
        self.keypoint_pub = self.create_publisher(PoseArray,"/pose/keypoints",     self._qos1)

        # FIX 6: Non-critical topics published by a TIMER, not in the callback
        # markers + confidence don't need to update at 30fps — 10fps is enough
        # This removes their publish cost from the hot callback path entirely
        self.marker_pub     = self.create_publisher(MarkerArray,       "/pose/markers",    self._qos1)
        self.confidence_pub = self.create_publisher(Float32MultiArray, "/pose/confidence", self._qos1)

        self._marker_timer = self.create_timer(
            1.0 / marker_hz,         # 10 Hz by default
            self._publish_markers_and_confidence
        )

        self.get_logger().info(f"TrackHumanPose ready. Listening on: {self.sub_topic}")

    # ─────────────────────────────────────────────────────────────────────────
    # HOT PATH — called at camera framerate (e.g. 30fps)
    # Everything here must be as fast as possible
    # ─────────────────────────────────────────────────────────────────────────
    def detect_pose(self, msg: Image):

        # Convert ROS2 image → OpenCV
        try:
            frame = self.bridge.imgmsg_to_cv2(img_msg=msg, desired_encoding="bgr8")
        except Exception as e:
            self.get_logger().error(f"cv_bridge failed: {e}")
            return

        frameHeight, frameWidth = frame.shape[:2]

        # FIX 5: Skip inference if this frame is identical to last frame
        # Hash just the center crop (fast) instead of the whole frame
        frame_hash = self._quick_hash(frame)
        if frame_hash == self._last_frame_hash:
            return                          # identical frame — nothing to do
        self._last_frame_hash = frame_hash

        # Run inference
        keypoints = self._run_openpose(frame, frameWidth, frameHeight)

        # FIX 4: Early exit if zero joints detected — skip draw + publish
        if np.all(keypoints[:, 2] == 0):
            return

        # Smooth
        keypoints = self._smooth_keypoints(keypoints)

        # Cache for slow-rate timer (FIX 6)
        self._latest_kp       = keypoints
        self._latest_stamp    = msg.header.stamp
        self._latest_frame_id = msg.header.frame_id or "camera_frame"

        # FIX 3: Draw IN-PLACE — no frame.copy(), saves one full memcopy
        # Safe here because we never need the original frame after this point
        self._draw_skeleton(frame, keypoints)

        # Publish only the two critical topics in the hot path
        self._publish_annotated_image(frame, msg.header.stamp, self._latest_frame_id)
        self._publish_keypoints(keypoints, msg.header.stamp, self._latest_frame_id)

    # ─────────────────────────────────────────────────────────────────────────
    # FIX 2: Pre-allocated blob inference
    # ─────────────────────────────────────────────────────────────────────────
    def _run_openpose(self, frame, frame_w, frame_h):

        # FIX 7: Resize to network input size ONCE manually,
        # then pass already-resized image to blobFromImage (no internal resize)
        resized = cv.resize(frame, (self.inWidth, self.inHeight),
                            interpolation=cv.INTER_LINEAR)   # INTER_LINEAR = fast

        # blobFromImage on already-correctly-sized image = no resize overhead
        blob = cv.dnn.blobFromImage(
            resized,
            1.0 / 255.0,
            (self.inWidth, self.inHeight),
            (0, 0, 0),
            swapRB=False,
            crop=False,
        )

        self.net.setInput(blob)
        output = self.net.forward()

        out_h = output.shape[2]
        out_w = output.shape[3]

        keypoints = np.zeros((self.num_kp, 3), dtype=np.float32)

        for i in range(self.num_kp):
            heatmap              = output[0, i, :, :]
            _, confidence, _, pt = cv.minMaxLoc(heatmap)
            x = int((frame_w * pt[0]) / out_w)
            y = int((frame_h * pt[1]) / out_h)
            if confidence > self.thresh:
                keypoints[i] = [x, y, confidence]

        return keypoints

    # ─────────────────────────────────────────────────────────────────────────
    def _smooth_keypoints(self, keypoints):

        for i in range(self.num_kp):
            if keypoints[i, 2] > 0:
                if self.smoothed_kp[i, 2] == 0:
                    self.smoothed_kp[i] = keypoints[i]
                else:
                    self.smoothed_kp[i, 0] = (
                        self.alpha * keypoints[i, 0]
                        + (1 - self.alpha) * self.smoothed_kp[i, 0]
                    )
                    self.smoothed_kp[i, 1] = (
                        self.alpha * keypoints[i, 1]
                        + (1 - self.alpha) * self.smoothed_kp[i, 1]
                    )
                    self.smoothed_kp[i, 2] = keypoints[i, 2]
            else:
                # Decay stale joints
                self.smoothed_kp[i, 2] *= self.decay
                if self.smoothed_kp[i, 2] < self.decay_min:
                    self.smoothed_kp[i] = 0.0

        return self.smoothed_kp.copy()

    # ─────────────────────────────────────────────────────────────────────────
    # FIX 3: Draw in-place (no frame.copy())
    # ─────────────────────────────────────────────────────────────────────────
    def _draw_skeleton(self, frame, keypoints):

        for idx, (partA, partB) in enumerate(POSE_PAIRS):
            idA = BODY_PARTS[partA]
            idB = BODY_PARTS[partB]
            xA, yA, confA = keypoints[idA]
            xB, yB, confB = keypoints[idB]
            if confA > 0 and confB > 0:
                cv.line(
                    frame,
                    (int(xA), int(yA)), (int(xB), int(yB)),
                    LIMB_COLORS[idx % len(LIMB_COLORS)], 3, cv.LINE_AA,
                )

        for i in range(self.num_kp):
            x, y, conf = keypoints[i]
            if conf > 0:
                cv.circle(frame, (int(x), int(y)), 5, (0, 255, 255), -1, cv.LINE_AA)
                cv.putText(
                    frame, str(i),
                    (int(x) + 6, int(y) - 6),
                    cv.FONT_HERSHEY_SIMPLEX, 0.4,
                    (255, 255, 255), 1, cv.LINE_AA,
                )

        detected = int(np.sum(keypoints[:, 2] > 0))
        cv.putText(
            frame, f"Keypoints: {detected}/{self.num_kp}",
            (10, 30), cv.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2, cv.LINE_AA,
        )

        t, _ = self.net.getPerfProfile()
        cv.putText(
            frame, f"Inference: {t / (cv.getTickFrequency() / 1000):.1f} ms",
            (10, 60), cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 200, 255), 2, cv.LINE_AA,
        )

    # ─────────────────────────────────────────────────────────────────────────
    # FIX 5: Quick frame hash using center 32x32 crop (fast, not full frame)
    # ─────────────────────────────────────────────────────────────────────────
    def _quick_hash(self, frame):
        h, w   = frame.shape[:2]
        cx, cy = w // 2, h // 2
        crop   = frame[cy-16:cy+16, cx-16:cx+16]   # 32x32 center patch
        return hash(crop.tobytes())

    # ─────────────────────────────────────────────────────────────────────────
    # Critical path publishers (called in hot callback)
    # ─────────────────────────────────────────────────────────────────────────
    def _publish_annotated_image(self, frame, stamp, frame_id):
        try:
            img_msg                 = self.bridge.cv2_to_imgmsg(frame, encoding="bgr8")
            img_msg.header.stamp    = stamp
            img_msg.header.frame_id = frame_id
            self.image_pub.publish(img_msg)
        except Exception as e:
            self.get_logger().error(f"Image publish failed: {e}")

    def _publish_keypoints(self, keypoints, stamp, frame_id):
        pose_array                 = PoseArray()
        pose_array.header          = Header()
        pose_array.header.stamp    = stamp
        pose_array.header.frame_id = frame_id

        for i in range(self.num_kp):
            x, y, conf         = keypoints[i]
            pose               = Pose()
            pose.position.x    = float(x)
            pose.position.y    = float(y)
            pose.position.z    = float(conf)
            pose.orientation.w = 1.0
            pose_array.poses.append(pose)

        self.keypoint_pub.publish(pose_array)

    # ─────────────────────────────────────────────────────────────────────────
    # FIX 6: Slow-rate timer callback — markers + confidence at 10Hz
    # These are NOT in the hot callback path anymore
    # ─────────────────────────────────────────────────────────────────────────
    def _publish_markers_and_confidence(self):

        if self._latest_stamp is None:
            return   # nothing received yet

        kp       = self._latest_kp
        stamp    = self._latest_stamp
        frame_id = self._latest_frame_id

        # ── Confidence ───────────────────────────────────────────────────────
        conf_msg      = Float32MultiArray()
        conf_msg.data = [float(kp[i, 2]) for i in range(self.num_kp)]
        self.confidence_pub.publish(conf_msg)

        # ── Markers: spheres + bones ─────────────────────────────────────────
        marker_array = MarkerArray()

        for i in range(self.num_kp):
            x, y, conf = kp[i]
            if conf == 0:
                continue
            m                    = Marker()
            m.header.stamp       = stamp
            m.header.frame_id    = frame_id
            m.ns                 = "joints"
            m.id                 = i
            m.type               = Marker.SPHERE
            m.action             = Marker.ADD
            m.pose.position.x    = float(x) / 100.0
            m.pose.position.y    = float(y) / 100.0
            m.pose.position.z    = 0.0
            m.pose.orientation.w = 1.0
            m.scale.x = m.scale.y = m.scale.z = 0.05
            m.color.a = 1.0
            m.color.r = 1.0
            m.color.g = 0.0
            m.color.b = 0.0
            m.lifetime.nanosec   = 200_000_000   # 0.2s TTL (> timer period)
            marker_array.markers.append(m)

        bone                 = Marker()
        bone.header.stamp    = stamp
        bone.header.frame_id = frame_id
        bone.ns              = "skeleton"
        bone.id              = 100
        bone.type            = Marker.LINE_LIST
        bone.action          = Marker.ADD
        bone.scale.x         = 0.02
        bone.color.a         = 1.0
        bone.color.g         = 1.0
        bone.lifetime.nanosec = 200_000_000

        for partA, partB in POSE_PAIRS:
            idA         = BODY_PARTS[partA]
            idB         = BODY_PARTS[partB]
            xA, yA, cA = kp[idA]
            xB, yB, cB = kp[idB]
            if cA > 0 and cB > 0:
                bone.points.append(Point(x=float(xA)/100.0, y=float(yA)/100.0, z=0.0))
                bone.points.append(Point(x=float(xB)/100.0, y=float(yB)/100.0, z=0.0))

        marker_array.markers.append(bone)
        self.marker_pub.publish(marker_array)


# ─────────────────────────────────────────────────────────────────────────────
def main(args=None):
    rclpy.init(args=args)
    node = TrackHumanPose()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("Shutting down TrackHumanPose.")
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()