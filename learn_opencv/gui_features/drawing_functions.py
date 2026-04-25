# Learn to draw different geometric shapes with OpenCV
# You will learn these functions : cv.line(), cv.circle() , cv.rectangle(), cv.ellipse(), cv.putText() etc.


import cv2 as cv
import numpy as np


def main():
    img = np.zeros((750, 900, 3), np.uint8)

    cv.line(img, (100, 0), (200, 400), (255, 0, 0), 2)
    cv.rectangle(img, (400, 5), (600, 200), (67, 212, 34), 2)
    cv.circle(img, (400, 500), 70, (70, 70, 70), -1)
    cv.ellipse(img, (600, 300), (150, 70), 0, 0, 180, 255, -1)

    pts = np.array([[650, 700], [700, 500], [730, 600], [680, 700]])
    # pts = pts.reshape((-1, 1, 2))
    cv.polylines(img, [pts], True, (0, 255, 255))

    font = cv.FONT_HERSHEY_SIMPLEX
    cv.putText(img, "OpenCV", (100, 700), font, 3, (255, 255, 255), 2, cv.LINE_AA)

    cv.imshow("Image", img)

    if cv.waitKey(0) == ord("q"):
        exit(0)


if __name__ == "__main__":
    main()
