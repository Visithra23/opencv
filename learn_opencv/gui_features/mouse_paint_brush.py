# Learn to handle mouse events in OpenCV
# You will learn these functions : cv.setMouseCallback()

import cv2 as cv


def main():
    events = [i for i in dir(cv) if "EVENT" in i]
    print(events)


if __name__ == "__main__":
    main()
