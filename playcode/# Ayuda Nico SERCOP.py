# Ayuda Nico SERCOP

# This file opens the SERCOP webpage and with the help of tesseract OCR fills a captcha

# [0] Preamble 
import requests
import os
import time
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from PIL import Image
from scipy.ndimage import gaussian_filter
import numpy as np
import pytesseract
from PIL import ImageFilter
from PIL import ImageEnhance

# [1] Open the SERCOP webpage
driver = webdriver.Chrome()
url = "https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/PC/buscarProceso.cpe?sg=1"
driver.get(url)

# [2] Wait for the page to load and for the captcha to appear (same for the input box)
time.sleep(2)
wait = WebDriverWait(driver, 30)

captcha_xpath = "/html/body/div/div[5]/div/form/table[2]/tbody/tr/td[10]/div/img[2]"
captcha_textbox_xpath = "/html/body/div/div[5]/div/form/table[3]/tbody/tr[1]/td[12]/input"

wait.until(EC.presence_of_all_elements_located((By.XPATH, captcha_xpath)))
wait.until(EC.presence_of_all_elements_located((By.XPATH, captcha_textbox_xpath)))

# [3] Get the HTML content after JS execution and parse it with BS
html = driver.page_source
soup = BeautifulSoup(html, "html.parser")

# [4] Download the image in the downloads folder and solve the captcha
destination_path = "C:/Users/jpare/Downloads/captcha.png"
captcha_element = driver.find_element(By.XPATH, captcha_xpath)
captcha_url = captcha_element.get_attribute("src")
response = requests.get(captcha_url, stream=True)
response.raise_for_status()

with open(destination_path, 'wb') as out_file:
    out_file.write(response.content)

# Use pytesseract to extract text
img.show()
pytesseract.pytesseract.tesseract_cmd = r'C:/Program Files/Tesseract-OCR/tesseract.exe'
text = pytesseract.image_to_string(Image.open('C:/Users/jpare/Downloads/captcha.png'), lang='eng', config='--psm 10 --oem 3')
text