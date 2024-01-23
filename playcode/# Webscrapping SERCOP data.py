# Scrap SERCOP data
# Continue learning. For now back to the prior stage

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

# S1 Set up the WebDriver
driver = webdriver.Chrome()
url = "https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/PC/buscarProceso.cpe?sg=1#"
driver.get(url)




