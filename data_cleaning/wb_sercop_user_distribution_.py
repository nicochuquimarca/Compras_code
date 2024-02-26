                # Oil Shocks on private sector companies #
# SOCE SERCOP web scrapping: Individual proccess scrap #
# Objective: SERCOP data web scrapping 
# Author   : Nicolás Chuquimarca

# Distribute the process to 10 users #
# Date of distribution: 2024-02-23   #

# 0. Packages and working directory
import os, time, winsound, math, pyttsx3, glob, requests, io, cv2, pandas as pd, numpy as np
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import NoSuchElementException      # Use the try & except to handle the selenium exceptions
from selenium.common.exceptions import TimeoutException            # Use the try & except to handle the selenium exceptions
from PIL import Image, ImageFilter, ImageOps, ImageEnhance
from pytesseract import image_to_string
from pytesseract import Output
import pytesseract
os.chdir("C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\Compras_code\\source_code")
import wb_scrap_fns
pd.set_option('display.max_columns', None)  # Show all the columns in a df
os.chdir("C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador")

# 2. Prepare the ocids for the loop
procesos_path     = "data\\final\\sercop_12_14\\procesos.csv"
descripcion_path  = "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\descripcion\\*.csv"
procesos_clean_df = wb_scrap_fns.get_ocids(procesos_path,descripcion_path)
ocids_fechas_df    = procesos_clean_df
ocids_fechas_df['AnioMes'] = procesos_clean_df['Fecha de Publicación'].str.slice(1, 8)
ocids_fechas_df.drop('Message',axis=1,inplace=True)

ocids_fechas_df_user1 = ocids_fechas_df[(ocids_fechas_df['AnioMes'] == '2012-01') | 
                                        (ocids_fechas_df['AnioMes'] == '2012-02') |
                                        (ocids_fechas_df['AnioMes'] == '2012-03') |
                                        (ocids_fechas_df['AnioMes'] == '2012-04') ]

ocids_fechas_df_user2 = ocids_fechas_df[(ocids_fechas_df['AnioMes'] == '2012-05') |
                                        (ocids_fechas_df['AnioMes'] == '2012-06') | 
                                        (ocids_fechas_df['AnioMes'] == '2012-07') |
                                        (ocids_fechas_df['AnioMes'] == '2012-08') ]

ocids_fechas_df_user3 = ocids_fechas_df[(ocids_fechas_df['AnioMes'] == '2012-09') |
                                        (ocids_fechas_df['AnioMes'] == '2012-10') | 
                                        (ocids_fechas_df['AnioMes'] == '2012-11') |
                                        (ocids_fechas_df['AnioMes'] == '2012-12') ]

ocids_fechas_df_user4 = ocids_fechas_df[(ocids_fechas_df['AnioMes'] == '2013-01') |
                                        (ocids_fechas_df['AnioMes'] == '2013-02') | 
                                        (ocids_fechas_df['AnioMes'] == '2013-03') |
                                        (ocids_fechas_df['AnioMes'] == '2013-04') ]

ocids_fechas_df_user5 = ocids_fechas_df[(ocids_fechas_df['AnioMes'] == '2013-05') |
                                        (ocids_fechas_df['AnioMes'] == '2013-06') | 
                                        (ocids_fechas_df['AnioMes'] == '2013-07') |
                                        (ocids_fechas_df['AnioMes'] == '2013-08') ]

ocids_fechas_df_user6 = ocids_fechas_df[(ocids_fechas_df['AnioMes'] == '2013-09') |
                                        (ocids_fechas_df['AnioMes'] == '2013-10') | 
                                        (ocids_fechas_df['AnioMes'] == '2013-11') |
                                        (ocids_fechas_df['AnioMes'] == '2013-12') ]

ocids_fechas_df_user7 = ocids_fechas_df[(ocids_fechas_df['AnioMes'] == '2014-01') |
                                        (ocids_fechas_df['AnioMes'] == '2014-02') | 
                                        (ocids_fechas_df['AnioMes'] == '2014-03') |
                                        (ocids_fechas_df['AnioMes'] == '2014-04') ]

ocids_fechas_df_user8 = ocids_fechas_df[(ocids_fechas_df['AnioMes'] == '2014-05') |
                                        (ocids_fechas_df['AnioMes'] == '2014-06') | 
                                        (ocids_fechas_df['AnioMes'] == '2014-07') |
                                        (ocids_fechas_df['AnioMes'] == '2014-08') ]

ocids_fechas_df_user9 = ocids_fechas_df[(ocids_fechas_df['AnioMes'] == '2014-09') |
                                        (ocids_fechas_df['AnioMes'] == '2014-10') | 
                                        (ocids_fechas_df['AnioMes'] == '2014-11') |
                                        (ocids_fechas_df['AnioMes'] == '2014-12') ]

for i in range(1,10):
    df_name = 'ocids_fechas_df_user' + str(i)
    unique_values = globals()[df_name]['AnioMes'].unique()
    print(unique_values)

# Save each df as a csv file in the One Drive folder that will be distributed to the users
folder_path = "C:\\Users\\nicoc\\OneDrive - Universidad San Francisco de Quito\\SERCOP_data_cleaning\\data\\procesos"
for i in range(1,10):
    df_name = 'ocids_fechas_df_user' + str(i)
    globals()[df_name].to_csv(folder_path + "\\ocids_fechas_df_user" + str(i) + ".csv", index=False)
    print("ocids_fechas_df_user" + str(i) + ".csv has been saved")