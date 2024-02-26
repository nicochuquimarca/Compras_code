                # Oil Shocks on private sector companies #
                      # SOCE SERCOP web scrapping #
# Objective: SERCOP data 
# Author  : Nicolás Chuquimarca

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
# This script will scrap the 2014 year data
fdf = wb_scrap_fns.SERCOP_web_scrap(sdate_input="2012-09-01",edate_input="2012-09-30")
fdf.to_csv("data\\raw\\sercop_SOCE\\procesos_rcheck\\data_2012_09.csv", index=False)