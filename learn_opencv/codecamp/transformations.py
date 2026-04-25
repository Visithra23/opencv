import cv2 as cv
import numpy as np


def rescale_frame(image, scale):
    width = int(image.shape[1] * scale)
    height = int(image.shape[0] * scale)
    dimensions = (width, height)
    return cv.resize(image, dimensions, interpolation=cv.INTER_AREA)


def transform(image, x, y):
    transMat = np.float32([[1, 0, x], [0, 1, y]])
    dimensions = (image.shape[1], image.shape[0])
    return cv.warpAffine(image, transMat, dimensions)


def rotate(image, angle, rotPt=None):

    height, width = image.shape[:2]

    if rotPt is None:
        rotPt = (width // 2, height // 2)

    rotMat = cv.getRotationMatrix2D(rotPt, angle, 1.0)
    dimensions = (width, height)
    return cv.warpAffine(image, rotMat, dimensions)


img = cv.imread("../photos/fruit.jpg")
img = rescale_frame(img, 0.5)

# translated = transform(img, 100, 100)
# cv.imshow('Translated', translated)

# rotated = rotate(img, -45)
# cv.imshow("Rotated", rotated)

# rotated_rotated = rotate(rotated, -45)
# cv.imshow("Rotated Rotated", rotated_rotated)

# resized = cv.resize(img, (500, 500), interpolation=cv.INTER_AREA)
# cv.imshow("resized", resized)

cv.imshow("Image", img)

# flipping --> like mirror
# flip = cv.flip(img, -1)
# cv.imshow("Flip", flip)

# cropping
cropped = img[200:400, 400:600]
cv.imshow("Cropped", cropped)

cv.waitKey()
