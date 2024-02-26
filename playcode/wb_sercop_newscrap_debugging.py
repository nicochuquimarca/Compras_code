# Program a robot that inserts the captcha.
# 0. Packages and working directory
import os, time, winsound, math, pyttsx3, glob, requests, io, cv2
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from PIL import Image, ImageFilter, ImageOps, ImageEnhance
from scipy.ndimage import gaussian_filter
import numpy as np
from pytesseract import image_to_string
from pytesseract import Output
import pytesseract
# Set the working directory and options
pd.set_option('display.max_columns', None)  # Show all the columns in a df
os.chdir("C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador")

# Global dataframes and parameters
sleep_time  = 0.5                  # Time to wait for the page to load
ocid        = "LI-INIAP-AC-001-12" # Public procurement process id
sdate_input = "2012-01-31"         # Start date in the function format
edate_input = "2012-01-31"         # End date in the function format

# Call the main page to scrap
url = 'https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/PC/buscarProceso.cpe?sg=1#'
driver = webdriver.Chrome()
driver.get(url)

# Wait fot the page to load 
time.sleep(sleep_time)
wait  = WebDriverWait(driver, 10)

# Click on the cookie button
cookie_button = "/html/body/div/div[5]/div/div/div/div[2]/button"
wait.until(EC.presence_of_element_located((By.XPATH, cookie_button)))
html_content = driver.page_source
soup = BeautifulSoup(html_content, 'html.parser')
cookie_button = driver.find_element(By.XPATH, cookie_button)
cookie_button.click()

# Click on the process button id
process_button_xpath = "/html/body/div/div[5]/div/form/table[1]/tbody/tr[7]/td[3]/input"
process_button = driver.find_element(By.XPATH, process_button_xpath)
process_button.send_keys(ocid)

# Click on the dates button and change the data entry (use JavaScript to change the value of the input field)
sdate_button_xpath = "/html/body/div/div[5]/div/form/table[1]/tbody/tr[8]/td[3]/table/tbody/tr/td[2]/input"
sdate_button = driver.find_element(By.XPATH, sdate_button_xpath)
edate_button_xpath = "/html/body/div/div[5]/div/form/table[1]/tbody/tr[8]/td[3]/table/tbody/tr/td[5]/input"
edate_button = driver.find_element(By.XPATH, edate_button_xpath)
sdate = "arguments[0].value = '" + sdate_input  + "';"    # User input
edate = "arguments[0].value = '" + edate_input  + "';"    # User input
driver.execute_script(sdate, sdate_button)
driver.execute_script(edate, edate_button)

# Get the captcha as a string and insert it in the input box
captcha_xpath = "/html/body/div/div[5]/div/form/table[2]/tbody/tr/td[10]/div/img[2]"
wait.until(EC.presence_of_all_elements_located((By.XPATH, captcha_xpath)))
# Get the HTML content after JS execution and parse it with BS
html = driver.page_source
soup = BeautifulSoup(html, "html.parser")
captcha_element = driver.find_element(By.XPATH, captcha_xpath)
# Get the location, size, and screenshot of the element
location = captcha_element.location
size = captcha_element.size
png = driver.get_screenshot_as_png()
# Use PIL to crop the screenshot to the size of the element
img = Image.open(io.BytesIO(png))
captcha_image_path = 'C:\\Users\\nicoc\\Downloads\\captcha_new.png'
img.save(captcha_image_path)
# Open the whole photo and crop just the captcha part
img2 = Image.open(captcha_image_path)  
# Crop image coordinates
left = 540 # 505
top = 745  # 740
right = 770 # 775
bottom = 790 # 840
img2 = img2.crop((left, top, right, bottom))
captcha_image2_path = 'C:\\Users\\nicoc\\Downloads\\captcha_new_crop.png'
img2.save(captcha_image2_path) # Image with the captcha saved.


# Crop the captcha image in 8 parts (with equal spacing)
for i in range(1, 9):
    left   = 28.75 *(i-1) 
    top    = 0
    right  = 28.75 * i  
    bottom = 45
    img_iterated = img2.crop((left, top, right, bottom))
    img_num = str(i)
    img_iterated.save('C:\\Users\\nicoc\\Downloads\\captcha_new_crop_p' + img_num + '.png') # Image with the captcha saved.
    

# Create the vector that will store the captcha text
captcha_text_v = [None] * 8
pytesseract.pytesseract.tesseract_cmd = r'C:/Program Files/Tesseract-OCR/tesseract.exe' # Call the OCR engine
config = r'--oem 3 --psm 10 -l eng -c tessedit_char_whitelist=0123456789abcdefghijklmnopqrstuvwxyz'

for p in range(1, 9):
    img_num = str(p)
    img_p_path = 'C:\\Users\\nicoc\\Downloads\\captcha_new_crop_p' + img_num + '.png'
    img_p = cv2.imread(img_p_path)   # Open the image
    # Iterate over each pixel in the image
    for i in range(img_p.shape[0]):
        for j in range(img_p.shape[1]):
            # Check if the red channel value is over 50
            if img_p[i, j, 2] > 50:
            # Set the pixel to white
                img_p[i, j] = [255, 255, 255]
    img_p = cv2.cvtColor(img_p, cv2.COLOR_BGR2GRAY) # Convert the image to grayscale
    img_p = cv2.resize(img_p, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC) # Resize the image
    kernel_dilate = np.ones((3, 3), np.uint8)  # Dilate to delete lines
    img_p = cv2.dilate(img_p, kernel_dilate, iterations=1)
    # increase the contrast of the image
    img_p = cv2.equalizeHist(img_p)
    # Put the text in the OCR model
    captcha_text = pytesseract.image_to_string(img_p, config=config)
    captcha_text = captcha_text.replace("\n", "")  # Tune the output
    captcha_text = captcha_text.replace(" ", "")   # Tune the output
    if len(captcha_text) > 1:
       captcha_text = captcha_text[0]
    captcha_text_v[p-1] = captcha_text

# Concatenate all the elements of captcha_text_v in a single string
captcha_text = ''.join(captcha_text_v)
captcha_text




