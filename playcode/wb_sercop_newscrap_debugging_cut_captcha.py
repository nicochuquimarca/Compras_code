# Cut the Captcha image efficiently
import cv2, re, pytesseract, numpy as np, pandas as pd, openpyxl, math
from pytesseract import Output



############# Create an excel file to test the text length #############
pixels_vec = [None] * 100
for i in range(1, 101):
    print("Currently cropping captcha " + str(i))
    if i < 10:
        captcha_img_generic_path = "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\historic\\captcha_new_crop_00000"
    elif i >= 10 and i < 100:
        captcha_img_generic_path = "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\historic\\captcha_new_crop_0000"
    elif i >= 100 and i < 1000:
        captcha_img_generic_path = "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\historic\\captcha_new_crop_000"
    print(captcha_img_generic_path+str(i)+ '.png')
    img = cv2.imread(captcha_img_generic_path+str(i)+ '.png')             # Open the image
    img2 = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)                           # Change it to grey scale
    non_use_output, img2 = cv2.threshold(img2, 45, 255, cv2.THRESH_BINARY)  # Make it binary
    col_sums = np.sum(img2 == 0, axis=0) # Get the number of black (0) pixels in each column of the image
    reversed_col_sums = col_sums[::-1]  # Reverse col_sums to get the first non-zero value from the right
    bool_array = reversed_col_sums > 4  # Create a boolean array where True represents positions with value > 4
    index = np.argmax(bool_array)       # Get the index of the first True value
    cropped_img = img[1:45,1:230-index] # crop the image discarting the white right side
    pixels_vec[i-1] = 230-index
# Assuming pixels_vec is a list of pixel values
df = pd.DataFrame(pixels_vec)
# Write the DataFrame to an Excel file
df.to_excel("C:\\Users\\nicoc\\Downloads\\pixels_vec.xlsx", index=True)



## Do the optimal cropping
i = 65
if i < 10:
    captcha_img_generic_path = "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\historic\\captcha_new_crop_00000"
if i >= 10 and i < 100:
    captcha_img_generic_path = "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\historic\\captcha_new_crop_0000"
if i >= 100 and i < 1000:
    captcha_img_generic_path = "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\historic\\captcha_new_crop_000"
img = cv2.imread(captcha_img_generic_path+str(i)+ '.png')             # Open the image
img2 = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)                           # Change it to grey scale
non_use_output, img2 = cv2.threshold(img2, 45, 255, cv2.THRESH_BINARY)  # Make it binary
col_sums = np.sum(img2 == 0, axis=0) # Get the number of black (0) pixels in each column of the image
reversed_col_sums = col_sums[::-1]  # Reverse col_sums to get the first non-zero value from the right
bool_array = reversed_col_sums > 4  # Create a boolean array where True represents positions with value > 4
index = np.argmax(bool_array)       # Get the index of the first True value
cropped_img = img[1:45,1:230-index] # crop the image discarting the white right side

# Crop the image in 5 equal pieces (when 5 is the number of pieces to crop the image in)
cropped_img_total_pixels = 230 - index          # get the total number of pixels in the cropped image
p1ub = math.ceil(cropped_img_total_pixels/5)    # piece 1 upper bound 
if 5*p1ub > cropped_img_total_pixels:           # piece 5 upper bound, when the division is not exact
    upper_b = cropped_img_total_pixels          # upper bound for the last piece
else:                                           # piece 5 upper bound, when the division is exact
    upper_b = 5*cropped_img_total_pixels        # upper bound for the last piece
cropped_img1 = cropped_img[1:45,1:p1ub]         # crop the image discarting the white right side
cropped_img2 = cropped_img[1:45,p1ub:2*p1ub]    # crop the image discarting the white right side
cropped_img3 = cropped_img[1:45,2*p1ub:3*p1ub]  # crop the image discarting the white right side
cropped_img4 = cropped_img[1:45,3*p1ub:4*p1ub]  # crop the image discarting the white right side
cropped_img5 = cropped_img[1:45,4*p1ub:upper_b] # crop the image discarting the white right side

