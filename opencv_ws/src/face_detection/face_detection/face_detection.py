import os
import cv2 as cv
import rclpy
from ament_index_python import get_package_share_directory
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Point
from visualization_msgs.msg import Marker


class FaceDetection(Node):
    def __init__(self):
        super().__init__("face_detection")

        # Subscriber — receives frames from camera_node
        self.create_subscription(Image, "/camera/image_raw", self.detect_face, 10)

        # Publishers
        self.image_pub = self.create_publisher(Image, "/annotated_image", 10)
        self.marker_pub = self.create_publisher(Marker, "/face_marker", 10)

        # Load Haar Cascade XML from the package share directory
        pkg_path = get_package_share_directory("face_detection")
        cascade_file = os.path.join(pkg_path, "haarcascade_frontalface_default.xml")

        if not os.path.exists(cascade_file):
            self.get_logger().error(f"Cascade XML not found: {cascade_file}")
            raise FileNotFoundError(cascade_file)

        self.face_cascade = cv.CascadeClassifier(cascade_file)
        if self.face_cascade.empty():
            self.get_logger().error("Failed to load cascade classifier.")
            raise RuntimeError("Empty cascade classifier.")

        self.bridge = CvBridge()
        self.get_logger().info(
            f"FaceDetection node started."
        )

    def detect_face(self, msg):
        # Convert ROS Image -> OpenCV BGR frame
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")

        # Grayscale + histogram equalisation for better detection
        gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
        gray = cv.equalizeHist(gray)

        # Run Haar Cascade face detector
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30),
            flags=cv.CASCADE_SCALE_IMAGE,
        )

        for i, (x, y, w, h) in enumerate(faces):
            # Draw green bounding box
            cv.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

            # Face label
            cv.putText(
                frame,
                f"Face {i + 1}",
                (x, y - 8),
                cv.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2,
                cv.LINE_AA,
            )

            # Normalise pixel bbox corners -> metres, centred at origin
            img_w, img_h = frame.shape[1], frame.shape[0]

            def px_to_m(px, py):
                """Convert image pixel (px, py) to RViz XY metres."""
                pt = Point()
                pt.x = (px - img_w / 2.0) / img_w * 2.0  # ±1 m
                pt.y = -(py - img_h / 2.0) / img_h * 2.0  # flip Y
                pt.z = 1.0  # 1 m above ground
                return pt

            # Build LINE_STRIP bounding box (5 pts = closed rectangle)
            marker = Marker()
            marker.header.frame_id = "map"
            marker.header.stamp = self.get_clock().now().to_msg()
            marker.ns = "faces"
            marker.id = i
            marker.type = Marker.LINE_STRIP
            marker.action = Marker.ADD

            # 4 corners + closing point (top-left repeated)
            marker.points = [
                px_to_m(x, y),  # top-left
                px_to_m(x + w, y),  # top-right
                px_to_m(x + w, y + h),  # bottom-right
                px_to_m(x, y + h),  # bottom-left
                px_to_m(x, y),  # close the loop
            ]

            marker.pose.orientation.w = 1.0  # identity rotation (required)
            marker.scale.x = 0.02  # line width in metres

            marker.color.r = 0.0
            marker.color.g = 1.0
            marker.color.b = 0.0
            marker.color.a = 1.0

            marker.lifetime.nanosec = 500_000_000  # auto-expire after 0.5 s

            self.marker_pub.publish(marker)

        # Publish annotated image (keep original header)
        annotated_img = self.bridge.cv2_to_imgmsg(frame, encoding="bgr8")
        annotated_img.header = msg.header
        self.image_pub.publish(annotated_img)


def main(args=None):
    rclpy.init(args=args)
    node = FaceDetection()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down FaceDetectionNode.')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
