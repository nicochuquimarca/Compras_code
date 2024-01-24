# Scrap SERCOP data

# S0 Preamble: Load packages and set working directory
# Packages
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
# Working directory
wdpath = "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador"
os.chdir(wdpath)
# S0 Preamble end

# Nanonets tutorial
# S1 Set up the WebDriver:
url = "https://www.imdb.com/chart/top/?ref_=nv_mv_250" # url to scrap
response = requests.get(url)                           # send an HTTP request to the url
soup = BeautifulSoup(response.text, "html.parser")     # parse the HTML content of the page
soup # The soup variable stores the entire HTML structureof the web page as a hierarchical object model
#       which can be accessed and manipulated programmatically.
# setup a blank element
movies = [] # Initialize an empty list to store the movie names
for row in soup.select('tbody.lister-list tr'):
 title = row.find('td', class_='titleColumn').find('a').get_text()
 year = row.find('td', class_='titleColumn').find('span', class_='secondaryInfo').get_text()[1:-1]
 rating = row.find('td', class_='ratingColumn imdbRating').find('strong').get_text()
 movies.append([title, year, rating])

# Store the information in a pandas dataframe
df = pd.DataFrame(movies, columns=['title', 'year', 'rating'])






# SERCOP try
sercop_url      = "https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/PC/buscarProceso.cpe?sg=1#"
sercop_response = requests.get(sercop_url)
sercop_soup = BeautifulSoup(sercop_response.text, "html.parser")     # parse the HTML content of the page
# Check the status of the request
if sercop_response.status_code == 200:
    print("SERCOP request successful")
else:
   print("SERCOP request failed")

# Find the table with the specified attributes (you can modify this based on your actual HTML structure)
sercop_table = sercop_soup.find('table', {'width': '100%', 'border': '0'})
   
sercop_table   










# S1 Set up the WebDriver
driver = webdriver.Chrome()
url = "https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/PC/buscarProceso.cpe?sg=1#"
driver.get(url)




