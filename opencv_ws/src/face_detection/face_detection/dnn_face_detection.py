import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from visualization_msgs.msg import Marker, MarkerArray
from cv_bridge import CvBridge
import cv2 as cv
import numpy as np
from ament_index_python.packages import get_package_share_directory
import os
from geometry_msgs.msg import Point


class FaceDetectionNode(Node):

    def __init__(self):
        super().__init__("face_detection_node")

        self.bridge = CvBridge()

        # Subscriber
        self.sub = self.create_subscription(
            Image, "/camera/image_raw", self.image_callback, 10
        )

        # Publishers
        self.img_pub = self.create_publisher(Image, "/face_annotated", 10)
        self.marker_pub = self.create_publisher(MarkerArray, "/face_markers", 10)

        # Load DNN model
        pkg_path = get_package_share_directory("face_detection")

        model_path = os.path.join(pkg_path, "models")

        self.net = cv.dnn.readNetFromCaffe(
            os.path.join(model_path, "deploy.prototxt"),
            os.path.join(model_path, "res10_300x300_ssd_iter_140000.caffemodel"),
        )

    def image_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
        h, w = frame.shape[:2]

        # Prepare blob (important for speed)
        blob = cv.dnn.blobFromImage(frame, 1.0, (300, 300), (104.0, 177.0, 123.0))

        self.net.setInput(blob)
        detections = self.net.forward()

        marker_array = MarkerArray()
        marker_id = 0

        for i in range(detections.shape[2]):
            confidence = detections[0, 0, i, 2]

            if confidence > 0.6:
                box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
                (x1, y1, x2, y2) = box.astype("int")

                # Draw rectangle
                cv.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

                # Create marker
                marker = Marker()
                marker.header.frame_id = "camera_link"   # IMPORTANT FIX
                marker.header.stamp = self.get_clock().now().to_msg()
                marker.ns = "faces"
                marker.id = marker_id
                marker.type = Marker.LINE_STRIP
                marker.action = Marker.ADD

                # Convert pixels to simple plane (RViz)
                def px_to_m(px, py):
                    pt = Point()
                    pt.x = float(px) / 100.0
                    pt.y = float(py) / 100.0
                    pt.z = 0.0
                    return pt

                marker.points = [
                    px_to_m(x1, y1),
                    px_to_m(x2, y1),
                    px_to_m(x2, y2),
                    px_to_m(x1, y2),
                    px_to_m(x1, y1),
                ]

                marker.scale.x = 0.02

                marker.color.r = 0.0
                marker.color.g = 1.0
                marker.color.b = 0.0
                marker.color.a = 1.0

                marker.pose.orientation.w = 1.0

                marker_array.markers.append(marker)
                marker_id += 1


        # Publish annotated image
        img_msg = self.bridge.cv2_to_imgmsg(frame, encoding="bgr8")
        self.img_pub.publish(img_msg)

        # Publish markers
        self.marker_pub.publish(marker_array)


def main(args=None):
    rclpy.init(args=args)
    node = FaceDetectionNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
