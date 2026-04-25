import cv2 as cv


def rescale_frame(image, scale):
    width = int(image.shape[1] * scale)
    height = int(image.shape[0] * scale)
    dimensions = (width, height)
    return cv.resize(image, dimensions, interpolation=cv.INTER_AREA)


img = cv.imread("../photos/image.png")
img = rescale_frame(img, 0.5)
cv.imshow("Frame", img)

# converting color to grayscale
# gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
# cv.imshow('Gray', gray)

# blur
# blur = cv.GaussianBlur(img, (7,7), cv.BORDER_DEFAULT)
# cv.imshow('Blur', blur)

# edge cascade
canny = cv.Canny(img, 125, 175)
cv.imshow("Canny edges", canny)

# dilating the image
dilated = cv.dilate(canny, (7, 7), iterations=3)
cv.imshow("Dilated", dilated)

# erode
erode = cv.erode(dilated, (7, 7), iterations=3)
cv.imshow("Erode", erode)

# resize
resized = cv.resize(img, (500, 500), interpolation=cv.INTER_CUBIC)
cv.imshow("Resized", resized)

# cropped
cropped = img[50:200, 200:300]
cv.imshow("Cropped", cropped)

cv.waitKey()
