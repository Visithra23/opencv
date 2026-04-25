from ultralytics import YOLO
import cv2 as cv
import random

model = YOLO('../yolo_weights/yolov8l.pt')

# Run detection
results = model('../images/img4.jpg')

# Get annotated image
annotated = results[0].plot()

# Show using OpenCV
cv.imshow("YOLO Output", annotated)

cv.waitKey(0)
cv.destroyAllWindows()



