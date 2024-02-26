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
# Fn3: delete_cropped_captchas(cropped_captchas_path) = Delete previous cropped captchas
# Fn4: get_captcha_img = Get the captcha image from the SERCOP page
# Fn5: captcha_by_pass = Get the captcha text using tesseract OCR model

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
    procesos_df = procesos_df[procesos_df['Message'].isnull()]         # Filter the processes that have not been scrapped
    
    # 4. Do another left-join to delete all the ghosts ocids in the dataframes
    ghosts_ocids = ["MCBS-SC-0023--2012 ","MCO-EEA--Z-001-2012 "] # List of ghost ocids
    ghosts_mess  = "Ghost ocids"                                  # Message to be added to the dataframe
    ghosts_messv = [ghosts_mess] * len(ghosts_ocids)              # Vector of messages
    ghosts_df    = pd.DataFrame({'Código':ghosts_ocids ,          # Create a dataframe
                                 'GMessage': ghosts_messv})       # Create a dataframe
    procesos_df = procesos_df.merge(ghosts_df, on='Código', how='left') # Left-join
    procesos_clean_df = procesos_df[procesos_df['GMessage'].isnull()] # Filter the processes that have not been scrapped

    # 5. return the clean data frame
    return procesos_clean_df

# Fn3: delete_cropped_captchas(cropped_captchas_path) = Delete previous cropped captchas
def delete_cropped_captchas(cropped_captchas_path):
    files_to_delete = glob.glob(cropped_captchas_path) # List all files in folder (to be deleted)
    for file_path in files_to_delete:                  # Delete each file itereatively
        os.remove(file_path)                           # Remove the file
    mess = "Previous cropped captchas deleted"         # Return a message
    return mess

