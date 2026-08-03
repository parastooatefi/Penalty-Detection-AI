import cv2
import numpy as np


def get_field_mask(frame):

 hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

 lower_green = np.array([35, 40, 40])
 upper_green = np.array([85, 255, 255])

 mask = cv2.inRange(hsv, lower_green, upper_green)

 kernel = np.ones((7,7), np.uint8)
 mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

 return mask


def is_on_field ( x1,y1,x2,y2 ,mask):
    h,w=mask.shape
    foot_x=(x1+x2)//2
    foot_y=min(y2-5,h-1)
    if foot_x<5 or foot_y<5 or foot_x>=w-5 or foot_y>=h-5:
     
        return False
    y1_a=max(0,foot_y-8)
    y2_a=min(h,foot_y+8)
    x1_a=max(0,foot_x-12)
    x2_a=min(w,foot_x+12)
    
    area=mask[y1_a:y2_a,x1_a:x2_a]
    green_pixels=np.sum(area>0)
    
    return green_pixels>30