# save the images in a test folder to test the OCR
cropped_imgs_path= "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\current\\individually_cropped\\"
cv2.imwrite(cropped_imgs_path+"cropped_img1.png", cropped_img1)
cv2.imwrite(cropped_imgs_path+"cropped_img2.png", cropped_img2)
cv2.imwrite(cropped_imgs_path+"cropped_img3.png", cropped_img3)
cv2.imwrite(cropped_imgs_path+"cropped_img4.png", cropped_img4)
cv2.imwrite(cropped_imgs_path+"cropped_img5.png", cropped_img5)
# Set tesseract
captcha_text_v = [None] * 5
pytesseract.pytesseract.tesseract_cmd = r'C:/Program Files/Tesseract-OCR/tesseract.exe' # Call the OCR engine
config = r'--oem 3 --psm 10 -l eng -c tessedit_char_whitelist=0123456789abcdefghijklmnopqrstuvwxyz'
# Preprocess and run OCR on the images
for p in range(1, 6):
        img_num = str(p)
        img_f_path = 'C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\current\\individually_cropped\\cropped_img'
        img_p_path = img_f_path + img_num + '.png'
        img_p = cv2.imread(img_p_path)   # Open the image
        # Iterate over each pixel in the image
        for i in range(img_p.shape[0]):
            for j in range(img_p.shape[1]):
                # Check if the red channel value is over 50
                if img_p[i, j, 2] > 50:
                # Set the pixel to white
                   img_p[i, j] = [255, 255, 255]
        img_p = cv2.cvtColor(img_p, cv2.COLOR_BGR2GRAY) # Convert the image to grayscale
        _, img_p = cv2.threshold(img_p, 45, 255, cv2.THRESH_BINARY) # Make it binary
        img_p = cv2.resize(img_p, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC) # Resize the image
        #kernel_dilate = np.ones((3, 3), np.uint8)  # Dilate to delete lines
        #img_p = cv2.dilate(img_p, kernel_dilate, iterations=1)
        # increase the contrast of the image
        img_p = cv2.equalizeHist(img_p)
        # Put the text in the OCR model
        captcha_text = pytesseract.image_to_string(img_p, config=config)
        captcha_text = captcha_text.replace("\n", "")  # Tune the output
        captcha_text = captcha_text.replace(" ", "")   # Tune the output
        if len(captcha_text) > 1:
           captcha_text = captcha_text[0]
        captcha_text_v[p-1] = captcha_text

captcha_text_f = ''.join(captcha_text_v)
captcha_text_f






############# Try new strategies to read the images ###################
# Open the test image
img_num = str(7)
img_f_path = 'C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\current\\individually_cropped\\cropped_img'
img_p_path = img_f_path + img_num + '.png'
img_p = cv2.imread(img_p_path)   # Open the image
img_p = cv2.cvtColor(img_p, cv2.COLOR_BGR2GRAY) # Convert the image to grayscale
_, img_p = cv2.threshold(img_p,70, 255, cv2.THRESH_BINARY) # Make it binary
img_p = cv2.resize(img_p, None, fx=10, fy=10, interpolation=cv2.INTER_CUBIC) # Resize the image
dkernel = np.ones((3, 3), np.uint8)  # Dilate to delete lines
kernel2 = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
#img_p = cv2.dilate(img_p,dkernel, iterations=7)
img_p = cv2.dilate(img_p,kernel2, iterations=1)
#img_p = cv2.equalizeHist(img_p)  # increase the contrast of the image




# New components
#img_p = cv2.morphologyEx(img_p, cv2.MORPH_CLOSE, dkernel, iterations=1) # Close lines in the image
# Set tesseract and call it
pytesseract.pytesseract.tesseract_cmd = r'C:/Program Files/Tesseract-OCR/tesseract.exe' # Call the OCR engine
config = r'--oem 3 --psm 10 -l eng -c tessedit_char_whitelist=0123456789abcdefghijklmnopqrstuvwxyz'
captcha_text = pytesseract.image_to_string(img_p, config=config)
captcha_text
# See the image
cv2.imshow('image', img_p)
cv2.waitKey(0)
cv2.destroyAllWindows()





############# Try the box strategy (not working currently) ###################
# Open the test image
img_num = str(3)
img_f_path = 'C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\current\\individually_cropped\\cropped_img'
img_p_path = img_f_path + img_num + '.png'
img_p = cv2.imread(img_p_path)   # Open the image
h, w, _ = img_p.shape
boxes = pytesseract.image_to_boxes(img_p, lang='eng', config=config)




# end of file