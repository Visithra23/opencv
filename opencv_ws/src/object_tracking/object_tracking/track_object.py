# import rclpy
# from rclpy.node import Node

# from sensor_msgs.msg import Image
# from geometry_msgs.msg import Twist
# from std_msgs.msg import String

# from cv_bridge import CvBridge
# import cv2
# from random import randint


# class ObjectFollower(Node):

#     def __init__(self):
#         super().__init__('object_follower')

#         # Subscriber
#         self.subscription = self.create_subscription(
#             Image,
#             '/camera/image_raw',
#             self.image_callback,
#             10
#         )

#         self.publisher = self.create_publisher(
#             String,
#             '/tracked_objects',
#             10
#         )

#         self.bridge = CvBridge()

#         self.multi_tracker = cv2.legacy.MultiTracker_create()
#         self.tracking_initialized = False
#         self.object_id = 0
#         self.ids = []

#         self.bbox_list = []
#         self.colors = []

#         self.first_frame = None

#         self.get_logger().info("Object Tracking node started")

#     def init_tracker(self, frame):


#         print("Draw bounding boxes and press ENTER. Press 'q' when done.\n")

#         while True:
#             cv2.imshow("MultiTracker", frame)
#             bbox = cv2.selectROI("MultiTracker", frame, False)
#             self.bbox_list.append(bbox)

#             if bbox == (0, 0, 0, 0):
#                 break

#             tracker = cv2.legacy.TrackerCSRT_create()
#             self.multi_tracker.add(tracker, frame, bbox)

#             color = (randint(0, 255), randint(0, 255), randint(0, 255))
#             self.colors.append(color)

#             print("Press 'q' to start tracking or any key to add more boxes")

#             key = cv2.waitKey(0) & 0xFF
#             if key == ord("q"):
#                 break

#         cv2.destroyWindow("MultiTracker")

#         self.tracking_initialized = True
#         print("Tracking started...\n")


#     def image_callback(self, msg):
#         frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

#         if self.first_frame is None:
#             self.first_frame = frame.copy()
#             self.init_tracker(self.first_frame)
#             return

#         if not self.tracking_initialized:
#             return
    
#         success, boxes = self.multi_tracker.update(frame)

#         for i, box in enumerate(boxes):
#             x, y, w, h = [int(v) for v in box]

#             if success:
#                 cv2.rectangle(frame, (x, y), (x + w, y + h), self.colors[i], 2)
#                 cv2.putText(
#                     frame,
#                     f"ID {i}",
#                     (x, y - 10),
#                     cv2.FONT_HERSHEY_SIMPLEX,
#                     0.6,
#                     self.colors[i],
#                     2,
#                 )

#         # Show frame
#         cv2.imshow("Tracking", frame)
#         cv2.waitKey(1)



# def main(args=None):
#     rclpy.init(args=args)
#     node = ObjectFollower()
#     rclpy.spin(node)
#     node.destroy_node()
#     rclpy.shutdown()


# if __name__ == '__main__':
#     main()




import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge

import cv2 as cv
from ultralytics import YOLO


class YoloTracker(Node):

    def __init__(self):
        super().__init__("yolo_tracker")

        self.bridge = CvBridge()

        self.subscription = self.create_subscription(
            Image,
            "/camera/image_raw",
            self.image_callback,
            10
        )

        # Load YOLO model
        self.model = YOLO("yolov8n.pt")

        self.get_logger().info("YOLO ByteTrack Node Started")

    def image_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        #  YOLO tracking with ByteTrack
        results = self.model.track(
            frame,
            persist=True,          # IMPORTANT for stable IDs
            tracker="bytetrack.yaml"
        )

        result = results[0]

        if result.boxes is None:
            cv.imshow("YOLOv8 Tracking", frame)
            cv.waitKey(1)
            return

        boxes = result.boxes

        for i in range(len(boxes)):
            x1, y1, x2, y2 = map(int, boxes.xyxy[i])

            confidence = float(boxes.conf[i])
            class_id = int(boxes.cls[i])

            # Skip low confidence
            if confidence < 0.6:
                continue

            # Get class name
            class_name = self.model.names[class_id]

            # Get tracking ID
            if boxes.id is not None:
                track_id = int(boxes.id[i])
                label = f"ID:{track_id} {class_name} {confidence:.2f}"
            else:
                label = f"{class_name} {confidence:.2f}"

            # Draw bounding box
            cv.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

            # Draw label
            cv.putText(
                frame,
                label,
                (x1, y1 - 10),
                cv.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

        # Show output
        cv.imshow("YOLOv8 Tracking ROS2", frame)
        cv.waitKey(1)


def main(args=None):
    rclpy.init(args=args)
    node = YoloTracker()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
