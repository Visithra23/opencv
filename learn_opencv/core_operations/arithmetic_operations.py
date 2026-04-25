# Learn several arithmetic operations on images, like addition, subtraction, bitwise operations, and etc.
# Learn these functions: cv.add(), cv.addWeighted(), etc.

import numpy as np
import cv2 as cv


def main():

    # Image addition
    # x = np.uint8([250])
    # y = np.uint8([10])
    # print(cv.add(x, y))
    # print(x + y)

    # image Blending
    # img1 = cv.imread("../photos/vasile.jpg")
    # img2 = cv.imread("../photos/apple.jpg")
    # dst = cv.addWeighted(img1, 0.7, img2, 0.3, 0)
    # cv.imshow("Dst", dst)

    # Bitwise operations
    img1 = cv.imread("../photos/vasile.jpg")
    img2 = cv.imread("../photos/logo.png")

    rows, cols, channels = img2.shape
    roi = img1[0:rows, 0:cols]

    img2gray = cv.cvtColor(img2, cv.COLOR_BGR2GRAY)
    ret, mask = cv.threshold(img2gray, 10, 255, cv.THRESH_BINARY)
    mask_inv = cv.bitwise_not(mask)

    img1_bg = cv.bitwise_and(roi, roi, mask=mask_inv)

    img2_fg = cv.bitwise_and(img2, img2, mask=mask)

    dst = cv.add(img1_bg, img2_fg)
    img1[0:rows, 0:cols] = dst

    cv.imshow("res", img1)

    cv.waitKey()
    cv.destroyAllWindows()


if __name__ == "__main__":
    main()
