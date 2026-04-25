import cv2 as cv


def rescale_frame(image, scale):
    width = int(image.shape[1] * scale)
    height = int(image.shape[0] * scale)
    dimensions = (width, height)
    return cv.resize(image, dimensions, interpolation=cv.INTER_AREA)


img = cv.imread("../photos/bird.jpg")
img = rescale_frame(img, 0.4)

gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
cv.imshow("Gray", gray)

# Simple threshold
threshold, thres = cv.threshold(gray, 150, 255, cv.THRESH_BINARY)
cv.imshow("Simple threshold", thres)

# threshold inverse
threshold, thres_inv = cv.threshold(gray, 150, 255, cv.THRESH_BINARY_INV)
cv.imshow("Threshold inverse", thres_inv)

# adaptive threshold
adaptive_thres = cv.adaptiveThreshold(gray, 255, cv.ADAPTIVE_THRESH_MEAN_C, cv.THRESH_BINARY, 11, 9)
cv.imshow("Adaptive threshold", adaptive_thres)

cv.waitKey(0)
