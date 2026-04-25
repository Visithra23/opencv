import cv2 as cv
import numpy as np
from matplotlib import pyplot as plt


def rescale_frame(image, scale):
    width = int(image.shape[1] * scale)
    height = int(image.shape[0] * scale)
    dimensions = (width, height)
    return cv.resize(image, dimensions, interpolation=cv.INTER_AREA)


img = cv.imread("../photos/fruit.jpg")
img = rescale_frame(img, 0.4)
# cv.imshow("Image", img)

blank = np.zeros(img.shape[:2], dtype="uint8")

# gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
# cv.imshow("gray", gray)

mask = cv.circle(blank, (img.shape[1] // 2, img.shape[0] // 2), 100, 255, -1)

masked = cv.bitwise_and(img, img, mask=mask)
cv.imshow("Masked", masked)

# Grayscale histogram
# gray_hist = cv.calcHist([gray], [0], mask, [256], [0, 256])

# plt.figure()
# plt.title("Grayscale Histogram")
# plt.xlabel("Bins")
# plt.ylabel("# of pixels")
# plt.plot(gray_hist)
# plt.xlim([0, 256])
# plt.show()

# Color histogram
plt.figure()
plt.title("Color histogram")
plt.xlabel("Bins")
plt.ylabel("# of pixels")
colors = ("b", "g", "r")

for i, col in enumerate(colors):
    col_hist = cv.calcHist([img], [i], mask, [256], [0, 256])
    plt.plot(col_hist, color=col)
    plt.xlim([0, 256])

plt.show()

cv.waitKey()
