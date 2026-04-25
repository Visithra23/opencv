import cv2 as cv
import numpy as np


def main():
    # img = np.zeros((500, 500, 3), np.uint8)

    # cv.circle(img, (250, 150), 60, (0, 0, 255), 50)
    # cv.circle(img, (150, 350), 60, (0, 255, 0), 50)
    # # cv.circle(img, (350, 350), 60, (255, 0, 0), 50)

    # pts = np.array([[250, 150], [150, 350], [350, 350]])
    # cv.fillPoly(img, [pts], (0, 0, 0))
    # cv.ellipse(img, (350, 350), (60, 60), 0, -40, 225, (255, 0, 0), 50)

    # cv.imshow("OpenCV", img)
    # cv.waitKey()

    img = np.full((360, 512, 3), 255, dtype="uint8")

    img = cv.ellipse(img, (256, 80), (60,60), 120,0,300,(0,0,255),-1)
    img = cv.ellipse(img, (256, 80), (20,20), 120,0,300,(255,255,255),-1)
    img = cv.ellipse(img, (176, 200), (60,60), 0,0,300,(0,255,0),-1)
    img = cv.ellipse(img, (176, 200), (20,20), 0,0,300,(255,255,255),-1)
    img = cv.ellipse(img, (336, 200), (60,60), 300,0,300,(255,0,0),-1)
    img = cv.ellipse(img, (336, 200), (20,20), 300,0,300,(255,255,255),-1)

    font = cv.FONT_HERSHEY_SIMPLEX
    img = cv.putText(img, "OpenCV", (196,296), font, 1, (0,0,0), 4, cv.LINE_AA)

    cv.imshow("OpenCV Logo", img)
    cv.waitKey(0)



if __name__ == "__main__":
    main()



