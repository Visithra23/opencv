import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
import cv2
from ultralytics import YOLO


class HumanFollower(Node):

    def __init__(self):
        super().__init__('human_follower')

        # Subscriber (camera)
        self.subscription = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.image_callback,
            10
        )

        # Publisher (robot movement)
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)

        self.bridge = CvBridge()

        # Load YOLOv8 model
        self.model = YOLO("yolov8n.pt")

        # Tracking target ID
        self.target_id = None

        self.get_logger().info("Human follower node started")

    def image_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        h, w, _ = frame.shape
        center_x = w // 2

        # Run tracking
        results = self.model.track(frame, persist=True)

        twist = Twist()

        if results[0].boxes is not None:
            boxes = results[0].boxes

            for box in boxes:
                cls = int(box.cls[0])
                track_id = int(box.id[0]) if box.id is not None else -1

                # Detect only PERSON (class 0)
                if cls == 0:

                    # Lock first detected person
                    if self.target_id is None:
                        self.target_id = track_id

                    if track_id == self.target_id:

                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        person_center = (x1 + x2) // 2
                        area = (x2 - x1) * (y2 - y1)

                        # Draw
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)
                        cv2.circle(frame, (person_center, h//2), 5, (0,0,255), -1)

                        error_x = person_center - center_x

                        # --- CONTROL LOGIC ---

                        # Angular (turn)
                        twist.angular.z = -0.002 * error_x

                        # Linear (distance control using bbox area)
                        if area < 80000:
                            twist.linear.x = 0.2
                        elif area > 150000:
                            twist.linear.x = -0.1
                        else:
                            twist.linear.x = 0.0

                        break

        # Publish movement
        self.cmd_pub.publish(twist)

        # Display
        cv2.imshow("Human Following", frame)
        cv2.waitKey(1)


def main(args=None):
    rclpy.init(args=args)
    node = HumanFollower()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
