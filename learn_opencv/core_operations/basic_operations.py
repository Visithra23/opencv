# Learn to:

#     Access pixel values and modify them
#     Access image properties
#     Set a Region of Interest (ROI)
#     Split and merge images

import cv2 as cv
import numpy as np
from matplotlib import pyplot as plt


def main():
    # img = np.zeros((500, 500, 3), np.uint8)

    img = cv.imread("../photos/logo.png")

    if img is None:
        print("file could not be read")
        exit(0)

    # px = img[100, 100]
    # print(px)

    # blue = img[100, 100, 0]
    # print(blue)

    print(img.shape)
    print(img.size)
    print(img.dtype)

    # img[200, 201] = [255, 255, 255]
    # img[201, 201] = [255, 255, 255]
    # img[202, 201] = [255, 255, 255]
    # img[203, 201] = [255, 255, 255]
    # img[204, 201] = [255, 255, 255]
    # img[205, 201] = [255, 255, 255]
    # img[206, 201] = [255, 255, 255]
    # img[207, 201] = [255, 255, 255]
    # img[208, 201] = [255, 255, 255]
    # img[209, 201] = [255, 255, 255]
    # img[210, 201] = [255, 255, 255]

    # print(img[100, 100])

    # flow = img[650:800, 950:1100]
    # img[100:250, 200:350] = flow

    # b, g, r = cv.split(img)
    # print(b, g, r)
    # img = cv.merge((b, g, r))

    # b = img[:,:,0]
    # print(b)

    # img[:, :, 2] = 0

    # making borders for image

    # cv.imshow("Image", img)

    # if cv.waitKey(0) == ord("q"):
    #     exit()

    replicate = cv.copyMakeBorder(img, 10, 10, 10, 10, cv.BORDER_REPLICATE)
    reflect = cv.copyMakeBorder(img, 10, 10, 10, 10, cv.BORDER_REFLECT)
    reflect101 = cv.copyMakeBorder(img, 10, 10, 10, 10, cv.BORDER_REFLECT_101)
    wrap = cv.copyMakeBorder(img, 10, 10, 10, 10, cv.BORDER_WRAP)
    constant = cv.copyMakeBorder(
        img, 10, 10, 10, 10, cv.BORDER_CONSTANT, value=[255, 0, 0]
    )

    plt.subplot(231), plt.imshow(img, "gray"), plt.title("ORIGINAL")
    plt.subplot(232), plt.imshow(replicate, "gray"), plt.title("REPLICATE")
    plt.subplot(233), plt.imshow(reflect, "gray"), plt.title("REFLECT")
    plt.subplot(234), plt.imshow(reflect101, "gray"), plt.title("REFLECT_101")
    plt.subplot(235), plt.imshow(wrap, "gray"), plt.title("WRAP")
    plt.subplot(236), plt.imshow(constant, "gray"), plt.title("CONSTANT")


    plt.show()


if __name__ == "__main__":
    main()
