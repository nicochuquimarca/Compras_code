# Selenium tutorial
# Load packs and change the wd
from selenium import webdriver
import os
os.chdir("C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador")

# Set up the WebDriver and open google chrome
driver = webdriver.Chrome()
driver.get("https://www.google.com")