# Fn4: get_captcha_img = Get the captcha image from the SERCOP page 
def get_captcha_img(driver,wait,captcha_xpath):
    # Save the whole screen and the captcha
    wait.until(EC.presence_of_all_elements_located((By.XPATH, captcha_xpath)))           # Wait until the captcha is load
    html = driver.page_source                                      # Get the HTML content after JS execution and parse it with BS
    soup = BeautifulSoup(html, "html.parser")                      # Parse the HTML content with BeautifulSoup
    captcha_element = driver.find_element(By.XPATH, captcha_xpath) # Get the captcha element    
    location = captcha_element.location                            # Get the location of the element
    size = captcha_element.size                                    # Get the size of the element      
    png = driver.get_screenshot_as_png()                           # Make an screenshot of the page
    img = Image.open(io.BytesIO(png))                              # Use PIL to crop the screenshot to the size of the element
    #captcha_img_p = 'C:\\Users\\nicoc\\Downloads\\captcha_new.png'# Path to store the image (previous path)
    cp = "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\current\\captcha_new.png"
    captcha_img_p = cp                                             # Path to store the image 
    img.save(captcha_img_p)                                        # Save the image
    img2 = Image.open(captcha_img_p)                               # Open the image and crop just the captcha part 
    left = 540                                                     # Left croft coordinates (previous=505)
    top = 745                                                      # Top croft coordinates (previous=740)
    right = 770                                                    # Right croft coordinates (previous=825)
    bottom = 790                                                   # Bottom croft coordinates (previous=785)
    img2 = img2.crop((left, top, right, bottom))                   # Crop the image
    c_img_p = 'C:\\Users\\nicoc\\Downloads\\captcha_new_crop.png'  # Path to store the image
    cp2 = "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\current\\captcha_new_crop.png"
    c_img_p = cp2                                                  # Path to store the image
    img2.save(c_img_p)                                             # Save the image
    # Save historic captchas in order to train the model in the future
    hcaptchas_path = "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\historic\\*.png"
    hcaptchas_files = glob.glob(hcaptchas_path)                    # Get the files in the historic directory
    hcaptchas_last10chars = [file[-10:] for file in hcaptchas_files]              # Get the last 10 characters of the file
    hcaptchas_files_last_iter  = [file[:+6]  for file in hcaptchas_last10chars]   # Get the first 6 characters of the last 10 characters
    hcaptchas_files_last_iter = [int(elem) for elem in hcaptchas_files_last_iter] # Convert the elements to integers
    last_iter = max(hcaptchas_files_last_iter)                     # Get the maximum element
    current_iter = last_iter + 1                                   # Get the next element
    current_iter_text = str(current_iter)                          # Convert the element to string
    clen = len(current_iter_text)                                  # Get the length of the string
    if clen == 1:                                                  # If the length is 1
        cp3 = "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\historic\\captcha_new_crop_00000" + current_iter_text + ".png"
    if clen == 2:                                                  # If the length is 2                                             
        cp3 = "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\historic\\captcha_new_crop_0000" + current_iter_text + ".png"
    if clen == 3:                                                  # If the length is 3
        cp3 = "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\historic\\captcha_new_crop_000" + current_iter_text + ".png"
    if clen == 4:                                                  # If the length is 4
        cp3 = "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\historic\\captcha_new_crop_00" + current_iter_text + ".png"
    c_img_p2 = cp3                                                 # Path to store the historic image
    img2.save(c_img_p2)                                            # Save the image
    # Optimal captcha cropping and slicing
    cropped_captchas_path = "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\current\\individually_cropped\\*.png"
    dprev_caps = delete_cropped_captchas(cropped_captchas_path)    # Delete previous cropped captchas
    print(dprev_caps)                                              # Inform the user by printing a message                         
    img3 = cv2.imread(c_img_p)                                     # Open the image
    img4 = cv2.imread(c_img_p)                                     # Open the image (the one which is going to be actually cropped)
    img3 = cv2.cvtColor(img3, cv2.COLOR_BGR2GRAY)                  # Change the image to grey scale
    _, img3 = cv2.threshold(img3, 45, 255, cv2.THRESH_BINARY)      # Make it binary
    col_sums = np.sum(img3 == 0, axis=0)                           # Get the number of black (0) pixels in each column of the image
    reversed_col_sums = col_sums[::-1]                             # Reverse col_sums to get the first non-zero value from the right
    bool_array = reversed_col_sums > 4                             # Create a boolean array where True represents positions with value > 4
    index = np.argmax(bool_array)                                  # Get the index of the first True value
    cropped_img = img4[1:45,1:230-index]                           # crop the image discarting the white right side
    cp4 = "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\current\\captcha_new_crop2.png"
    cv2.imwrite(cp4, cropped_img)                                  # Save the image
    cropped_img_tpixels = 230 - index                              # Get the total number of pixels in the cropped image
    if cropped_img_tpixels <= 135:                                 # 5 pieces given a pixel range
       num_pieces = 5                                              # Number of pieces
    elif cropped_img_tpixels > 135 and cropped_img_tpixels <= 168: # 6 pieces given a pixel range
         num_pieces = 6                                            # Number of pieces
    elif cropped_img_tpixels > 168 and cropped_img_tpixels <= 190: # 7 pieces given a pixel range
         num_pieces = 7                                            # Number of pieces
    elif cropped_img_tpixels > 190 and cropped_img_tpixels <= 230: # 8 pieces given a pixel range
         num_pieces = 8                                            # Number of pieces
    cropp_imgsp= "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\current\\individually_cropped\\" # Path to store the cropped images
    if num_pieces==5:                                              # 5 pieces
       print("Divide captcha in 5 pieces")                         # Print a message to the user
       p1ub = math.ceil(cropped_img_tpixels/5)                     # Piece 1 upper bound 
       if 5*p1ub > cropped_img_tpixels:                            # Piece 5 upper bound, when the division is not exact
          upper_b = cropped_img_tpixels                            # Upper bound for the last piece
       else:                                                       # Piece 5 upper bound, when the division is exact
          upper_b = 5*cropped_img_tpixels                          # Upper bound for the last piece
       cropped_img1 = cropped_img[1:45,1:p1ub]                     # Crop the image discarting the white right side
       cropped_img2 = cropped_img[1:45,p1ub:2*p1ub]                # Crop the image discarting the white right side
       cropped_img3 = cropped_img[1:45,2*p1ub:3*p1ub]              # Crop the image discarting the white right side
       cropped_img4 = cropped_img[1:45,3*p1ub:4*p1ub]              # Crop the image discarting the white right side
       cropped_img5 = cropped_img[1:45,4*p1ub:upper_b]             # Crop the image discarting the white right side
       cv2.imwrite(cropp_imgsp+"cropped_img1.png", cropped_img1)   # Save the image1
       cv2.imwrite(cropp_imgsp+"cropped_img2.png", cropped_img2)   # Save the image2
       cv2.imwrite(cropp_imgsp+"cropped_img3.png", cropped_img3)   # Save the image3
       cv2.imwrite(cropp_imgsp+"cropped_img4.png", cropped_img4)   # Save the image4
       cv2.imwrite(cropp_imgsp+"cropped_img5.png", cropped_img5)   # Save the image5
    elif num_pieces==6:                                            # 6 pieces
         print("Divide captcha in 6 pieces")                       # Print a message to the user
         p1ub = math.ceil(cropped_img_tpixels/6)                   # Piece 1 upper bound 
         if 6*p1ub > cropped_img_tpixels:                          # Piece 6 upper bound, when the division is not exact
            upper_b = cropped_img_tpixels                          # Upper bound for the last piece
         else:                                                     # Piece 6 upper bound, when the division is exact
            upper_b = 6*cropped_img_tpixels                        # Upper bound for the last piece
         cropped_img1 = cropped_img[1:45,1:p1ub]                   # Crop the image discarting the white right side
         cropped_img2 = cropped_img[1:45,p1ub:2*p1ub]              # Crop the image discarting the white right side
         cropped_img3 = cropped_img[1:45,2*p1ub:3*p1ub]            # Crop the image discarting the white right side
         cropped_img4 = cropped_img[1:45,3*p1ub:4*p1ub]            # Crop the image discarting the white right side
         cropped_img5 = cropped_img[1:45,4*p1ub:5*p1ub]            # Crop the image discarting the white right side
         cropped_img6 = cropped_img[1:45,5*p1ub:upper_b]           # Crop the image discarting the white right side
         cv2.imwrite(cropp_imgsp+"cropped_img1.png", cropped_img1) # Save the image1
         cv2.imwrite(cropp_imgsp+"cropped_img2.png", cropped_img2) # Save the image2
         cv2.imwrite(cropp_imgsp+"cropped_img3.png", cropped_img3) # Save the image3
         cv2.imwrite(cropp_imgsp+"cropped_img4.png", cropped_img4) # Save the image4
         cv2.imwrite(cropp_imgsp+"cropped_img5.png", cropped_img5) # Save the image5
         cv2.imwrite(cropp_imgsp+"cropped_img6.png", cropped_img6) # Save the image6
    elif num_pieces==7:                                            # 7 pieces
         print("Divide captcha in 7 pieces")                       # Print a message to the user
         p1ub = math.ceil(cropped_img_tpixels/7)                   # Piece 1 upper bound 
         if 7*p1ub > cropped_img_tpixels:                          # Piece 7 upper bound, when the division is not exact
            upper_b = cropped_img_tpixels                          # Upper bound for the last piece
         else:                                                     # Piece 7 upper bound, when the division is exact
            upper_b = 7*cropped_img_tpixels                        # Upper bound for the last piece
         cropped_img1 = cropped_img[1:45,1:p1ub]                   # Crop the image discarting the white right side
         cropped_img2 = cropped_img[1:45,p1ub:2*p1ub]              # Crop the image discarting the white right side
         cropped_img3 = cropped_img[1:45,2*p1ub:3*p1ub]            # Crop the image discarting the white right side
         cropped_img4 = cropped_img[1:45,3*p1ub:4*p1ub]            # Crop the image discarting the white right side
         cropped_img5 = cropped_img[1:45,4*p1ub:5*p1ub]            # Crop the image discarting the white right side
         cropped_img6 = cropped_img[1:45,5*p1ub:6*p1ub]            # Crop the image discarting the white right side
         cropped_img7 = cropped_img[1:45,6*p1ub:upper_b]           # Crop the image discarting the white right side
         cv2.imwrite(cropp_imgsp+"cropped_img1.png", cropped_img1) # Save the image1
         cv2.imwrite(cropp_imgsp+"cropped_img2.png", cropped_img2) # Save the image2
         cv2.imwrite(cropp_imgsp+"cropped_img3.png", cropped_img3) # Save the image3
         cv2.imwrite(cropp_imgsp+"cropped_img4.png", cropped_img4) # Save the image4
         cv2.imwrite(cropp_imgsp+"cropped_img5.png", cropped_img5) # Save the image5
         cv2.imwrite(cropp_imgsp+"cropped_img6.png", cropped_img6) # Save the image6
         cv2.imwrite(cropp_imgsp+"cropped_img7.png", cropped_img7) # Save the image6
    elif num_pieces==8:                                            # 8 pieces    
         print("Divide captcha in 8 pieces")                       # Print a message to the user
         p1ub = math.ceil(cropped_img_tpixels/8)                   # Piece 1 upper bound 
         if 8*p1ub > cropped_img_tpixels:                          # Piece 8 upper bound, when the division is not exact
            upper_b = cropped_img_tpixels                          # Upper bound for the last piece
         else:                                                     # Piece 8 upper bound, when the division is exact
            upper_b = 8*cropped_img_tpixels                        # Upper bound for the last piece
         cropped_img1 = cropped_img[1:45,1:p1ub]                   # Crop the image discarting the white right side
         cropped_img2 = cropped_img[1:45,p1ub:2*p1ub]              # Crop the image discarting the white right side
         cropped_img3 = cropped_img[1:45,2*p1ub:3*p1ub]            # Crop the image discarting the white right side
         cropped_img4 = cropped_img[1:45,3*p1ub:4*p1ub]            # Crop the image discarting the white right side
         cropped_img5 = cropped_img[1:45,4*p1ub:5*p1ub]            # Crop the image discarting the white right side
         cropped_img6 = cropped_img[1:45,5*p1ub:6*p1ub]            # Crop the image discarting the white right side
         cropped_img7 = cropped_img[1:45,6*p1ub:7*p1ub]            # Crop the image discarting the white right side
         cropped_img8 = cropped_img[1:45,7*p1ub:upper_b]           # Crop the image discarting the white right side
         cv2.imwrite(cropp_imgsp+"cropped_img1.png", cropped_img1) # Save the image1
         cv2.imwrite(cropp_imgsp+"cropped_img2.png", cropped_img2) # Save the image2
         cv2.imwrite(cropp_imgsp+"cropped_img3.png", cropped_img3) # Save the image3
         cv2.imwrite(cropp_imgsp+"cropped_img4.png", cropped_img4) # Save the image4
         cv2.imwrite(cropp_imgsp+"cropped_img5.png", cropped_img5) # Save the image5
         cv2.imwrite(cropp_imgsp+"cropped_img6.png", cropped_img6) # Save the image6
         cv2.imwrite(cropp_imgsp+"cropped_img7.png", cropped_img7) # Save the image7
         cv2.imwrite(cropp_imgsp+"cropped_img8.png", cropped_img8) # Save the image8
    mess = "Current and historic captcha images saved"             # Message
    print(mess)
    return num_pieces

