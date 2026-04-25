from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import TimerAction


def generate_launch_description():
    return LaunchDescription(
        [
            # Node(
            #     package="face_detection", executable="camera_node", name="camera_node"
            # ),
            Node(
                package="usb_cam",
                executable="usb_cam_node_exe",
                name="usb_cam",
                output="screen",
                parameters=[
                    {
                        "video_device": "/dev/video0",
                        "image_width": 640,
                        "image_height": 480,
                        "pixel_format": "yuyv",
                        "camera_frame_id": "camera_frame",
                        "io_method": "mmap",
                        "framerate": 30.0,
                    }
                ],
                remappings=[
                    ("/image_raw", "/camera/image_raw"),
                ],
            ),
            Node(
                package="face_detection",
                executable="detect_face_dnn",
                name="detect_face_dnn",
            ),
            Node(
                package="rviz2",
                executable="rviz2",
                name="rviz2",
            ),
        ]
    )
