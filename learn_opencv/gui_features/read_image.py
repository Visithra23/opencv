# learn how to:

#     Read an image from file (using cv::imread)
#     Display an image in an OpenCV window (using cv::imshow)
#     Write an image to a file (using cv::imwrite)


import cv2 as cv
import sys


def main():

    img = cv.imread("../photos/image.png")

    # img = cv.imread("../photos/image.png", cv.IMREAD_COLOR)
    # img = cv.imread("../photos/image.png", cv.IMREAD_UNCHANGED)
    # img = cv.imread("../photos/image.png", cv.IMREAD_GRAYSCALE)

    if img is None:
        sys.exit("Could not read the image")

    cv.imshow("Display image", img)
    k = cv.waitKey(0)

    if k == ord("q"):
        # cv.imwrite("../photos/image_copy.png", img)
        exit(0)


if __name__ == "__main__":
    main()
