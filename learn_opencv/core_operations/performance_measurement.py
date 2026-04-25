# In image processing, since you are dealing with a large number of operations per second, 
# it is mandatory that your code is not only providing the correct solution, but that it is also providing it in the fastest manner. 
# So in this chapter, you will learn:
#     To measure the performance of your code.
#     Some tips to improve the performance of your code.
#     You will see these functions: cv.getTickCount, cv.getTickFrequency, etc.

import cv2 as cv
import numpy as np

def main():
    img = cv.imread('../photos/logo.png')

    e1 = cv.getTickCount()

    for i in range(5,49, 2):
        img = cv.medianBlur(img, i)

    e2 = cv.getTickCount()

    t = (e2-e1)/cv.getTickFrequency()
    
    print(cv.useOptimized())
    print(t)

if __name__ == '__main__':
    main()