# Learn to read video, display video, and save video.
# Learn to capture video from a camera and display it.
# You will learn these functions : cv.VideoCapture(), cv.VideoWriter()

import cv2 as cv


def main():

    # Use system camera
    cap = cv.VideoCapture(0)

    # Playing video from a file
    # cap = cv.VideoCapture("../videos/laserscan.webm")

    # For Writing video
    fourcc = cv.VideoWriter_fourcc(*"XVID")
    out = cv.VideoWriter("../videos/output.avi", fourcc, 20.0, (640, 480))

    if not cap.isOpened():
        print("Could not Open camera")
        exit()

    while True:
        ret, frame = cap.read()

        if not ret:
            print("Could not read frame")
            break

        gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)

        # writing video
        # frame = cv.flip(frame, 0 )
        # out.write(frame)

        # cv.imshow("Video", gray)
        cv.imshow("Video", frame)

        if cv.waitKey(25) == ord("q"):
            break

    cap.release()
    out.release()
    cv.destroyAllWindows()


if __name__ == "__main__":
    main()
