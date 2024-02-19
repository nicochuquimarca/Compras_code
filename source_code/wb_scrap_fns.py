                # Oil Shocks on private sector companies #
                  # SOCE SERCOP web scrapping functions #
# Objective: Build the functions to perform the web scrapping of the SERCOP data 
# Author  : Nicolás Chuquimarca
# version1: 2024-01-23 Get the raw data
# version2: 2024-02-14 Get the detailed data (unsuccesful)
# version3: 2024-02-19 Put the captcha image and the captcha by pass fns

# Pending job: Solve the global and local environment problems

# Function List
# Fn1: clean_file      = Cleans a given dataset from the Open Purchase Portal in xlsx format
# Fn2: get_ocids       = Get the procurement processes that need to be scrapped
# Fn3: get_captcha_img = Get the captcha image from the SERCOP page
# Fn4: captcha_by_pass = Get the captcha text using tesseract OCR model

# 0. Packages
import os, time, winsound, math, pyttsx3, glob, io, cv2
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from PIL import Image
from pytesseract import image_to_string
from pytesseract import Output
import pytesseract
import numpy as np


# Fn1: SERCOP_web_scrap = Enter the webpage of SERCOP and download the data
def SERCOP_web_scrap(sdate_input,edate_input):
    # Set the computer to speak
    engine = pyttsx3.init()         # Call the voice engine
    engine.setProperty('rate', 150) # setting up new voice rate
    
    # Create an empty data frame to store the final data
    df_final = pd.DataFrame() 
    
    # Call the main page to scrap
    url = 'https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/PC/buscarProceso.cpe?sg=1#'
    driver = webdriver.Chrome()
    driver.get(url)

    # Wait fot the page to load 
    time.sleep(3)
    wait  = WebDriverWait(driver, 15)

    # Click on the cookie button
    cookie_button = "/html/body/div/div[5]/div/div/div/div[2]/button"
    wait.until(EC.presence_of_element_located((By.XPATH, cookie_button)))
    html_content = driver.page_source
    soup = BeautifulSoup(html_content, 'html.parser')
    cookie_button = driver.find_element(By.XPATH, cookie_button)
    cookie_button.click()

    # Click on the dates button and change the data entry (use JavaScript to change the value of the input field)
    sdate_button_xpath = "/html/body/div/div[5]/div/form/table[1]/tbody/tr[8]/td[3]/table/tbody/tr/td[2]/input"
    sdate_button = driver.find_element(By.XPATH, sdate_button_xpath)
    edate_button_xpath = "/html/body/div/div[5]/div/form/table[1]/tbody/tr[8]/td[3]/table/tbody/tr/td[5]/input"
    edate_button = driver.find_element(By.XPATH, edate_button_xpath)
    sdate = "arguments[0].value = '" + sdate_input  + "';"    # User input
    edate = "arguments[0].value = '" + edate_input  + "';"    # User input
    driver.execute_script(sdate, sdate_button)
    driver.execute_script(edate, edate_button)
        
    # Get the user attention (two beeps) and obligate the user to enter the captcha
    beepfrequency = 550; beepduration  = 350
    winsound.Beep(beepfrequency,beepduration)
    winsound.Beep(beepfrequency,beepduration)
    captcha_text = input("Please enter the captcha text: ")

    # Enter the captcha (use the dynamic user input)
    captcha_xpath = "/html/body/div/div[5]/div/form/table[3]/tbody/tr[1]/td[12]/input"
    captcha_input = driver.find_element(By.XPATH, captcha_xpath)
    captcha_input.send_keys(captcha_text)
    print("Captcha entered")

    # Make the driver wait for the page to load
    wait  = WebDriverWait(driver, 15)
        
    # Click the search button
    search_button_xpath = "/html/body/div/div[5]/div/form/table[3]/tbody/tr[2]/td[12]/table/tbody/tr/td/table/tbody/tr/td[1]/a"
    search_button = driver.find_element(By.XPATH, search_button_xpath)
    search_button.click()
        
    # Get the table in the page
    table_xpath = "/html/body/div/div[5]/div/form/div[2]/table[1]"
    table_element = driver.find_element(By.XPATH, table_xpath)
    table_html = table_element.get_attribute('outerHTML')
    soup = BeautifulSoup(table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    df = pd.DataFrame(table_data) # Convert the extracted data into a pandas DataFrame
    df.columns = df.iloc[0]       # Make the first row the header
    df = df[1:]                   # Remove the first row
    # Store the df in the final data frame
    df_final = pd.concat([df_final, df], ignore_index=True)
    
    # Now get the total number of cases and use that to get the total number of pages
    total_cases_xpath = "/html/body/div/div[5]/div/form/div[2]/table[2]/tbody/tr[1]/td"
    total_cases_element = driver.find_element(By.XPATH, total_cases_xpath)
    total_cases_text = total_cases_element.text
    total_cases_words = total_cases_text.split()   # Split the string into words
    total_cases_num   = int(total_cases_words[-1]) # Get the number of cases
    iter_num = math.ceil(total_cases_num / 20 )    # Total number of iterations

    # Click on the next page button
    nextp_button_xpath = "/html/body/div/div[5]/div/form/div[2]/table[2]/tbody/tr[2]/td[3]/a"
    nextp_button = driver.find_element(By.XPATH, nextp_button_xpath)
    nextp_button.click()

    for i in range(2,iter_num+1):
        print("Currently scrapping page: ", i, " of ", iter_num)
        # Sleep the system one second
        time.sleep(3)

        # Refresh the html content and get the new table
        table_xpath = "/html/body/div/div[5]/div/form/div[2]/table[1]"
        table_element = driver.find_element(By.XPATH, table_xpath)
        table_html = table_element.get_attribute('outerHTML')
        soup = BeautifulSoup(table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
        table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
        df2 = pd.DataFrame(table_data) # Convert the extracted data into a pandas DataFrame
        df2.columns = df2.iloc[0]       # Make the first row the header
        df2 = df2[1:]                   # Remove the first row
        df_final = pd.concat([df_final, df2], ignore_index=True)
        # Test whether to continue or not
        if i < (iter_num):
            # Click on the next page button
            nextp_button_xpath = "/html/body/div/div[5]/div/form/div[2]/table[2]/tbody/tr[2]/td[3]/a"
            nextp_button = driver.find_element(By.XPATH, nextp_button_xpath)
            nextp_button.click()
        else:
            print("Scraping finished")    
    
    # Make the computer speak
    engine.say("Nico he terminado de correr la función") # Insert the message
    engine.runAndWait()                                  # Play the message
    
    # Return the final dataset
    return df_final

# Fn2: get_ocids(procesos_path,descripcion_path) = Get the procurement processes that need to be scrapped
def get_ocids(procesos_path,descripcion_path):
    # 1. Open all the processes and filter the ones that are already finished
    procesos_df = pd.read_csv(procesos_path)                   
    procesos_df = procesos_df[procesos_df['Estado del Proceso'] == '\nFinalizada']

    # 2. Open the processes that have already been scrapped and prepare for a left join
    sc_files = glob.glob(descripcion_path)                 # Get the files in the directory
    df_list = []                                           # Declare an empty dataframe
    for file in sc_files:                                  # Start the loop
        df = pd.read_csv(file)                             # Open the file
        df_list.append(df)                                 # Append the file to the list
    procesos_sc_df = pd.concat(df_list, ignore_index=True) # Concatenate the dfs into one dataframe
    del df_list                                            # Delete the list of dfs to release memory
    mess = "Process already scrapped"                      # Create a message vector
    mess_vector = [mess] * len(procesos_sc_df)             # Create a message vector
    procesos_sc_df['Message'] = mess_vector                # Add the message vector to the dataframe
    procesos_sc_df = procesos_sc_df[['Codigo','Message']]  # Keep only the relevant columns
    procesos_sc_df = procesos_sc_df.rename(columns={'Codigo': 'Código'}) # Rename the column to match the other dataframe
    procesos_sc_df['Código'] = procesos_sc_df['Código'].astype(str) + ' ' # Add a space to the right of the string
   
    # 3. Do a left-join and filter to get only the processes that have not been scrapped
    procesos_df = procesos_df.merge(procesos_sc_df, on='Código', how='left') # Left-join
    procesos_clean_df = procesos_df[procesos_df['Message'].isnull()]         # Filter the processes that have not been scrapped
    # 4. return the clean data frame
    return procesos_clean_df

# Fn3: get_captcha_img = Get the captcha image from the SERCOP page 
def get_captcha_img(driver,wait,captcha_xpath):
    wait.until(EC.presence_of_all_elements_located((By.XPATH, captcha_xpath)))           # Wait until the captcha is load
    html = driver.page_source                                      # Get the HTML content after JS execution and parse it with BS
    soup = BeautifulSoup(html, "html.parser")                      # Parse the HTML content with BeautifulSoup
    captcha_element = driver.find_element(By.XPATH, captcha_xpath) # Get the captcha element    
    location = captcha_element.location                            # Get the location of the element
    size = captcha_element.size                                    # Get the size of the element      
    png = driver.get_screenshot_as_png()                           # Make an screenshot of the page
    img = Image.open(io.BytesIO(png))                              # Use PIL to crop the screenshot to the size of the element
    captcha_img_p = 'C:\\Users\\nicoc\\Downloads\\captcha_new.png' # Path to store the image
    img.save(captcha_img_p)                                        # Save the image
    img2 = Image.open(captcha_img_p)                               # Open the image and crop just the captcha part 
    left = 540                                                     # Left croft coordinates (previous=505)
    top = 745                                                      # Top croft coordinates (previous=740)
    right = 770                                                    # Right croft coordinates (previous=825)
    bottom = 790                                                   # Bottom croft coordinates (previous=785)
    img2 = img2.crop((left, top, right, bottom))                   # Crop the image
    c_img_p = 'C:\\Users\\nicoc\\Downloads\\captcha_new_crop.png'  # Path to store the image
    img2.save(c_img_p) # Image with the captcha saved.             # Save the image
    mess = "Captcha image saved"                                   # Message
    return mess

# Fn4: captcha_by_pass = Get the captcha text using tesseract OCR model
def captcha_by_pass(img_path):
    img2 = Image.open(img_path)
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
    # Preprocess and run OCR on the images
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
    return captcha_text

# End of file