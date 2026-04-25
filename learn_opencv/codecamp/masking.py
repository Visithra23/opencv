import cv2 as cv
import numpy as np


def rescale_frame(image, scale):
    width = int(image.shape[1] * scale)
    height = int(image.shape[0] * scale)
    dimensions = (width, height)
    return cv.resize(image, dimensions, interpolation=cv.INTER_AREA)


img = cv.imread("../photos/fruit.jpg")
img = rescale_frame(img, 0.4)

cv.imshow("Image", img)

blank = np.zeros(img.shape[:2], dtype="uint8")

circle = cv.circle(blank.copy(), (img.shape[1] // 2, img.shape[0] // 2 -100), 100, 255, -1)
rectangle = cv.rectangle(
    blank.copy(),
    (img.shape[1] // 2 - 100, img.shape[0] // 2 - 100),
    (img.shape[1] // 2 + 100, img.shape[0] // 2 + 100),
    255,
    -1,
)

weird_shape = cv.bitwise_or(rectangle, circle)
cv.imshow("Mask", weird_shape)

masked = cv.bitwise_and(img, img, mask=weird_shape)
cv.imshow("Masked Image", masked)


cv.waitKey()
