# for single line

# import rclpy
# from rclpy.node import Node

# import cv2 as cv
# from cv_bridge import CvBridge
# import numpy as np

# from sensor_msgs.msg import Image
# from geometry_msgs.msg import Twist

# LINEAR_SPEED = 0.2
# KP = 1.5 / 100


# class LineFollowing(Node):

#     def __init__(self):
#         super().__init__("Line_Following")

#         self.lost_counter = 0
#         self.LOST_THRESHOLD = 20   # number of frames


#         self.subscription = self.create_subscription(
#             Image,
#             '/camera/image_raw',
#             self.listener_callback,
#             10
#         )

#         self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)

#         self.bridge = CvBridge()
#         self.get_logger().info("Line Following Started...")

#     def listener_callback(self, data):

#         current_frame = self.bridge.imgmsg_to_cv2(data, desired_encoding='bgr8')

#         height, width, _ = current_frame.shape

#         #  Convert to HSV
#         hsv_image = cv.cvtColor(current_frame, cv.COLOR_BGR2HSV)

#         #  ROI (focus only bottom part)
#         roi = hsv_image[int(height * 0.6):height, 0:width]

#         #  Reduce noise
#         roi = cv.GaussianBlur(roi, (5, 5), 0)

#         #  Green range (you can tune)
#         lower_green = np.array([55, 40, 40])
#         upper_green = np.array([90, 255, 255])

#         #  Mask
#         green_mask = cv.inRange(roi, lower_green, upper_green)

#         #  Find line
#         line = self.get_contour_data(green_mask)

#         cmd = Twist()

#         if line is not None:
#             x = line['x']
#             y = line['y'] + int(height * 0.6)  # adjust ROI

#             error = x - (width // 2)

#             cmd.linear.x = LINEAR_SPEED
#             cmd.angular.z = float(error) * -KP

#             #  Draw center point
#             cv.circle(current_frame, (x, y), 5, (0, 0, 255), 7)

#         else:
#             #  If no line detected → stop or search
#             cmd.linear.x = 0.0
#             cmd.angular.z = 0.0   # small rotation to search

#         self.publisher.publish(cmd)

#         #  Show images
#         cv.imshow("Original", current_frame)
#         cv.imshow("Mask", green_mask)
#         cv.waitKey(1)

#     def get_contour_data(self, mask):

#         MIN_AREA_TRACK = 50

#         contours, _ = cv.findContours(mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_NONE)

#         if len(contours) == 0:
#             return None

#         #  Select largest contour
#         largest = max(contours, key=cv.contourArea)

#         if cv.contourArea(largest) > MIN_AREA_TRACK:
#             M = cv.moments(largest)

#             return {
#                 'x': int(M['m10'] / M['m00']),
#                 'y': int(M['m01'] / M['m00'])
#             }

#         return None


# def main(args=None):
#     rclpy.init(args=args)
#     node = LineFollowing()
#     rclpy.spin(node)
#     node.destroy_node()
#     rclpy.shutdown()


# if __name__ == "__main__":
#     main()


# for double line & single line
import rclpy
from rclpy.node import Node

import cv2 as cv
from cv_bridge import CvBridge
import numpy as np

from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist

LINEAR_SPEED = 0.2
KP = 0.6 / 100


class LineFollowing(Node):

    def __init__(self):
        super().__init__("Line_Following")

        self.subscription = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.listener_callback,
            10
        )

        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)

        self.bridge = CvBridge()

        #  line lost handling
        self.lost_counter = 0
        self.LOST_THRESHOLD = 20

        self.get_logger().info("Line Following Started...")

    def listener_callback(self, data):

        frame = self.bridge.imgmsg_to_cv2(data, desired_encoding='bgr8')
        height, width, _ = frame.shape

        #  HSV
        hsv = cv.cvtColor(frame, cv.COLOR_BGR2HSV)

        #  ROI (bottom area only)
        roi = hsv[int(height * 0.6):height, 0:width]
        roi = cv.GaussianBlur(roi, (5, 5), 0)

        #  Green range
        lower_green = np.array([55, 40, 40])
        upper_green = np.array([90, 255, 255])

        mask = cv.inRange(roi, lower_green, upper_green)

        cmd = Twist()

        #  Try two-line detection first
        lines = self.get_two_lines(mask)

        if lines is not None:
            self.lost_counter = 0

            (x1, y1), (x2, y2) = lines

            # center between lines
            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2 + int(height * 0.6)

            error = center_x - (width // 2)

            cmd.linear.x = LINEAR_SPEED
            cmd.angular.z = float(error) * -KP

            # draw lines
            cv.circle(frame, (x1, y1 + int(height * 0.6)), 5, (255, 0, 0), 5)
            cv.circle(frame, (x2, y2 + int(height * 0.6)), 5, (0, 255, 0), 5)
            cv.circle(frame, (center_x, center_y), 5, (0, 0, 255), 7)

        else:
            #  fallback to single line
            line = self.get_single_line(mask)

            if line is not None:
                self.lost_counter = 0

                x = line['x']
                y = line['y'] + int(height * 0.6)

                error = x - (width // 2)

                cmd.linear.x = LINEAR_SPEED
                cmd.angular.z = float(error) * -KP

                cv.circle(frame, (x, y), 5, (0, 0, 255), 7)

            else:
                #  search then stop
                self.lost_counter += 1

                if self.lost_counter < self.LOST_THRESHOLD:
                    cmd.linear.x = 0.0
                    cmd.angular.z = 0.2
                else:
                    cmd.linear.x = 0.0
                    cmd.angular.z = 0.0

        self.publisher.publish(cmd)

        # display
        cv.imshow("Frame", frame)
        cv.imshow("Mask", mask)
        cv.waitKey(1)

    #  TWO LINE DETECTION
    def get_two_lines(self, mask):

        MIN_AREA = 50

        contours, _ = cv.findContours(mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_NONE)

        if len(contours) < 2:
            return None

        contours = sorted(contours, key=cv.contourArea, reverse=True)

        lines = []

        for cnt in contours[:2]:
            if cv.contourArea(cnt) > MIN_AREA:
                M = cv.moments(cnt)
                x = int(M['m10'] / M['m00'])
                y = int(M['m01'] / M['m00'])
                lines.append((x, y))

        if len(lines) == 2:
            return lines

        return None

    #  SINGLE LINE
    def get_single_line(self, mask):

        MIN_AREA = 50

        contours, _ = cv.findContours(mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_NONE)

        if len(contours) == 0:
            return None

        largest = max(contours, key=cv.contourArea)

        if cv.contourArea(largest) > MIN_AREA:
            M = cv.moments(largest)
            return {
                'x': int(M['m10'] / M['m00']),
                'y': int(M['m01'] / M['m00'])
            }

        return None


def main(args=None):
    rclpy.init(args=args)
    node = LineFollowing()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
