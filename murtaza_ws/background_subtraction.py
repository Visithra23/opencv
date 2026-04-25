# importing libraries
import numpy as np
import cv2 as cv


bgsub = cv.createBackgroundSubtractorKNN()
cap = cv.VideoCapture(0)

while True:
    ret, frame = cap.read()

    fgmask = bgsub.apply(frame)

    cv.imshow("Mask", fgmask)

    if cv.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv.destroyAllWindows()