# Fn5: captcha_by_pass = Get the captcha text using tesseract OCR model
def captcha_by_pass(num_pieces):
    if num_pieces == 5:
       vsize = 5
    elif num_pieces == 6:
         vsize = 6
    elif num_pieces == 7:
         vsize = 7
    elif num_pieces == 8:
         vsize = 8
    # Create the vector that will store the captcha text
    captcha_text_v = [None] * vsize
    pytesseract.pytesseract.tesseract_cmd = r'C:/Program Files/Tesseract-OCR/tesseract.exe' # Call the OCR engine
    config = r'--oem 3 --psm 10 -l eng -c tessedit_char_whitelist=0123456789abcdefghijklmnopqrstuvwxyz'
    # Preprocess and run OCR on the images
    for p in range(1, vsize+1):
        img_num = str(p)
        img_p_path = 'C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\captchas\\current\\individually_cropped\\cropped_img'+ img_num +'.png'
        img_p = cv2.imread(img_p_path)   # Open the image
        img_p = cv2.cvtColor(img_p, cv2.COLOR_BGR2GRAY) # Convert the image to grayscale
        _, img_p = cv2.threshold(img_p,70, 255, cv2.THRESH_BINARY) # Make it binary
        img_p = cv2.resize(img_p, None, fx=10, fy=10, interpolation=cv2.INTER_CUBIC) # Resize the image
        dkernel = np.ones((3, 3), np.uint8)  # Dilate to delete lines
        kernel2 = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        #img_p = cv2.dilate(img_p,dkernel, iterations=7)
        img_p = cv2.dilate(img_p,kernel2, iterations=1)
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