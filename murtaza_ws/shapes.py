import cv2 as cv
import numpy as np


def empty(a):
    pass


def stackImages(scale, imgArray):
    rows = len(imgArray)
    cols = len(imgArray[0])
    rowsAvailable = isinstance(imgArray[0], list)
    width = imgArray[0][0].shape[1]
    height = imgArray[0][0].shape[0]
    if rowsAvailable:
        for x in range(0, rows):
            for y in range(0, cols):
                if imgArray[x][y].shape[:2] == imgArray[0][0].shape[:2]:
                    imgArray[x][y] = cv.resize(
                        imgArray[x][y], (0, 0), None, scale, scale
                    )
                else:
                    imgArray[x][y] = cv.resize(
                        imgArray[x][y],
                        (imgArray[0][0].shape[1], imgArray[0][0].shape[0]),
                        None,
                        scale,
                        scale,
                    )
                if len(imgArray[x][y].shape) == 2:
                    imgArray[x][y] = cv.cvtColor(imgArray[x][y], cv.COLOR_GRAY2BGR)
        imageBlank = np.zeros((height, width, 3), np.uint8)
        hor = [imageBlank] * rows
        hor_con = [imageBlank] * rows
        for x in range(0, rows):
            hor[x] = np.hstack(imgArray[x])
        ver = np.vstack(hor)
    else:
        for x in range(0, rows):
            if imgArray[x].shape[:2] == imgArray[0].shape[:2]:
                imgArray[x] = cv.resize(imgArray[x], (0, 0), None, scale, scale)
            else:
                imgArray[x] = cv.resize(
                    imgArray[x],
                    (imgArray[0].shape[1], imgArray[0].shape[0]),
                    None,
                    scale,
                    scale,
                )
            if len(imgArray[x].shape) == 2:
                imgArray[x] = cv.cvtColor(imgArray[x], cv.COLOR_GRAY2BGR)
        hor = np.hstack(imgArray)
        ver = hor
    return ver


def getContours(canny_img):
    contours, hierarchy = cv.findContours(canny_img, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_NONE)

    for cnt in contours:
        area = cv.contourArea(cnt)
        if area > 500:
            print(area)
            cv.drawContours(img_contour, cnt, -1, (255, 0, 0), 3)
            peri = cv.arcLength(cnt, True)
            # print(peri)
            approx = cv.approxPolyDP(cnt, 0.02 * peri, True)
            print(len(approx))
            obj_cor = len(approx)
            x, y, w, h = cv.boundingRect(approx)

            if obj_cor == 3:
                object_type = "Tri"
            elif obj_cor == 4:
                aspRatio = w / float(h)
                if aspRatio > 0.95 and aspRatio < 1.05:
                    object_type = "Square"
                else:
                    object_type = "Rectangle"
            elif obj_cor == 5:
                object_type = "Pentagon"
            elif obj_cor == 6:
                object_type = "Hexagon"
            else:
                object_type = "Circle"

            cv.rectangle(img_contour, (x, y), (x + w, y + h), (0, 255, 0), 3)
            cv.putText(
                img_contour,
                object_type,
                (x + (w // 2) - 10, y + (h // 2) - 10),
                cv.FONT_HERSHEY_COMPLEX,
                0.5,
                (0, 0, 0),
                2,
            )


img = cv.imread("../learn_opencv/photos/shapes.jpg")
# cv.resize(img, (640, 280))
img_contour = img.copy()

img_gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
img_blur = cv.GaussianBlur(img_gray, (7, 7), 1)
img_canny = cv.Canny(img_blur, 50, 50)
getContours(img_canny)

img_blank = np.zeros_like(img)

stacked_images = stackImages(
    0.8, ([img, img_gray, img_blur], [img_canny, img_contour, img_blank])
)
# cv.imshow("Stacked Images", stacked_images)

cv.imshow("Image", img_contour)

cv.waitKey(0)
