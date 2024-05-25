                # Oil Shocks on private sector companies #
                      # SOCE SERCOP web scrapping robot 1 #
# Objective: SERCOP data web scrapping 
# Author   : Nicolás Chuquimarca

# 0. Packages and working directory
import os, time, winsound, math, pyttsx3
os.chdir("C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\Compras_code\\source_code")
import wb_scrap_fns
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
os.chdir("C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador")

# 1. Call the function and store the data
sdate="2012-06-01"
edate="2012-06-30"
fdf = wb_scrap_fns.SERCOP_web_scrap(sdate_input=sdate,edate_input=edate)
file_name = "data\\raw\\sercop_SOCE\\procesos_rcheck2\\data_" + sdate + "_" + edate + ".csv" 
fdf.to_csv(file_name, index=False)