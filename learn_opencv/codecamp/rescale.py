import cv2 as cv


# images, videos, live video
def rescale_frame(image, scale):
    width = int(image.shape[1] * scale)
    height = int(image.shape[0] * scale)
    dimensions = (width, height)
    return cv.resize(image, dimensions, interpolation=cv.INTER_AREA)


# img = cv.imread("../photos/image.png")
# resized_img = rescale_frame(img, 0.5)
# cv.imshow("Image", resized_img)

cap = cv.VideoCapture(0)
while True:
    ret, frame = cap.read()

    resized_frame = rescale_frame(frame, 1.5)

    cv.imshow("Frame", frame)
    cv.imshow("Resized frame", resized_frame)
    if cv.waitKey(20) & 0xFF == ord("s"):
        break

cap.release()
cv.destroyAllWindows()
