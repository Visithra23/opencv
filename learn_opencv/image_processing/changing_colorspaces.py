# you will learn how to convert images from one color-space to another, like BGR <-> Gray, BGR <-> HSV, etc.
# In addition to that, we will create an application to extract a colored object in a video
# You will learn the following functions: cv.cvtColor(), cv.inRange(), etc.

import cv2 as cv
import numpy as np


def main():
    # flags = [i for i in dir(cv) if i.startswith('COLOR_')]
    # print(flags)

    cap = cv.VideoCapture(0)

    while 1:
        _, frame = cap.read()

        hsv = cv.cvtColor(frame, cv.COLOR_BGR2HSV)

        lower_blue = np.array([110, 50, 50])
        upper_blue = np.array([130, 255, 255])

        mask = cv.inRange(hsv, lower_blue, upper_blue)

        res = cv.bitwise_and(frame, frame, mask=mask)

        cv.imshow("frame", frame)
        cv.imshow("mask", mask)
        cv.imshow("res", res)
        # cv.imshow('hsv', hsv)

        k = cv.waitKey(5) & 0xFF

        if k == ord("q"):
            break

    cap.release()
    cv.destroyAllWindows()


if __name__ == "__main__":
    main()
