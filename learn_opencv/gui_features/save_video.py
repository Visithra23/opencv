# Learn to save the video

import cv2 as cv


def main():

    cap = cv.VideoCapture(0)

    # if not cap.isOpened():
    #     print("Cannot open camera")
    #     exit()

    fourcc = cv.VideoWriter_fourcc(*"XVID")
    out = cv.VideoWriter("output.avi", fourcc, 20.0, (640, 480))

    while cap.isOpened():

        ret, frame = cap.read()

        if not ret:
            print("Frame not received. Exiting.")
            break

        # frame = cv.flip(frame, 0)

        out.write(frame)

        cv.imshow("frame", frame)

        if cv.waitKey(1) == ord("q"):
            break

    cap.release()
    out.release()
    cv.destroyAllWindows()
