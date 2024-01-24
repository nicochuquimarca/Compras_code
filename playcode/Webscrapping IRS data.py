# Webscrapping IRS data

# [0] Preamble ----
import os
import pandas as pd
import requests
import time
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys


os.chdir("C:\\Users\\jpare\\Dropbox\\metro")


# open the file in the subfolder (of my working directory) called data the file called RUC_sucursales.csv

df = pd.read_csv("data\\RUC_sucursales.csv")

ruc = 1791984722001

# Set up the WebDriver

driver = webdriver.Chrome()
url = "https://srienlinea.sri.gob.ec/sri-en-linea/SriRucWeb/ConsultaRuc/Consultas/consultaRuc"
driver.get(url)

# wait for the page to load
wait = WebDriverWait(driver, 30)
input_box_xpath = '/html/body/sri-root/div/div[2]/div/div/sri-consulta-ruc-web-app/div/sri-ruta-ruc/div[2]/div[1]/div[6]/div[2]/div/div[1]/div/div/div/sri-campo-ruc/form/div/div[2]/input'
wait.until(EC.presence_of_element_located((By.XPATH, input_box_xpath)))

# Get the HTML content after JS execution
html_content = driver.page_source

# Use BS to parse the HTML
soup = BeautifulSoup(html_content, "html.parser")

# Find and interact with the input box using Selenium
input_box = driver.find_element(By.XPATH, input_box_xpath)

## Set the value
input_box.clear()
input_box.send_keys(ruc)

# consult button
time.sleep(7)
consult_button_xpath = '/html/body/sri-root/div/div[2]/div/div/sri-consulta-ruc-web-app/div/sri-ruta-ruc/div[2]/div[1]/div[6]/div[2]/div/div[2]/div/button/span'
wait.until(EC.presence_of_element_located((By.XPATH, consult_button_xpath)))
consult_button = driver.find_element(By.XPATH, consult_button_xpath)
consult_button.click()

# wait for the page to load
establishments_button_xpath = '/html/body/sri-root/div/div[2]/div/div/sri-consulta-ruc-web-app/div/sri-ruta-ruc/div[2]/div[3]/div[1]/div[2]/div/div[4]/button'
wait.until(EC.presence_of_element_located((By.XPATH, establishments_button_xpath)))

# Click the button called 'mostrar establecimientos'
establishments_button = driver.find_element(By.XPATH, establishments_button_xpath)
establishments_button.click()

# Wait for the first table to appear (establecimiento matriz)
wait.until(EC.presence_of_element_located((By.XPATH, '/html/body/sri-root/div/div[2]/div/div/sri-consulta-ruc-web-app/div/sri-ruta-ruc/div[2]/div[3]/div[2]/div/div/div[3]/sri-listar-establecimientos/div[4]/div/p-datatable')))

# Extract data from the table
first_table = driver.find_element(By.XPATH, '/html/body/sri-root/div/div[2]/div/div/sri-consulta-ruc-web-app/div/sri-ruta-ruc/div[2]/div[3]/div[2]/div/div/div[3]/sri-listar-establecimientos/div[4]/div/p-datatable')
table_data = []
rows = first_table.find_elements(By.XPATH, './div/div/table/tbody/tr')

for row in rows:
    row_data = [cell.text.strip() for cell in row.find_elements(By.XPATH, './td')]
    table_data.append(row_data)

columns = ['Numero', 'NombreComercial', 'Ubicacion', 'Estado']  # Replace with actual column names
df_first_table = pd.DataFrame(table_data, columns=columns)

print(df_first_table)


driver.quit()


