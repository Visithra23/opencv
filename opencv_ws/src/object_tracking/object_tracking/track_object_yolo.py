import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge

import cv2 as cv
from ultralytics import YOLO
import supervision as sv


class YoloTracker(Node):

    def __init__(self):
        super().__init__('yolo_tracker')

        # Subscribe to camera
        self.subscription = self.create_subscription(
            Image,
            '/camera/image_raw',   # change if needed
            self.image_callback,
            10
        )

        self.bridge = CvBridge()

        # Load YOLO model
        self.model = YOLO("yolov8l.pt")

        # Annotators
        self.box_annotator = sv.BoxAnnotator(thickness=2)
        self.label_annotator = sv.LabelAnnotator()

        self.get_logger().info("YOLO Tracker Node Started")

    def image_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        # YOLO tracking
        results = self.model.track(
            frame,
            persist=True,
            tracker="bytetrack.yaml"
        )

        result = results[0]

        detections = sv.Detections.from_ultralytics(result)

        # Filter detections FIRST
        mask = detections.confidence > 0.6
        detections = detections[mask]

        labels = []

        for i in range(len(detections)):
            class_id = detections.class_id[i]
            confidence = detections.confidence[i]

            if detections.tracker_id is not None:
                tracker_id = detections.tracker_id[i]
                label = f"ID:{tracker_id} {self.model.names[int(class_id)]} {confidence:.2f}"
            else:
                label = f"{self.model.names[int(class_id)]} {confidence:.2f}"

            labels.append(label)

        # Draw
        frame = self.box_annotator.annotate(scene=frame, detections=detections)
        frame = self.label_annotator.annotate(
            scene=frame,
            detections=detections,
            labels=labels
        )

        cv.imshow("YOLOv8 Tracking ROS2", frame)
        cv.waitKey(1)



def main(args=None):
    rclpy.init(args=args)
    node = YoloTracker()
    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()
    cv.destroyAllWindows()


if __name__ == '__main__':
    main()
