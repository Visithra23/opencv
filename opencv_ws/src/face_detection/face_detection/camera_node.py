import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
import cv2 as cv
from cv_bridge import CvBridge


class CameraNode(Node):

    def __init__(self):
        super().__init__("camera_node")

        self.image_pub = self.create_publisher(Image, "/camera/image_raw", 10)

        self.cap = cv.VideoCapture(0)

        if not self.cap.isOpened():
            self.get_logger().warn("Could not open camera.")
            return

        self.bridge = CvBridge()

        self.timer = self.create_timer(0.01, self.timer_callback)

        self.get_logger().info("Camera node started..")

    def timer_callback(self):

        ret, frame = self.cap.read()

        if not ret:
            self.get_logger().warn("Could not read frame.")
            return

        ros_image = self.bridge.cv2_to_imgmsg(frame, encoding="bgr8")

        self.image_pub.publish(ros_image)

    def destroy_node(self):
        self.cap.release()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = CameraNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("Shutting down PoseEstimationNode.")
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
