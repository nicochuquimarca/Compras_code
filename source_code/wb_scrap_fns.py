                # Oil Shocks on private sector companies #
                  # SOCE SERCOP web scrapping functions #
# Objective: Build the functions to perform the web scrapping of the SERCOP data 
# Author  : Nicolás Chuquimarca
# version1: 2024-01-23 Get the raw data

# Function List
# Fn1: clean_file = Cleans a given dataset from the Open Purchase Portal in xlsx format

# Packages
import os, time, winsound, math, pyttsx3
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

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