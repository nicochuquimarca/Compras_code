
#### OTHER APPROACHES TO PRE-PROCESS THE IMAGES
# Another approach based on a Github repository
img_p1_path = 'C:\\Users\\nicoc\\Downloads\\captcha_new_crop_p1.png'
img_p1 = cv2.imread(img_p1_path)   # Open the image
# Iterate over each pixel in the image
for i in range(img_p1.shape[0]):
    for j in range(img_p1.shape[1]):
        # Check if the red channel value is over 50
        if img_p1[i, j, 2] > 50:
            # Set the pixel to white
            img_p1[i, j] = [255, 255, 255]
img_p1 = cv2.cvtColor(img_p1, cv2.COLOR_BGR2GRAY) # Convert the image to grayscale
img_p1 = cv2.resize(img_p1, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC) # Resize the image
kernel_dilate = np.ones((3, 3), np.uint8)  # Dilate to delete lines
img_p1 = cv2.dilate(img_p1, kernel_dilate, iterations=1)
# increase the contrast of the image
img_p1 = cv2.equalizeHist(img_p1)
# See the image
# display the image
cv2.imshow("Image Output",img_p1)
cv2.waitKey(0)
cv2.destroyAllWindows()
# Perform OCR on the cleaned image
pytesseract.pytesseract.tesseract_cmd = r'C:/Program Files/Tesseract-OCR/tesseract.exe' # Call the OCR engine
config = r'--oem 3 --psm 10 -l eng -c tessedit_char_whitelist=0123456789abcdefghijklmnopqrstuvwxyz'
captcha_text = pytesseract.image_to_string(img_p1, config=config)
captcha_text = captcha_text.replace("\n", "")  # Tune the output
captcha_text = captcha_text.replace(" ", "")   # Tune the output
captcha_text







# Chat gpt guided (Full approach but bad performance)
img3 = cv2.imread(captcha_image2_path)                            # Open the image
img3 = cv2.cvtColor(img3, cv2.COLOR_BGR2GRAY)                     # Transform to grey scale
gamma_value = 0.8                                  # Define a gamma value less than 1 to reduce contrast
img3 = np.power(img3 / 255.0, gamma_value) * 255.0 # Apply gamma correction
img3 = img3.astype(np.uint8)
img3 = cv2.resize(img3, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC) # Resize the image
kernel_dilate = np.ones((3, 3), np.uint8)  # Dilate to delete lines
img3 = cv2.dilate(img3, kernel_dilate, iterations=4)
kernel_erode = np.ones((2, 2), np.uint8)
img3 = cv2.erode(img3, kernel_erode, iterations=8)
# display the image
cv2.imshow("Image Output", img3)
cv2.waitKey(0)
cv2.destroyAllWindows()
# Perform OCR on the cleaned image
pytesseract.pytesseract.tesseract_cmd = r'C:/Program Files/Tesseract-OCR/tesseract.exe' # Call the OCR engine
config = r'--oem 3 --psm 10 -l eng -c tessedit_char_whitelist=0123456789abcdefghijklmnopqrstuvwxyz'
captcha_text = pytesseract.image_to_string(img_p1, config=config)
captcha_text = captcha_text.replace("\n", "")  # Tune the output
captcha_text = captcha_text.replace(" ", "")   # Tune the output
captcha_text

