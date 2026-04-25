import cv2 as cv
import numpy as np


def rescale_frame(image, scale):
    width = int(image.shape[1] * scale)
    height = int(image.shape[0] * scale)
    dimensions = (width, height)
    return cv.resize(image, dimensions, interpolation=cv.INTER_AREA)


img = cv.imread("../photos/fruit.jpg")
img = rescale_frame(img, 0.5)

gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
cv.imshow("Gray", gray)

blank = np.zeros(shape=img.shape, dtype=np.uint8)
cv.imshow("Blank", blank)

# blur = cv.GaussianBlur(gray, (5,5), cv.BORDER_DEFAULT)
# cv.imshow("Blur", blur)

canny = cv.Canny(img, 125, 175)
cv.imshow("Canny", canny)

# dont use threshold it have some disadvantages for finding boundaries
# ret, thres = cv.threshold(gray, 125, 255, cv.THRESH_BINARY)
# cv.imshow("Thresh", thres)

contours, hierarchies = cv.findContours(canny, cv.RETR_LIST, cv.CHAIN_APPROX_SIMPLE)
print(f"{len(contours)} contours found")

cv.drawContours(blank, contours, -1, (0, 0, 255), 1)
cv.imshow("Contours drawn", blank)

cv.waitKey()
