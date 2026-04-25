# Learn to capture video from a camera and display it.
# Learn to read video, display video.


import cv2 as cv
from ament_index_python import get_package_share_directory
import os


def main():

    # capture video and display
    # cap = cv.VideoCapture(0)

    # Playing video from file
    vid_pkg = get_package_share_directory("gui_features")
    vid_file = os.path.join(vid_pkg, "photos", "autonomous_navigation.webm")
    cap = cv.VideoCapture(vid_file)

    if not cap.isOpened():
        print("cannot open camera")
        exit()

    while True:
        ret, frame = cap.read()

        if not ret:
            print("Cannot receiving frame. exit..")
            break

        gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)

        cv.imshow("frame", gray)

        if cv.waitKey(1) == ord("k"):
            break

    cap.release()
    cv.destroyAllWindows()


if __name__ == "__main__":
    main()
