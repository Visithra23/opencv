import cv2 as cv
import numpy as np


img = cv.imread("../learn_opencv/photos/vasile.jpg")
img = cv.resize(img, (640, 480))

width, height = 450, 350

pts1 = np.float32([[323, 4], [506, 370], [219, 74], [381, 386]])
pts2 = np.float32([[0, 0], [width, 0], [0, height], [width, height]])

matrix = cv.getPerspectiveTransform(pts1, pts2)
imgOutput = cv.warpPerspective(img, matrix, (width, height))


cv.imshow("Image", img)
cv.imshow("Warp", imgOutput)

cv.waitKey(0)
