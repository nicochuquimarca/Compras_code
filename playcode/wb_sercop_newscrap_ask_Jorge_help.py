# Tesseract: Ask for Jorge help, read individual characters

# 0. Packages
import cv2, re, pytesseract, numpy as np, pandas as pd, openpyxl, math
from pytesseract import Output

# 1. Tesseract settings, in the comments below are the Page Segmentation Modes (PSM) configuration for the OCR
# psm  3 Fully automatic page segmentation, but not OSD
# psm  4 Assume a single column of text of variable sizes.
# psm  5 Assume a single uniform bloc of vertically aligned text
# psm  6 Assume uniform block of text
# psm  7 Treat the image as a single text line
# psm  8 Treat the image as a single word
# psm  9 Treat the image as a single word in a circle
# psm  10 Treat the image as a single character
# psm  11 Sparse text. Find as much text as possible in no particular order
# psm  12 Sparse text with OSD
# psm  13 Raw line. 
pytesseract.pytesseract.tesseract_cmd = r'C:/Program Files/Tesseract-OCR/tesseract.exe'             # Call the OCR engine
config = r'--oem 3 --psm 10 -l eng -c tessedit_char_whitelist=0123456789abcdefghijklmnopqrstuvwxyz' # Set the OCR configuration

# 2. Declare a vector to store the output, preprocess each image (5) and run OCR on the images
captcha_text_v = [None] * 5 # Vector that will store the captcha text
# Preprocess and run OCR on the images
for p in range(1, 6):       # Python is weird and in order to run until 5 you need to declare it to 5+1=6
        # Open each image (there are five images)
        img_num = str(p)    # Number to string to open each image
        img_f_path = 'C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\current\\individually_cropped\\cropped_img'
        img_p_path = img_f_path + img_num + '.png'
        img_p = cv2.imread(img_p_path)   # Open the image
        # Preprocess the image
        # Iterate over each pixel to change the red channel value to white, this is aimed to delete the lines
        for i in range(img_p.shape[0]):
            for j in range(img_p.shape[1]):
                # Check if the red channel value is over 50
                if img_p[i, j, 2] > 50:
                # Set the pixel to white
                   img_p[i, j] = [255, 255, 255]
        img_p = cv2.cvtColor(img_p, cv2.COLOR_BGR2GRAY)              # Convert the image to grayscale
        _, img_p = cv2.threshold(img_p, 45, 255, cv2.THRESH_BINARY)  # Make it binary
        img_p = cv2.resize(img_p, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC) # Make the image bigger
        kernel_dilate = np.ones((3, 3), np.uint8)                    # Set up dilation kernel
        img_p = cv2.dilate(img_p, kernel_dilate, iterations=1)       # Dilate to delete lines
        img_p = cv2.equalizeHist(img_p)                              # Increase contrast to improve visibility
        #  Run OCR on the images
        captcha_text = pytesseract.image_to_string(img_p, config=config)
        captcha_text = captcha_text.replace("\n", "")  # Tune the output
        captcha_text = captcha_text.replace(" ", "")   # Tune the output
        if len(captcha_text) > 1:                      # Tune the output
           captcha_text = captcha_text[0]              # In case the ouput has more than 1 character, then take the first one 
        captcha_text_v[p-1] = captcha_text             # Store the output in the declared vector

# 3. Join the output and see the final results
captcha_text_f = ''.join(captcha_text_v)
captcha_text_f


# Extra (see each image in a separate window)
cv2.imshow('image', img_p) # img_p is the image as a cv2 object
cv2.waitKey(0)
cv2.destroyAllWindows()



# end of file