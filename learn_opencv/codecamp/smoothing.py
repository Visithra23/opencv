import cv2 as cv


def rescale_frame(image, scale):
    width = int(image.shape[1] * scale)
    height = int(image.shape[0] * scale)
    dimensions = (width, height)
    return cv.resize(image, dimensions, interpolation=cv.INTER_AREA)


img = cv.imread("../photos/fruit.jpg")
img = rescale_frame(img, 0.5)
cv.imshow("Image", img)

# averaging
average = cv.blur(img, (7, 7))
cv.imshow("Average", average)

# guassian blur
guassian = cv.GaussianBlur(img, (7, 7), 0)
cv.imshow("Guassian", guassian)

# median blur
median = cv.medianBlur(img, 7)
cv.imshow("Median", median)

# bilateral
bilateral = cv.bilateralFilter(img, 10, 35, 25)
cv.imshow("Bilateral", bilateral)

cv.waitKey()
