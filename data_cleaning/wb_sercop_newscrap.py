                # Oil Shocks on private sector companies #
# SOCE SERCOP web scrapping: Individual procces scrap #
# Objective: SERCOP data web scrapping 
# Author   : Nicolás Chuquimarca

# List of pending job: 
# 1. This is ready, use the pytesseract tool to get the captchas!! Program this nooow!! 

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

# 1. Global dataframes and parameters
sleep_time                            = 0.5             # Time to wait for the page to load
descripcion_global_df                 = pd.DataFrame()  # descripcion global dataframe
fechas_global_df                      = pd.DataFrame()  # fecha global dataframe
resumen_invitaciones_global_df        = pd.DataFrame()  # resumen invitaciones global dataframe
ver_invitaciones_global_df            = pd.DataFrame()  # ver invitaciones global dataframe
ver_invitaciones_sinversa_global_df   = pd.DataFrame()  # ver invitaciones from subasta inversa dataframe
productos_global_df                   = pd.DataFrame()  # productos global dataframe
calificacion_global_df                = pd.DataFrame()  # calificacion global dataframe
award_global_df                       = pd.DataFrame()  # award global dataframe
award2_global_df                      = pd.DataFrame()  # award2 global dataframe
contract_global_df                    = pd.DataFrame()  # contract global dataframe
contract2_global_df                   = pd.DataFrame()  # contract2 global dataframe
respuesta_aceptacion_global_df        = pd.DataFrame()  # respuesta aceptacion global dataframe

# 2. Prepare the ocids for the loop
procesos_path     = "data\\final\\sercop_12_14\\procesos.csv"
descripcion_path  = "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\descripcion\\*.csv"
procesos_clean_df = wb_scrap_fns.get_ocids(procesos_path,descripcion_path)
ocids             = procesos_clean_df['Código'].tolist()                # ocid vector for the loop
ocids_fechas      = procesos_clean_df['Fecha de Publicación'].tolist()  # dates loop for the loop
num_iters         = len(ocids)                                          # Number of iterations for the loop

# 3. Define the sub-functions and the main function to perform the web scrapping
# Sub functions 
# tipo_contratacion = "Cotización"
def SERCOP_cotizacion_web_scrap(driver,wait,ocid):
    global fechas_global_df, resumen_invitaciones_global_df
    global productos_global_df, calificacion_global_df, award_global_df, contract_global_df
    global respuesta_aceptacion_global_df

    # Get the dates information (click on the dates button)
    fechas_button_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[2]/a"
    fechas_button_element = driver.find_element(By.XPATH, fechas_button_xpath)
    fechas_button_element.click()
    # Wait fot the page to load 
    time.sleep(sleep_time)
    # Get the dates information (extract the table)
    fechas_table_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]"
    wait.until(EC.presence_of_element_located((By.XPATH, fechas_table_xpath))) # Wait untile the table is load
    fechas_table_element = driver.find_element(By.XPATH, fechas_table_xpath)
    fechas_table_html = fechas_table_element.get_attribute('outerHTML')
    soup = BeautifulSoup(fechas_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    fechas_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    fechas_df = pd.DataFrame(fechas_table_data)   # Convert the extracted data into a pandas DataFrame
    fechas_df.columns = ['Fecha','ComentarioFecha']
    fechas_df_nrows = fechas_df.shape[0]

    # Get the types of dates depeding on the type of procurement process
    if fechas_df_nrows == 6:
       fechas_col1 = ['FechadePublicacion',     'FechaLimitedePreguntas',
                      'FechaLimitedeRespuestas','FechaLimitedePropuestas',
                      'FechaAperturadeOfertas', 'FechaEstimadadeAdjudicacion']
    if fechas_df_nrows == 8:
       fechas_col1 = ['FechadePublicacion',     'FechaLimitedePreguntas',
                      'FechaLimitedeRespuestas','FechaLimitedePropuestas',
                      'FechaAperturadeOfertas', 'FechaLimiteSolicitarConvalidacion',
                      'FechaLimiteRespuestaConvalidacion','FechaEstimadadeAdjudicacion']
    ocid_vector = [ocid] * len(fechas_df)
    fechas_df['TipoFecha'] = fechas_col1
    fechas_df['Codigo'] = ocid_vector
    fechas_df = fechas_df[['Codigo','TipoFecha', 'Fecha', 'ComentarioFecha']]
    fechas_global_df = pd.concat([fechas_global_df, fechas_df], ignore_index=True, axis=0) # Store the df in the final data frame

   # Tenderers summary
    resumen_invitaciones_button_xpath ="/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[3]/a"
    resumen_invitaciones_element = driver.find_element(By.XPATH, resumen_invitaciones_button_xpath)
    resumen_invitaciones_element.click()
    # Wait fot the page to load 
    time.sleep(sleep_time)
    # Get the tendereers summary table
    resumen_invitaciones_table_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]/tbody/tr/td/table/tbody"
    wait.until(EC.presence_of_element_located((By.XPATH, resumen_invitaciones_table_xpath))) # Wait untile the table is loaded
    resumen_invitacione_table_element = driver.find_element(By.XPATH, resumen_invitaciones_table_xpath)
    resumen_invitaciones_table_html = resumen_invitacione_table_element.get_attribute('outerHTML')
    soup = BeautifulSoup(resumen_invitaciones_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    resumen_invitaciones_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    resumen_invitaciones_df = pd.DataFrame(resumen_invitaciones_table_data)   # Convert the extracted data into a pandas DataFrame
    resumen_invitaciones_df.columns = ['Nro','FechaInvitacion',
                                    'FechaAutoInvitacion',
                                    'Proveedor','Localidad']
    ocid_vector = [ocid] * len(resumen_invitaciones_df)
    resumen_invitaciones_df['Codigo'] = ocid_vector
    resumen_invitaciones_df = resumen_invitaciones_df[['Codigo',
                                    'Nro','FechaInvitacion',
                                      'FechaAutoInvitacion',
                                      'Proveedor','Localidad']]
    resumen_invitaciones_global_df = pd.concat([resumen_invitaciones_global_df, resumen_invitaciones_df], ignore_index=True, axis=0) # Store the df in the final data frame
    
    # Get the product information (click on the product button)
    productos_button_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[4]/a"
    productos_button_element = driver.find_element(By.XPATH, productos_button_xpath)
    productos_button_element.click()

    # Wait fot the page to load
    time.sleep(sleep_time)

    # Get the product information (extract the table)
    productos_table_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]/tbody"
    wait.until(EC.presence_of_element_located((By.XPATH, productos_table_xpath))) # Wait untile the table is load
    productos_table_element = driver.find_element(By.XPATH, productos_table_xpath)
    productos_table_html = productos_table_element.get_attribute('outerHTML')
    soup = BeautifulSoup(productos_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    productos_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    productos_df = pd.DataFrame(productos_table_data)   # Convert the extracted data into a pandas DataFrame
    productos_df.columns = ['Categoria','BienServicio','Cant','UnidadMedida',
                            'PrecioRefUnitario','Subtotal']
    ocid_vector = [ocid] * len(productos_df)
    productos_df['Codigo'] = ocid_vector
    productos_df = productos_df[['Codigo','Categoria',
                                'BienServicio','Cant',
                                    'UnidadMedida','PrecioRefUnitario',
                                    'Subtotal']]
    productos_global_df = pd.concat([productos_global_df, productos_df], ignore_index=True, axis=0) # Store the df in the final data frame

    # Get the qualification information (click on the qualification button)
    calificacion_button_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[5]/a"
    calificacion_button_element = driver.find_element(By.XPATH, calificacion_button_xpath)
    calificacion_button_element.click()

    # Wait fot the page to load
    time.sleep(sleep_time)

    # Get the qualification information (extract the table)
    calificacion_table_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]"
    wait.until(EC.presence_of_element_located((By.XPATH, calificacion_table_xpath))) # Wait untile the table is load
    calificacion_table_element = driver.find_element(By.XPATH, calificacion_table_xpath)
    calificacion_table_html = calificacion_table_element.get_attribute('outerHTML')
    soup = BeautifulSoup(calificacion_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    calificacion_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    calificacion_df = pd.DataFrame(calificacion_table_data)   # Convert the extracted data into a pandas DataFrame
    calificacion_df = calificacion_df.dropna(how='all') # drop NA rows for all columns
    calificacion_df.columns = ['Parametro','Parametro','Procentaje']
    ocid_vector = [ocid] * len(calificacion_df)
    calificacion_df['Codigo'] = ocid_vector
    calificacion_df = calificacion_df[['Codigo','Parametro',
                                    'Parametro','Procentaje']]
    calificacion_global_df = pd.concat([calificacion_global_df, calificacion_df], ignore_index=True, axis=0) # Store the df in the final data frame

    # Check if there is a contract button
    try:
        # Contract summary information (click on the contract summary button)
        contract_button_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[1]/div/div/div/ul[2]/li/ul/li/a"
        contract_button_element = driver.find_element(By.XPATH, contract_button_xpath)
        contract_button_element.click()
        # Wait fot the page to load
        time.sleep(sleep_time)
        # award information (extract the table)
        award_table_xpath = "/html/body/div/div[5]/div/form/table/tbody/tr[15]/td"
        wait.until(EC.presence_of_element_located((By.XPATH, award_table_xpath))) # Wait untile the table is load
        award_table_element = driver.find_element(By.XPATH, award_table_xpath)
        award_table_html = award_table_element.get_attribute('outerHTML')
        soup = BeautifulSoup(award_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
        award_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
        award_df = pd.DataFrame(award_table_data)   # Convert the extracted data into a pandas DataFrame
        award_df.columns = award_df.iloc[0] # Set the first row as header
        award_df = award_df.iloc[1:] # Remove the first row
        ocid_vector = [ocid] * len(award_df)
        award_df['Codigo'] = ocid_vector
        column_names = {"#":"Num","RUC":"RUC","Nombre del Adjudicatario":"NombreAdjudicatario",
                        "Fecha de Adjudicación":"FechaAdjudicacion",
                    "Monto de Adjudicación($)":"MontoAdjudicacion","Codigo":"Codigo"}
        award_df = award_df.rename(columns=column_names)
        award_df = award_df[["Codigo","Num","RUC","NombreAdjudicatario","FechaAdjudicacion",
                        "MontoAdjudicacion"]]
        award_global_df = pd.concat([award_global_df, award_df], ignore_index=True, axis=0) # Store the df in the final data frame
        # contract information (extract the table)
        contract_table_xpath = "/html/body/div/div[5]/div/form/table/tbody/tr[18]/td/table/tbody/tr[3]"
        contract_table_element = driver.find_element(By.XPATH, contract_table_xpath)
        contract_table_html = contract_table_element.get_attribute('outerHTML')
        soup = BeautifulSoup(contract_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
        contract_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
        contract_df = pd.DataFrame(contract_table_data)   # Convert the extracted data into a pandas DataFrame
        contract_df.columns = ['Num','RUC','RazonSocial','MontoContractual','PlazoContractual',
                        'PlazoContraEntrega','RenunciaAnticipo','AnticipoPorcentaje',
                                'AnticipoValor','ContratoInicia','FechaSuscripcionContrato',
                                'FechaNotificacionAnticipo','FechaOtraCondicion',
                                'NumeroEntregasParciales','FechaTerminacionContrato',
                                'AdministradorContrato']
        ocid_vector = [ocid] * len(contract_df)
        contract_df['Codigo'] = ocid_vector
        contract_df = contract_df[['Codigo','Num','RUC','RazonSocial','MontoContractual',
              'PlazoContractual','PlazoContraEntrega','RenunciaAnticipo',
                  'AnticipoPorcentaje','AnticipoValor','ContratoInicia',
                    'FechaSuscripcionContrato','FechaNotificacionAnticipo',
                    'FechaOtraCondicion','NumeroEntregasParciales',
                    'FechaTerminacionContrato','AdministradorContrato']]
        contract_global_df = pd.concat([contract_global_df, contract_df], ignore_index=True, axis=0) # Store the df in the final data frame
    except NoSuchElementException:
        print("No contract button found")
# tipo_contratacion = "Contratación directa"
def SERCOP_contratacion_directa_web_scrap(driver,wait,ocid):
    global fechas_global_df, resumen_invitaciones_global_df, ver_invitaciones_global_df
    global productos_global_df, calificacion_global_df, award_global_df, contract_global_df
    global respuesta_aceptacion_global_df

    # Get the dates information (click on the dates button)
    fechas_button_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[2]/a"
    fechas_button_element = driver.find_element(By.XPATH, fechas_button_xpath)
    fechas_button_element.click()
    # Wait fot the page to load 
    time.sleep(sleep_time)
    # Get the dates information (extract the table)
    fechas_table_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]"
    wait.until(EC.presence_of_element_located((By.XPATH, fechas_table_xpath))) # Wait untile the table is load
    fechas_table_element = driver.find_element(By.XPATH, fechas_table_xpath)
    fechas_table_html = fechas_table_element.get_attribute('outerHTML')
    soup = BeautifulSoup(fechas_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    fechas_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    fechas_df = pd.DataFrame(fechas_table_data)   # Convert the extracted data into a pandas DataFrame
    fechas_df.columns = ['Fecha','ComentarioFecha']
    # Get the types of dates depeding on the type of procurement process
    fechas_df_nrows = fechas_df.shape[0]
    if fechas_df_nrows == 8:
       fechas_col1 = ['FechadePublicacion',     'FechaLimitedePreguntas',
                   'FechaLimitedeRespuestas','FechaLimiteEntregaOfertas',
                   'FechaAperturadeOfertas','FechaInicioEvaluacionOferta',
                   'FechaLimiteResultadosFinales','FechaEstimadadeAdjudicacion']
    if fechas_df_nrows == 10:
       fechas_col1 = ['FechadePublicacion',
                     'FechaLimitedePreguntas',
                     'FechaLimitedeRespuestas',
                     'FechaLimiteEntregaOfertas',
                     'FechaAperturadeOfertas',
                     'FechaLimiteSolicitarConvalidacion',
                     'FechaLimiteRespuestaConvalidacion',
                     'FechaInicioEvaluacionOferta',
                     'FechaLimiteResultadosFinales',
                     'FechaEstimadadeAdjudicacion']   
    ocid_vector = [ocid] * len(fechas_df)
    fechas_df['TipoFecha'] = fechas_col1
    fechas_df['Codigo'] = ocid_vector
    fechas_df = fechas_df[['Codigo','TipoFecha', 'Fecha', 'ComentarioFecha']]
    fechas_global_df = pd.concat([fechas_global_df, fechas_df], ignore_index=True, axis=0) # Store the df in the final data frame

    # Get the product information (click on the product button)
    productos_button_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[3]"
    productos_button_element = driver.find_element(By.XPATH, productos_button_xpath)
    productos_button_element.click()

      # Wait fot the page to load
    time.sleep(sleep_time)

      # Get the product information (extract the table)
    productos_table_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]/tbody"
    wait.until(EC.presence_of_element_located((By.XPATH, productos_table_xpath))) # Wait untile the table is load
    productos_table_element = driver.find_element(By.XPATH, productos_table_xpath)
    productos_table_html = productos_table_element.get_attribute('outerHTML')
    soup = BeautifulSoup(productos_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    productos_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    productos_df = pd.DataFrame(productos_table_data)   # Convert the extracted data into a pandas DataFrame
    productos_df.columns = ['Categoria','BienServicio','Cant','UnidadMedida',
                                 'PrecioRefUnitario','Subtotal']
    ocid_vector = [ocid] * len(productos_df)
    productos_df['Codigo'] = ocid_vector
    productos_df = productos_df[['Codigo','Categoria',
                                    'BienServicio','Cant',
                                          'UnidadMedida','PrecioRefUnitario',
                                          'Subtotal']]
    productos_global_df = pd.concat([productos_global_df, productos_df], ignore_index=True, axis=0) # Store the df in the final data frame

    # Get the qualification information (click on the qualification button)
    calificacion_button_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[4]"
    calificacion_button_element = driver.find_element(By.XPATH, calificacion_button_xpath)
    calificacion_button_element.click()

   # Wait fot the page to load
    time.sleep(sleep_time)
    # Get the qualification information (extract the table)
    calificacion_table_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]"
    wait.until(EC.presence_of_element_located((By.XPATH, calificacion_table_xpath))) # Wait untile the table is load
    calificacion_table_element = driver.find_element(By.XPATH, calificacion_table_xpath)
    calificacion_table_html = calificacion_table_element.get_attribute('outerHTML')
    soup = BeautifulSoup(calificacion_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    calificacion_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    calificacion_df = pd.DataFrame(calificacion_table_data)   # Convert the extracted data into a pandas DataFrame
    calificacion_df = calificacion_df.dropna(how='all') # drop NA rows for all columns
    calificacion_df.columns = ['Parametro','Parametro','Procentaje']
    ocid_vector = [ocid] * len(calificacion_df)
    calificacion_df['Codigo'] = ocid_vector
    calificacion_df = calificacion_df[['Codigo','Parametro',
                                    'Parametro','Procentaje']]
    calificacion_global_df = pd.concat([calificacion_global_df, calificacion_df], ignore_index=True, axis=0) # Store the df in the final data frame

    # Tenderers details
    ver_invitaciones_button_xpath ="/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[1]/div/div/div/ul/li/ul/a"
    ver_invitaciones_button_element = driver.find_element(By.XPATH, ver_invitaciones_button_xpath)
    ver_invitaciones_button_element.click()
    # Get the table from the tenderers details
    ver_invitaciones_table_xpath  = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/form/table"
    wait.until(EC.presence_of_element_located((By.XPATH, ver_invitaciones_table_xpath))) # Wait untile the table is load
    ver_invitaciones_table_element = driver.find_element(By.XPATH, ver_invitaciones_table_xpath)
    ver_invitaciones_table_html = ver_invitaciones_table_element.get_attribute('outerHTML')   
    soup = BeautifulSoup(ver_invitaciones_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    ver_invitaciones_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    ver_invitaciones_df = pd.DataFrame(ver_invitaciones_table_data)   # Convert the extracted data into a pandas DataFrame
    ver_invitaciones_df = ver_invitaciones_df.iloc[1:] # remove the first row
    ver_invitaciones_df.columns = ['Num','RazonSocial','Estado', # set column titles
                                'FechaInvitacion','ProvinciaCanton','EstadoActualRUP']
    ocid_vector = [ocid] * len(ver_invitaciones_df)
    ver_invitaciones_df['Codigo'] = ocid_vector
    ver_invitaciones_df = ver_invitaciones_df[['Codigo','Num','RazonSocial','Estado', 
                                'FechaInvitacion','ProvinciaCanton','EstadoActualRUP']]
    ver_invitaciones_global_df = pd.concat([ver_invitaciones_global_df, ver_invitaciones_df], ignore_index=True, axis=0) # Store the df in the final data frame 
# tipo_contratacion = "Publicación especial"
def SERCOP_publicacion_especial_web_scrap(driver,wait,ocid):
    global fechas_global_df, resumen_invitaciones_global_df, ver_invitaciones_global_df
    global productos_global_df, calificacion_global_df, award_global_df, award2_global_df, contract_global_df, contract2_global_df
    global respuesta_aceptacion_global_df

    # Get the dates information (click on the dates button)
    fechas_button_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[2]/a"
    fechas_button_element = driver.find_element(By.XPATH, fechas_button_xpath)
    fechas_button_element.click()
    # Wait fot the page to load 
    time.sleep(sleep_time)
    # Get the dates information (extract the table)
    fechas_table_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]"
    wait.until(EC.presence_of_element_located((By.XPATH, fechas_table_xpath))) # Wait untile the table is load
    fechas_table_element = driver.find_element(By.XPATH, fechas_table_xpath)
    fechas_table_html = fechas_table_element.get_attribute('outerHTML')
    soup = BeautifulSoup(fechas_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    fechas_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    fechas_df = pd.DataFrame(fechas_table_data)   # Convert the extracted data into a pandas DataFrame
    fechas_df.columns = ['Fecha','ComentarioFecha']
    # Get the types of dates depeding on the type of procurement process
    fechas_col1 = ['FechadePublicacion',     'FechaLimitedePreguntas',
                      'FechaLimitedeRespuestas','FechaLimitedePropuestas',
                      'FechaAperturadeOfertas', 'FechaEstimadadeAdjudicacion']
    ocid_vector = [ocid] * len(fechas_df)
    fechas_df['TipoFecha'] = fechas_col1
    fechas_df['Codigo'] = ocid_vector
    fechas_df = fechas_df[['Codigo','TipoFecha', 'Fecha', 'ComentarioFecha']]
    fechas_global_df = pd.concat([fechas_global_df, fechas_df], ignore_index=True, axis=0) # Store the df in the final data frame

    # Get the product information (click on the product button)
    productos_button_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[3]"
    productos_button_element = driver.find_element(By.XPATH, productos_button_xpath)
    productos_button_element.click()

    # Wait fot the page to load
    time.sleep(sleep_time)

    # Get the product information (extract the table)
    productos_table_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]/tbody"
    wait.until(EC.presence_of_element_located((By.XPATH, productos_table_xpath))) # Wait untile the table is load
    productos_table_element = driver.find_element(By.XPATH, productos_table_xpath)
    productos_table_html = productos_table_element.get_attribute('outerHTML')
    soup = BeautifulSoup(productos_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    productos_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    productos_df = pd.DataFrame(productos_table_data)   # Convert the extracted data into a pandas DataFrame
    productos_df.columns = ['Categoria','BienServicio','Cant','UnidadMedida',
                                 'PrecioRefUnitario','Subtotal']
    ocid_vector = [ocid] * len(productos_df)
    productos_df['Codigo'] = ocid_vector
    productos_df = productos_df[['Codigo','Categoria',
                                    'BienServicio','Cant',
                                          'UnidadMedida','PrecioRefUnitario',
                                          'Subtotal']]
    productos_global_df = pd.concat([productos_global_df, productos_df], ignore_index=True, axis=0) # Store the df in the final data frame

    # Get the qualification information (click on the qualification button)
    calificacion_button_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[4]"
    calificacion_button_element = driver.find_element(By.XPATH, calificacion_button_xpath)
    calificacion_button_element.click()

   # Wait fot the page to load
    time.sleep(sleep_time)
    # Get the qualification information (extract the table)
    calificacion_table_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]"
    wait.until(EC.presence_of_element_located((By.XPATH, calificacion_table_xpath))) # Wait untile the table is load
    calificacion_table_element = driver.find_element(By.XPATH, calificacion_table_xpath)
    calificacion_table_html = calificacion_table_element.get_attribute('outerHTML')
    soup = BeautifulSoup(calificacion_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    calificacion_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    calificacion_df = pd.DataFrame(calificacion_table_data)   # Convert the extracted data into a pandas DataFrame
    calificacion_df = calificacion_df.dropna(how='all') # drop NA rows for all columns
    calificacion_df.columns = ['Parametro','Parametro','Procentaje']
    ocid_vector = [ocid] * len(calificacion_df)
    calificacion_df['Codigo'] = ocid_vector
    calificacion_df = calificacion_df[['Codigo','Parametro',
                                    'Parametro','Procentaje']]
    calificacion_global_df = pd.concat([calificacion_global_df, calificacion_df], ignore_index=True, axis=0) # Store the df in the final data frame

    # Click in the tenderers information
    ver_resultados_de_publicacion_button_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[1]/div/div/div/ul/li/ul/li[3]/a"
    ver_resultados_de_publicacion_button = driver.find_element(By.XPATH, ver_resultados_de_publicacion_button_xpath)  
    ver_resultados_de_publicacion_button.click()

    # Get the award information
    award2_table_xpath = "/html/body/div/div[5]/div/form/table[2]"
    wait.until(EC.presence_of_element_located((By.XPATH, award2_table_xpath)))
    award2_table_element = driver.find_element(By.XPATH, award2_table_xpath)
    award2_table_html = award2_table_element.get_attribute('outerHTML')
    soup = BeautifulSoup(award2_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    award2_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    award2_df = pd.DataFrame(award2_table_data)   # Convert the extracted data into a pandas DataFrame
    award2_df = award2_df.T                                   # Transpose the data frame
    award2_df = award2_df.iloc[1:]
    award2_df = award2_df.iloc[:, 1:]
    award2_df.columns = ['RUC', 'RazonSocial', 'RazonAdjudicacion']
    ocid_vector = [ocid] * len(award2_df)
    award2_df['Codigo'] = ocid_vector
    award2_df = award2_df[['Codigo', 'RUC', 'RazonSocial', 'RazonAdjudicacion']]   
    award2_global_df = pd.concat([award2_global_df, award2_df], ignore_index=True, axis=0) # Store the df in the final data frame

    # Get the contract summary information
    contract2_table_xpath = "/html/body/div/div[5]/div/form/table[1]"
    contract2_table_element = driver.find_element(By.XPATH, contract2_table_xpath)
    contract2_table_html = contract2_table_element.get_attribute('outerHTML')
    soup = BeautifulSoup(contract2_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    contract2_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    contract2_df = pd.DataFrame(contract2_table_data)   # Convert the extracted data into a pandas DataFrame
    contract2_df = contract2_df.T                                   # Transpose the data frame   
    contract2_df = contract2_df.iloc[1:]
    contract2_df = contract2_df.iloc[:, 1:]
    contract2_df.columns = ['Codigo', 'Objeto', 'TiempoVigenciaOferta', 
                            'EstadodelProceso']
    contract2_global_df = pd.concat([contract2_global_df, contract2_df], ignore_index=True, axis=0) # Store the df in the final data frame
# tipo_contratacion = "Menor cuantía"
def SERCOP_menor_cuantia_web_scrap(driver,wait,ocid):
  global fechas_global_df, resumen_invitaciones_global_df, ver_invitaciones_global_df
  global productos_global_df, calificacion_global_df, award_global_df, award2_global_df, contract_global_df, contract2_global_df
  global respuesta_aceptacion_global_df

  # Get the dates information (click on the dates button)
  fechas_button_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[2]/a"
  fechas_button_element = driver.find_element(By.XPATH, fechas_button_xpath)
  fechas_button_element.click()
  # Wait fot the page to load 
  time.sleep(sleep_time)
  # Get the dates information (extract the table)
  fechas_table_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]"
  wait.until(EC.presence_of_element_located((By.XPATH, fechas_table_xpath))) # Wait untile the table is load
  fechas_table_element = driver.find_element(By.XPATH, fechas_table_xpath)
  fechas_table_html = fechas_table_element.get_attribute('outerHTML')
  soup = BeautifulSoup(fechas_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
  fechas_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
  fechas_df = pd.DataFrame(fechas_table_data)   # Convert the extracted data into a pandas DataFrame
  fechas_df.columns = ['Fecha','ComentarioFecha']
  fechas_nrows = fechas_df.shape[0]
  if fechas_nrows == 7:
     fechas_col1 = ['FechadePublicacion', 
                'FechaLimiteAceptacionProveedor',
                'FechaLimitedePreguntas',
                'FechaLimitedeRespuestas',
                'FechaLimitedePropuestas',
                'FechaAperturadeOfertas', 
                'FechaEstimadadeAdjudicacion']
  if fechas_nrows == 8:
     fechas_col1 = ['FechadePublicacion', 
                'FechaLimiteSeleccionProveedor',
                'FechaLimiteAceptacionProveedor',
                'FechaLimitedePreguntas',
                'FechaLimitedeRespuestas',
                'FechaLimitedePropuestas',
                'FechaAperturadeOfertas', 
                'FechaEstimadadeAdjudicacion']
  if fechas_nrows == 9:
     fechas_col1 = ['FechadePublicacion', 
                'FechaLimiteAceptacionProveedor',
                'FechaLimitedePreguntas',
                'FechaLimitedeRespuestas',
                'FechaLimitedePropuestas',
                'FechaAperturadeOfertas',
                'FechaLimiteSolicitarConvalidacion',
                'FechaLimiteRespuestaConvalidacion', 
                'FechaEstimadadeAdjudicacion']
  if fechas_nrows == 10:
     fechas_col1 = ['FechadePublicacion', 
                'FechaLimiteAceptacionProveedor',
                'FechaLimiteSeleccionProveedor',
                'FechaLimitedePreguntas',
                'FechaLimitedeRespuestas',
                'FechaLimitedePropuestas',
                'FechaAperturadeOfertas',
                'FechaLimiteSolicitarConvalidacion',
                'FechaLimiteRespuestaConvalidacion', 
                'FechaEstimadadeAdjudicacion']
  ocid_vector = [ocid] * len(fechas_df)
  fechas_df['TipoFecha'] = fechas_col1
  fechas_df['Codigo'] = ocid_vector
  fechas_df = fechas_df[['Codigo','TipoFecha', 'Fecha', 'ComentarioFecha']]
  fechas_global_df = pd.concat([fechas_global_df, fechas_df], ignore_index=True, axis=0) # Store the df in the final data frame


  # Get the product information (click on the product button)
  productos_button_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[3]"
  productos_button_element = driver.find_element(By.XPATH, productos_button_xpath)
  productos_button_element.click()
  # Wait fot the page to load
  time.sleep(sleep_time)

  # Get the product information (extract the table)
  productos_table_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]/tbody"
  wait.until(EC.presence_of_element_located((By.XPATH, productos_table_xpath))) # Wait untile the table is load
  productos_table_element = driver.find_element(By.XPATH, productos_table_xpath)
  productos_table_html = productos_table_element.get_attribute('outerHTML')
  soup = BeautifulSoup(productos_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
  productos_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
  productos_df = pd.DataFrame(productos_table_data)   # Convert the extracted data into a pandas DataFrame
  productos_df.columns = ['Categoria','BienServicio','Cant','UnidadMedida',
                              'PrecioRefUnitario','Subtotal']
  ocid_vector = [ocid] * len(productos_df)
  productos_df['Codigo'] = ocid_vector
  productos_df = productos_df[['Codigo','Categoria',
                                  'BienServicio','Cant',
                                        'UnidadMedida','PrecioRefUnitario',
                                        'Subtotal']]
  productos_global_df = pd.concat([productos_global_df, productos_df], ignore_index=True, axis=0) # Store the df in the final data frame

  # Get the qualification information (click on the qualification button)
  calificacion_button_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[4]"
  calificacion_button_element = driver.find_element(By.XPATH, calificacion_button_xpath)
  calificacion_button_element.click()
  # Wait fot the page to load
  time.sleep(sleep_time)
  # Get the qualification information (extract the table)
  calificacion_table_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]"
  wait.until(EC.presence_of_element_located((By.XPATH, calificacion_table_xpath))) # Wait untile the table is load
  calificacion_table_element = driver.find_element(By.XPATH, calificacion_table_xpath)
  calificacion_table_html = calificacion_table_element.get_attribute('outerHTML')
  soup = BeautifulSoup(calificacion_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
  calificacion_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
  calificacion_df = pd.DataFrame(calificacion_table_data)   # Convert the extracted data into a pandas DataFrame
  calificacion_df = calificacion_df.dropna(how='all') # drop NA rows for all columns
  calificacion_df.columns = ['Parametro','Parametro','Procentaje']
  ocid_vector = [ocid] * len(calificacion_df)
  calificacion_df['Codigo'] = ocid_vector
  calificacion_df = calificacion_df[['Codigo','Parametro',
                                      'Parametro','Procentaje']]
  calificacion_global_df = pd.concat([calificacion_global_df, calificacion_df], ignore_index=True, axis=0) # Store the df in the final data frame

  # Get the info from Respuesta de aceptacion
  respuesta_aceptacion_button_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[5]"
  respuesta_aceptacion_button_element = driver.find_element(By.XPATH, respuesta_aceptacion_button_xpath)
  respuesta_aceptacion_button_element.click()
  # Wait fot the page to load
  time.sleep(sleep_time)
  # Get the information from the respuesta de aceptacion page
  respuesta_aceptacion_table_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]/tbody"
  wait.until(EC.presence_of_element_located((By.XPATH, respuesta_aceptacion_table_xpath))) # Wait untile the table is load
  respuesta_aceptacion_table_element = driver.find_element(By.XPATH, respuesta_aceptacion_table_xpath)
  respuesta_aceptacion_table_html = respuesta_aceptacion_table_element.get_attribute('outerHTML')
  soup = BeautifulSoup(respuesta_aceptacion_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
  respuesta_aceptacion_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
  respuesta_aceptacion_df = pd.DataFrame(respuesta_aceptacion_table_data)   # Convert the extracted data into a pandas DataFrame
  respuesta_aceptacion_df.columns = ['Num','FechaRespuesta','Respuesta','EstadoProveedor','Proveedor','Localidad','SeleccionadoNivel']
  ocid_vector = [ocid] * len(respuesta_aceptacion_df)
  respuesta_aceptacion_df['Codigo'] = ocid_vector
  respuesta_aceptacion_df = respuesta_aceptacion_df[['Codigo','Num','FechaRespuesta','Respuesta','EstadoProveedor','Proveedor','Localidad','SeleccionadoNivel']]
  respuesta_aceptacion_df = respuesta_aceptacion_df[respuesta_aceptacion_df['Proveedor'].notnull()]
  respuesta_aceptacion_global_df = pd.concat([respuesta_aceptacion_df, respuesta_aceptacion_df], ignore_index=True, axis=0) # Store the df in the final data frame


  # ver invitaciones and get the tenderers details and the awarded supplier, recall that for this type of process Habilitado() = proveedor selected
  ver_invitaciones_button_xpath ="/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[1]/div/div/div/ul/li/ul/a"
  ver_invitaciones_button_element = driver.find_element(By.XPATH, ver_invitaciones_button_xpath)
  ver_invitaciones_button_element.click()
  try:
      ver_invitaciones_table_xpath  = "/html/body/div/div[5]/div[1]/div[2]/table/tbody/tr[5]/td"
      wait.until(EC.presence_of_element_located((By.XPATH, ver_invitaciones_table_xpath))) # Wait untile the table is load
  except TimeoutException:
         print("Primer ver_invitaciones_table_xpath no encontrado, se pasa al segundo")
         ver_invitaciones_table_xpath = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td" # new one
         wait.until(EC.presence_of_element_located((By.XPATH, ver_invitaciones_table_xpath))) # Wait untile the table is load
  
  # Get the table from the tenderers details
  ver_invitaciones_table_element = driver.find_element(By.XPATH, ver_invitaciones_table_xpath)
  ver_invitaciones_table_html = ver_invitaciones_table_element.get_attribute('outerHTML')   
  soup = BeautifulSoup(ver_invitaciones_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
  ver_invitaciones_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
  ver_invitaciones_df = pd.DataFrame(ver_invitaciones_table_data)   # Convert the extracted data into a pandas DataFrame
  ver_invitaciones_df = ver_invitaciones_df.iloc[1:] # remove the first row
  ver_invitaciones_df.columns = ['Num','RazonSocial','Estado', # set column titles
                                  'FechaInvitacion','ProvinciaCanton','EstadoActualRUP']
  ocid_vector = [ocid] * len(ver_invitaciones_df)
  ver_invitaciones_df['Codigo'] = ocid_vector
  ver_invitaciones_df = ver_invitaciones_df[['Codigo','Num','RazonSocial','Estado', 
                                  'FechaInvitacion','ProvinciaCanton','EstadoActualRUP']]
  ver_invitaciones_df = ver_invitaciones_df[ver_invitaciones_df['Estado'].notnull()] # remove NA rows
  ver_invitaciones_global_df = pd.concat([ver_invitaciones_global_df, ver_invitaciones_df], ignore_index=True, axis=0) # Store the df in the final data frame
# tipo_contratacion = "Subasta inversa"
def SERCOP_subasta_inversa_web_scrap(driver,wait,ocid):
  global fechas_global_df, resumen_invitaciones_global_df, ver_invitaciones_global_df, ver_invitaciones_sinversa_global_df
  global productos_global_df, calificacion_global_df, award_global_df, award2_global_df, contract_global_df, contract2_global_df
  global respuesta_aceptacion_global_df  
  # Get the dates information (click on the dates button)
  fechas_button_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[2]/a"
  fechas_button_element = driver.find_element(By.XPATH, fechas_button_xpath)
  fechas_button_element.click()
  # Wait fot the page to load 
  time.sleep(sleep_time)
  # Get the dates information (extract the table)
  fechas_table_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]"
  wait.until(EC.presence_of_element_located((By.XPATH, fechas_table_xpath))) # Wait untile the table is load
  fechas_table_element = driver.find_element(By.XPATH, fechas_table_xpath)
  fechas_table_html = fechas_table_element.get_attribute('outerHTML')
  soup = BeautifulSoup(fechas_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
  fechas_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
  fechas_df = pd.DataFrame(fechas_table_data)   # Convert the extracted data into a pandas DataFrame
  fechas_df.columns = ['Fecha','ComentarioFecha']
  fechas_df_nrows = fechas_df.shape[0]
  if fechas_df_nrows == 10:
     fechas_col1 = ['FechadePublicacion', 
               'FechaLimitedePreguntas',
               'FechaLimitedeRespuestas',
               'FechaLimiteEntregaOfertas',
               'FechaLimiteSolicitarConvalidacion',
               'FechaLimiteRespuestaConvalidacion',
               'FechaLimiteCalificacion',
               'FechaInicioPuja',
               'FechaFinalPuja',
               'FechaEstimadadeAdjudicacion']
  if fechas_df_nrows == 11:
     fechas_col1 = ['FechadePublicacion', 
               'FechaLimitedePreguntas',
               'FechaLimitedeRespuestas',
               'FechaLimiteEntregaOfertas',
               'FechaLimiteSolicitarConvalidacion',
               'FechaLimiteRespuestaConvalidacion',
               'FechaLimiteCalificacion',
               'FechaInicioPuja',
               'FechaFinalPuja',
               'FechaNegociacion',
               'FechaEstimadadeAdjudicacion']
  ocid_vector = [ocid] * len(fechas_df)
  fechas_df['TipoFecha'] = fechas_col1
  fechas_df['Codigo'] = ocid_vector
  fechas_df = fechas_df[['Codigo','TipoFecha', 'Fecha', 'ComentarioFecha']]
  fechas_global_df = pd.concat([fechas_global_df, fechas_df], ignore_index=True, axis=0) # Store the df in the final data frame

  # Get the product information (click on the product button)
  productos_button_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[3]"
  productos_button_element = driver.find_element(By.XPATH, productos_button_xpath)
  productos_button_element.click()
  # Wait fot the page to load
  time.sleep(sleep_time)
  # Get the product information (extract the table)
  productos_table_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]/tbody"
  wait.until(EC.presence_of_element_located((By.XPATH, productos_table_xpath))) # Wait untile the table is load
  productos_table_element = driver.find_element(By.XPATH, productos_table_xpath)
  productos_table_html = productos_table_element.get_attribute('outerHTML')
  soup = BeautifulSoup(productos_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
  productos_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
  productos_df = pd.DataFrame(productos_table_data)   # Convert the extracted data into a pandas DataFrame
  productos_df.columns = ['Categoria','BienServicio','Cant','UnidadMedida',
                                  'PrecioRefUnitario','Subtotal']
  ocid_vector = [ocid] * len(productos_df)
  productos_df['Codigo'] = ocid_vector
  productos_df = productos_df[['Codigo','Categoria',
                                      'BienServicio','Cant',
                                            'UnidadMedida','PrecioRefUnitario',
                                            'Subtotal']]
  productos_global_df = pd.concat([productos_global_df, productos_df], ignore_index=True, axis=0) # Store the df in the final data frame

  # ver invitaciones and get the tenderers details and the awarded supplier
  ver_invitaciones_button_xpath ="/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[1]/div/div/div/ul/li/ul/a"
  ver_invitaciones_button_element = driver.find_element(By.XPATH, ver_invitaciones_button_xpath)
  ver_invitaciones_button_element.click()

  # Get the table from the tenderers details
  ver_invitaciones_sinversa_table_xpath  = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/form/table"
  wait.until(EC.presence_of_element_located((By.XPATH, ver_invitaciones_sinversa_table_xpath))) # Wait untile the table is load
  ver_invitaciones_sinversa_table_element = driver.find_element(By.XPATH, ver_invitaciones_sinversa_table_xpath)
  ver_invitaciones_sinversa_table_html = ver_invitaciones_sinversa_table_element.get_attribute('outerHTML')   
  soup = BeautifulSoup(ver_invitaciones_sinversa_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
  ver_invitaciones_sinversa_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
  ver_invitaciones_sinversa_df = pd.DataFrame(ver_invitaciones_sinversa_table_data)   # Convert the extracted data into a pandas DataFrame
  ver_invitaciones_sinversa_df = ver_invitaciones_sinversa_df.iloc[1:]
  ver_invitaciones_sinversa_df.columns = ['Num','RazonSocial', 'FechaInvitacion','ProvinciaCanton','EstadoActualRUP'] # set column titles
  ocid_vector = [ocid] * len(ver_invitaciones_sinversa_df)
  ver_invitaciones_sinversa_df['Codigo'] = ocid_vector
  ver_invitaciones_sinversa_df = ver_invitaciones_sinversa_df[['Codigo','Num','RazonSocial','FechaInvitacion','ProvinciaCanton','EstadoActualRUP']]
  ver_invitaciones_sinversa_df = ver_invitaciones_sinversa_df[ver_invitaciones_sinversa_df['Num'].notnull()] # remove NA rows
  ver_invitaciones_sinversa_global_df = pd.concat([ver_invitaciones_sinversa_global_df, ver_invitaciones_sinversa_df], ignore_index=True, axis=0) # Store the df in the final data frame

  # Check the number of tenderers and extract all of them page by page
  total_cases_xpath = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/table/tbody/tr[2]/td"
  total_cases_element = driver.find_element(By.XPATH, total_cases_xpath)
  total_cases_text = total_cases_element.text
  total_cases_words = total_cases_text.split()   # Split the string into words
  total_cases_num   = int(total_cases_words[-1]) # Get the number of cases
  iter_num = math.ceil(total_cases_num / 20 )    # Total number of iterations

  if iter_num==2:
     # Click on the next page button
     nextp_button_xpath = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/table/tbody/tr[1]/td[3]/a"
     nextp_button = driver.find_element(By.XPATH, nextp_button_xpath)
     nextp_button.click()
     # Get the new table from page 2
     ver_invitaciones_sinversa_table_xpath  = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/form/table"
     wait.until(EC.presence_of_element_located((By.XPATH, ver_invitaciones_sinversa_table_xpath))) # Wait untile the table is load
     ver_invitaciones_sinversa_table_element = driver.find_element(By.XPATH, ver_invitaciones_sinversa_table_xpath)
     ver_invitaciones_sinversa_table_html = ver_invitaciones_sinversa_table_element.get_attribute('outerHTML')   
     soup = BeautifulSoup(ver_invitaciones_sinversa_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
     ver_invitaciones_sinversa_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
     ver_invitaciones_sinversa_df = pd.DataFrame(ver_invitaciones_sinversa_table_data)   # Convert the extracted data into a pandas DataFrame
     ver_invitaciones_sinversa_df = ver_invitaciones_sinversa_df.iloc[1:]
     ver_invitaciones_sinversa_df.columns = ['Num','RazonSocial', 'FechaInvitacion','ProvinciaCanton','EstadoActualRUP'] # set column titles
     ocid_vector = [ocid] * len(ver_invitaciones_sinversa_df)
     ver_invitaciones_sinversa_df['Codigo'] = ocid_vector
     ver_invitaciones_sinversa_df = ver_invitaciones_sinversa_df[['Codigo','Num','RazonSocial','FechaInvitacion','ProvinciaCanton','EstadoActualRUP']]
     ver_invitaciones_sinversa_df = ver_invitaciones_sinversa_df[ver_invitaciones_sinversa_df['Num'].notnull()] # remove NA rows
     ver_invitaciones_sinversa_global_df = pd.concat([ver_invitaciones_sinversa_global_df, ver_invitaciones_sinversa_df], ignore_index=True, axis=0) # Store the df in the final data frame

  if iter_num>2:
     # Click on the next page button
     nextp_button_xpath = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/table/tbody/tr[1]/td[3]/a"
     nextp_button = driver.find_element(By.XPATH, nextp_button_xpath)
     nextp_button.click()
     # Get the new table from page 2
     ver_invitaciones_sinversa_table_xpath  = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/form/table"
     wait.until(EC.presence_of_element_located((By.XPATH, ver_invitaciones_sinversa_table_xpath))) # Wait untile the table is load
     ver_invitaciones_sinversa_table_element = driver.find_element(By.XPATH, ver_invitaciones_sinversa_table_xpath)
     ver_invitaciones_sinversa_table_html = ver_invitaciones_sinversa_table_element.get_attribute('outerHTML')   
     soup = BeautifulSoup(ver_invitaciones_sinversa_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
     ver_invitaciones_sinversa_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
     ver_invitaciones_sinversa_df = pd.DataFrame(ver_invitaciones_sinversa_table_data)   # Convert the extracted data into a pandas DataFrame
     ver_invitaciones_sinversa_df = ver_invitaciones_sinversa_df.iloc[1:]
     ver_invitaciones_sinversa_df.columns = ['Num','RazonSocial', 'FechaInvitacion','ProvinciaCanton','EstadoActualRUP'] # set column titles
     ocid_vector = [ocid] * len(ver_invitaciones_sinversa_df)
     ver_invitaciones_sinversa_df['Codigo'] = ocid_vector
     ver_invitaciones_sinversa_df = ver_invitaciones_sinversa_df[['Codigo','Num','RazonSocial','FechaInvitacion','ProvinciaCanton','EstadoActualRUP']]
     ver_invitaciones_sinversa_df = ver_invitaciones_sinversa_df[ver_invitaciones_sinversa_df['Num'].notnull()] # remove NA rows
     ver_invitaciones_sinversa_global_df = pd.concat([ver_invitaciones_sinversa_global_df, ver_invitaciones_sinversa_df], ignore_index=True, axis=0) # Store the df in the final data frame
     # Click on the next page button (new since the page changed the position of the button)
     nextp_button_xpath = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/table/tbody/tr[1]/td[3]/a"
     nextp_button = driver.find_element(By.XPATH, nextp_button_xpath)
     nextp_button.click()
     # Now loop for the third up to the prior to last page
     for i in range(3,iter_num+1):
          print("Currently scrapping page: ", i, " of ", iter_num)
          # Sleep the system one second
          time.sleep(sleep_time)
          # Get the table from each iter
          ver_invitaciones_sinversa_table_xpath  = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/form/table"
          wait.until(EC.presence_of_element_located((By.XPATH, ver_invitaciones_sinversa_table_xpath))) # Wait untile the table is load
          ver_invitaciones_sinversa_table_element = driver.find_element(By.XPATH, ver_invitaciones_sinversa_table_xpath)
          ver_invitaciones_sinversa_table_html = ver_invitaciones_sinversa_table_element.get_attribute('outerHTML')   
          soup = BeautifulSoup(ver_invitaciones_sinversa_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
          ver_invitaciones_sinversa_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
          ver_invitaciones_sinversa_df = pd.DataFrame(ver_invitaciones_sinversa_table_data)   # Convert the extracted data into a pandas DataFrame
          ver_invitaciones_sinversa_df = ver_invitaciones_sinversa_df.iloc[1:]
          ver_invitaciones_sinversa_df.columns = ['Num','RazonSocial', 'FechaInvitacion','ProvinciaCanton','EstadoActualRUP'] # set column titles
          ocid_vector = [ocid] * len(ver_invitaciones_sinversa_df)
          ver_invitaciones_sinversa_df['Codigo'] = ocid_vector
          ver_invitaciones_sinversa_df = ver_invitaciones_sinversa_df[['Codigo','Num','RazonSocial','FechaInvitacion','ProvinciaCanton','EstadoActualRUP']]
          ver_invitaciones_sinversa_df = ver_invitaciones_sinversa_df[ver_invitaciones_sinversa_df['Num'].notnull()] # remove NA rows
          ver_invitaciones_sinversa_global_df = pd.concat([ver_invitaciones_sinversa_global_df, ver_invitaciones_sinversa_df], ignore_index=True, axis=0) # Store the df in the final data frame
          # Test whether to continue or not
          if i < (iter_num):
              # Click on the next page button
              nextp_button_xpath = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/table/tbody/tr[1]/td[3]/a"
              nextp_button = driver.find_element(By.XPATH, nextp_button_xpath)
              nextp_button.click()
          else:
              print("Scraping finished")
# tipo_contratacion = "Licitación seguros "
def SERCOP_licitacion_seguros_web_scrap(driver,wait,ocid):
    global fechas_global_df, resumen_invitaciones_global_df, ver_invitaciones_global_df, ver_invitaciones_sinversa_global_df
    global productos_global_df, calificacion_global_df, award_global_df, award2_global_df, contract_global_df, contract2_global_df
    global respuesta_aceptacion_global_df
    # Get the dates information (click on the dates button)
    fechas_button_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[2]/a"
    fechas_button_element = driver.find_element(By.XPATH, fechas_button_xpath)
    fechas_button_element.click()
    # Wait fot the page to load 
    time.sleep(sleep_time)
    # Get the dates information (extract the table)
    fechas_table_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]"
    wait.until(EC.presence_of_element_located((By.XPATH, fechas_table_xpath))) # Wait untile the table is load
    fechas_table_element = driver.find_element(By.XPATH, fechas_table_xpath)
    fechas_table_html = fechas_table_element.get_attribute('outerHTML')
    soup = BeautifulSoup(fechas_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    fechas_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    fechas_df = pd.DataFrame(fechas_table_data)   # Convert the extracted data into a pandas DataFrame
    fechas_df.columns = ['Fecha','ComentarioFecha']
    fechas_df_nrows = fechas_df.shape[0]
    if fechas_df_nrows == 6:
       fechas_col1 = ['FechadePublicacion', 
               'FechaLimitedePreguntas',
               'FechaLimitedeRespuestas',
               'FechaLimitedePropuestas',
               'FechaAperturadeOfertas',
               'FechaEstimadaAdjudicacion']
    if fechas_df_nrows == 8:
       fechas_col1 = ['FechadePublicacion', 
               'FechaLimitedePreguntas',
               'FechaLimitedeRespuestas',
               'FechaLimitedePropuestas',
               'FechaAperturadeOfertas',
               'FechaLimiteSolicitarConvalidacion',
               'FechaLimiteRespuestaConvalidacion',
               'FechaEstimadadeAdjudicacion']
    ocid_vector = [ocid] * len(fechas_df)
    fechas_df['TipoFecha'] = fechas_col1
    fechas_df['Codigo'] = ocid_vector
    fechas_df = fechas_df[['Codigo','TipoFecha', 'Fecha', 'ComentarioFecha']]
    fechas_global_df = pd.concat([fechas_global_df, fechas_df], ignore_index=True, axis=0) # Store the df in the final data frame

    # Get the product information (click on the product button)
    productos_button_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[3]"
    productos_button_element = driver.find_element(By.XPATH, productos_button_xpath)
    productos_button_element.click()
    # Wait fot the page to load
    time.sleep(sleep_time)
    # Get the product information (extract the table)
    productos_table_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]/tbody"
    wait.until(EC.presence_of_element_located((By.XPATH, productos_table_xpath))) # Wait untile the table is load
    productos_table_element = driver.find_element(By.XPATH, productos_table_xpath)
    productos_table_html = productos_table_element.get_attribute('outerHTML')
    soup = BeautifulSoup(productos_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    productos_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    productos_df = pd.DataFrame(productos_table_data)   # Convert the extracted data into a pandas DataFrame
    productos_df.columns = ['Categoria','BienServicio','Cant','UnidadMedida',
                                    'PrecioRefUnitario','Subtotal']
    ocid_vector = [ocid] * len(productos_df)
    productos_df['Codigo'] = ocid_vector
    productos_df = productos_df[['Codigo','Categoria',
                                        'BienServicio','Cant',
                                            'UnidadMedida','PrecioRefUnitario',
                                            'Subtotal']]
    productos_global_df = pd.concat([productos_global_df, productos_df], ignore_index=True, axis=0) # Store the df in the final data frame

    # Get the qualification information (click on the qualification button)
    calificacion_button_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/ul/li[4]"
    calificacion_button_element = driver.find_element(By.XPATH, calificacion_button_xpath)
    calificacion_button_element.click()
    # Wait fot the page to load
    time.sleep(sleep_time)
    # Get the qualification information (extract the table)
    calificacion_table_xpath = "/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]"
    wait.until(EC.presence_of_element_located((By.XPATH, calificacion_table_xpath))) # Wait untile the table is load
    calificacion_table_element = driver.find_element(By.XPATH, calificacion_table_xpath)
    calificacion_table_html = calificacion_table_element.get_attribute('outerHTML')
    soup = BeautifulSoup(calificacion_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    calificacion_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    calificacion_df = pd.DataFrame(calificacion_table_data)   # Convert the extracted data into a pandas DataFrame
    calificacion_df = calificacion_df.dropna(how='all') # drop NA rows for all columns
    calificacion_df.columns = ['Parametro','Parametro','Procentaje']
    ocid_vector = [ocid] * len(calificacion_df)
    calificacion_df['Codigo'] = ocid_vector
    calificacion_df = calificacion_df[['Codigo','Parametro',
                                        'Parametro','Procentaje']]
    calificacion_global_df = pd.concat([calificacion_global_df, calificacion_df], ignore_index=True, axis=0) # Store the df in the final data frame

    # ver invitaciones and get the tenderers details and the awarded supplier
    ver_invitaciones_button_xpath ="/html/body/div[1]/div[5]/div/table[3]/tbody/tr/td/div/div[1]/div/div/div/ul/li/ul/a"
    ver_invitaciones_button_element = driver.find_element(By.XPATH, ver_invitaciones_button_xpath)
    ver_invitaciones_button_element.click()

    # Get the table from the tenderers details
    ver_invitaciones_table_xpath  = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/form/table"
    wait.until(EC.presence_of_element_located((By.XPATH, ver_invitaciones_table_xpath))) # Wait untile the table is load
    ver_invitaciones_table_element = driver.find_element(By.XPATH, ver_invitaciones_table_xpath)
    ver_invitaciones_table_html = ver_invitaciones_table_element.get_attribute('outerHTML')   
    soup = BeautifulSoup(ver_invitaciones_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    ver_invitaciones_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    ver_invitaciones_df = pd.DataFrame(ver_invitaciones_table_data)   # Convert the extracted data into a pandas DataFrame
    ver_invitaciones_df = ver_invitaciones_df.iloc[1:]
    ver_invitaciones_df.columns = ['Num','RazonSocial','Estado','FechaInvitacion','ProvinciaCanton','EstadoActualRUP'] # set column titles
    ocid_vector = [ocid] * len(ver_invitaciones_df)
    ver_invitaciones_df['Codigo'] = ocid_vector
    ver_invitaciones_df = ver_invitaciones_df[['Codigo','Num','RazonSocial','Estado','FechaInvitacion','ProvinciaCanton','EstadoActualRUP']]
    ver_invitaciones_df = ver_invitaciones_df[ver_invitaciones_df['Num'].notnull()] # remove NA rows
    ver_invitaciones_global_df = pd.concat([ver_invitaciones_global_df, ver_invitaciones_df], ignore_index=True, axis=0) # Store the df in the final data frame
    # Check the number of tenderers and extract all of them page by page
    total_cases_xpath = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/table/tbody/tr[2]/td"
    total_cases_element = driver.find_element(By.XPATH, total_cases_xpath)
    total_cases_text = total_cases_element.text
    total_cases_words = total_cases_text.split()   # Split the string into words
    total_cases_num   = int(total_cases_words[-1]) # Get the number of cases
    iter_num = math.ceil(total_cases_num / 20 )    # Total number of iterations

    if iter_num==2:
       # Click on the next page button
       nextp_button_xpath = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/table/tbody/tr[1]/td[3]/a"
       nextp_button = driver.find_element(By.XPATH, nextp_button_xpath)
       nextp_button.click()
       # Get the new table from page 2
       ver_invitaciones_table_xpath  = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/form/table"
       wait.until(EC.presence_of_element_located((By.XPATH, ver_invitaciones_table_xpath))) # Wait untile the table is load
       ver_invitaciones_table_element = driver.find_element(By.XPATH, ver_invitaciones_table_xpath)
       ver_invitaciones_table_html = ver_invitaciones_table_element.get_attribute('outerHTML')   
       soup = BeautifulSoup(ver_invitaciones_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
       ver_invitaciones_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
       ver_invitaciones_df = pd.DataFrame(ver_invitaciones_table_data)   # Convert the extracted data into a pandas DataFrame
       ver_invitaciones_df = ver_invitaciones_df.iloc[1:]
       ver_invitaciones_df.columns = ['Num','RazonSocial','Estado','FechaInvitacion','ProvinciaCanton','EstadoActualRUP'] # set column titles
       ocid_vector = [ocid] * len(ver_invitaciones_df)
       ver_invitaciones_df['Codigo'] = ocid_vector
       ver_invitaciones_df = ver_invitaciones_df[['Codigo','Num','RazonSocial','Estado','FechaInvitacion','ProvinciaCanton','EstadoActualRUP']]
       ver_invitaciones_df = ver_invitaciones_df[ver_invitaciones_df['Num'].notnull()] # remove NA rows
       ver_invitaciones_global_df = pd.concat([ver_invitaciones_global_df, ver_invitaciones_df], ignore_index=True, axis=0) # Store the df in the final data frame

    if iter_num>2:
       # Click on the next page button
       nextp_button_xpath = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/table/tbody/tr[1]/td[3]/a"
       nextp_button = driver.find_element(By.XPATH, nextp_button_xpath)
       nextp_button.click()
       # Get the new table from page 2
       ver_invitaciones_table_xpath  = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/form/table"
       wait.until(EC.presence_of_element_located((By.XPATH, ver_invitaciones_table_xpath))) # Wait untile the table is load
       ver_invitaciones_table_element = driver.find_element(By.XPATH, ver_invitaciones_table_xpath)
       ver_invitaciones_table_html = ver_invitaciones_table_element.get_attribute('outerHTML')   
       soup = BeautifulSoup(ver_invitaciones_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
       ver_invitaciones_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
       ver_invitaciones_df = pd.DataFrame(ver_invitaciones_table_data)   # Convert the extracted data into a pandas DataFrame
       ver_invitaciones_df = ver_invitaciones_df.iloc[1:]
       ver_invitaciones_df.columns = ['Num','RazonSocial','Estado','FechaInvitacion','ProvinciaCanton','EstadoActualRUP'] # set column titles
       ocid_vector = [ocid] * len(ver_invitaciones_df)
       ver_invitaciones_df['Codigo'] = ocid_vector
       ver_invitaciones_df = ver_invitaciones_df[['Codigo','Num','RazonSocial','Estado','FechaInvitacion','ProvinciaCanton','EstadoActualRUP']]
       ver_invitaciones_df = ver_invitaciones_df[ver_invitaciones_df['Num'].notnull()] # remove NA rows
       ver_invitaciones_global_df = pd.concat([ver_invitaciones_global_df, ver_invitaciones_df], ignore_index=True, axis=0) # Store the df in the final data frame
       # Click on the next page button (new since the page changed the position of the button)
       nextp_button_xpath = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/table/tbody/tr[1]/td[3]/a"
       nextp_button = driver.find_element(By.XPATH, nextp_button_xpath)
       nextp_button.click()
       # Now loop for the third up to the prior to last page
       for i in range(3,iter_num+1):
           print("Currently scrapping page: ", i, " of ", iter_num)
           # Sleep the system one second
           time.sleep(sleep_time)
           # Get the table from each iter
           ver_invitaciones_table_xpath  = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/form/table"
           wait.until(EC.presence_of_element_located((By.XPATH, ver_invitaciones_table_xpath))) # Wait untile the table is load
           ver_invitaciones_table_element = driver.find_element(By.XPATH, ver_invitaciones_table_xpath)
           ver_invitaciones_table_html = ver_invitaciones_table_element.get_attribute('outerHTML')   
           soup = BeautifulSoup(ver_invitaciones_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
           ver_invitaciones_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
           ver_invitaciones_df = pd.DataFrame(ver_invitaciones_table_data)   # Convert the extracted data into a pandas DataFrame
           ver_invitaciones_df = ver_invitaciones_df.iloc[1:]
           ver_invitaciones_df.columns = ['Num','RazonSocial','Estado','FechaInvitacion','ProvinciaCanton','EstadoActualRUP'] # set column titles
           ocid_vector = [ocid] * len(ver_invitaciones_df)
           ver_invitaciones_df['Codigo'] = ocid_vector
           ver_invitaciones_df = ver_invitaciones_df[['Codigo','Num','RazonSocial','Estado','FechaInvitacion','ProvinciaCanton','EstadoActualRUP']]
           ver_invitaciones_df = ver_invitaciones_df[ver_invitaciones_df['Num'].notnull()] # remove NA rows
           ver_invitaciones_global_df = pd.concat([ver_invitaciones_global_df, ver_invitaciones_df], ignore_index=True, axis=0) # Store the df in the final data frame
            # Test whether to continue or not
           if i < (iter_num):
              # Click on the next page button
              nextp_button_xpath = "/html/body/div/div[5]/div/table[2]/tbody/tr[5]/td/div[1]/table/tbody/tr[1]/td[3]/a"
              nextp_button = driver.find_element(By.XPATH, nextp_button_xpath)
              nextp_button.click()
           else:
              print("Scraping finished")
# Main function 
# Calls all the prior functions
def SERCOP_web_scrap_details(sdate_input,edate_input,ocid,sleep_time=0.5):
    # Set the computer to speak and define the global dataframes
    engine = pyttsx3.init()         # Call the voice engine
    engine.setProperty('rate', 150) # setting up new voice rate
    global descripcion_global_df, fechas_global_df, resumen_invitaciones_global_df, ver_invitaciones_global_df, ver_invitaciones_sinversa_global_df
    global productos_global_df, calificacion_global_df, award_global_df, award2_global_df, contract_global_df, contract2_global_df
    global respuesta_aceptacion_global_df

    # Call the main page to scrap
    url = 'https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/PC/buscarProceso.cpe?sg=1#'
    driver = webdriver.Chrome()
    driver.get(url)

    # Wait fot the page to load 
    time.sleep(sleep_time)
    wait  = WebDriverWait(driver, 10)
    
    # Click on the cookie button
    cookie_button = "/html/body/div/div[5]/div/div/div/div[2]/button"
    wait.until(EC.presence_of_element_located((By.XPATH, cookie_button)))
    html_content = driver.page_source
    soup = BeautifulSoup(html_content, 'html.parser')
    cookie_button = driver.find_element(By.XPATH, cookie_button)
    cookie_button.click()
    
    # Click on the process button id
    process_button_xpath = "/html/body/div/div[5]/div/form/table[1]/tbody/tr[7]/td[3]/input"
    process_button = driver.find_element(By.XPATH, process_button_xpath)
    process_button.send_keys(ocid)
    
    # Click on the dates button and change the data entry (use JavaScript to change the value of the input field)
    sdate_button_xpath = "/html/body/div/div[5]/div/form/table[1]/tbody/tr[8]/td[3]/table/tbody/tr/td[2]/input"
    sdate_button = driver.find_element(By.XPATH, sdate_button_xpath)
    edate_button_xpath = "/html/body/div/div[5]/div/form/table[1]/tbody/tr[8]/td[3]/table/tbody/tr/td[5]/input"
    edate_button = driver.find_element(By.XPATH, edate_button_xpath)
    sdate = "arguments[0].value = '" + sdate_input  + "';"    # User input
    edate = "arguments[0].value = '" + edate_input  + "';"    # User input
    driver.execute_script(sdate, sdate_button)
    driver.execute_script(edate, edate_button)

    # Get the captcha as an image and store it on the donwloads folder
    captcha_xpath = "/html/body/div/div[5]/div/form/table[2]/tbody/tr/td[10]/div/img[2]" # Xpath of the captcha
    num_pieces  = wb_scrap_fns.get_captcha_img(driver=driver,wait=wait,captcha_xpath=captcha_xpath)
    print(num_pieces)
    
    # Get the user attention (two beeps) and obligate the user to enter the captcha
    beepfrequency = 550; beepduration  = 350
    winsound.Beep(beepfrequency,beepduration)
    winsound.Beep(beepfrequency,beepduration)
    captcha_text = input("Please enter the captcha text: ") # Prior, manual process
    #captcha_text = wb_scrap_fns.captcha_by_pass(num_pieces)
    #print(captcha_text)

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
    
    # Check if the captcha was entered correctly
    try:
        # Contract summary information (click on the contract summary button)
        captcha_error_xpath = "/html/body/div/div[5]/div/form/div[2]/b/font"
        captcha_error_element = driver.find_element(By.XPATH, captcha_error_xpath)
        error_message = "Captcha incorrecto, repite" # Define the error message
        engine.say(error_message)                    # Make the computer speak
        engine.runAndWait()                          # Play the message
    
    except NoSuchElementException:
        print("Captcha bypassed correctly, continue")
        # Click on the process button id
        ocid_button_xpath = "/html/body/div/div[5]/div/form/div[2]/table[1]/tbody/tr[2]/td[1]/a"
        wait.until(EC.presence_of_element_located((By.XPATH, ocid_button_xpath)))
        ocid_button = driver.find_element(By.XPATH, ocid_button_xpath)
        ocid_button.click()
        # Get the table in the page and do some corrections
        descripcion_table_xpath = "/html/body/div/div[5]/div/table[3]/tbody/tr/td/div/div[2]/div/div[1]/fieldset/table[2]"
        wait.until(EC.presence_of_element_located((By.XPATH, descripcion_table_xpath)))
        descripcion_table_element = driver.find_element(By.XPATH, descripcion_table_xpath)
        descripcion_table_html = descripcion_table_element.get_attribute('outerHTML')
        soup = BeautifulSoup(descripcion_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
        descripcion_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
        descripcion_df = pd.DataFrame(descripcion_table_data)   # Convert the extracted data into a pandas DataFrame
        descripcion_df = descripcion_df.T                                   # Transpose the data frame
        descripcion_df_num_cols = descripcion_df.shape[1]
        # Get the dynamic dataframe, for cases in which Costodelevantamiento is not present
        if descripcion_df_num_cols == 14:
           descripcion_df.columns = ['Entidad', 'ObjetodeProceso', # Name the columns
                'Codigo','TipoCompra',
                'PresupuestoReferencialTotalSinIva','TipodeContratacion',
                'FormadePago','TipodeAdjudicacion',
                'PlazodeEntrega','VigenciadeOferta',
                'Funcionario','EstadodelProceso',
                'EstadoenelcualfinalizoelProceso','Descripcion']
           descripcion_df['Costosdelevantamiento'] = "NA"
           descripcion_df['VariacionMinimaOfertaDurantelaPuja'] = "NA"
        if descripcion_df_num_cols == 15:   
           descripcion_df.columns = ['Entidad', 'ObjetodeProceso', # Name the columns
                'Codigo','TipoCompra',
                'PresupuestoReferencialTotalSinIva','TipodeContratacion',
                'FormadePago','TipodeAdjudicacion',
                'PlazodeEntrega','VigenciadeOferta',
                'Funcionario','EstadodelProceso',
                'EstadoenelcualfinalizoelProceso','Descripcion',
                'Costosdelevantamiento']
           descripcion_df['VariacionMinimaOfertaDurantelaPuja'] = "NA"
        if descripcion_df_num_cols == 16:
           descripcion_df.columns = ['Entidad', 'ObjetodeProceso', # Name the columns
                'Codigo','TipoCompra',
                'PresupuestoReferencialTotalSinIva','TipodeContratacion',
                'FormadePago','TipodeAdjudicacion',
                'PlazodeEntrega','VigenciadeOferta',
                'Funcionario','EstadodelProceso',
                'EstadoenelcualfinalizoelProceso','Descripcion',
                'Costosdelevantamiento','VariacionMinimaOfertaDurantelaPuja']
        descripcion_global_df = pd.concat([descripcion_global_df, descripcion_df], ignore_index=True, axis=0) # Store the df in the final data frame
        # Get the type of procurement process and by that run the other functions
        tipo_contratacion = descripcion_df['TipodeContratacion'].tolist()
        tipo_contratacion = tipo_contratacion[0]
        print(tipo_contratacion)
    
        # Get the other dataframes with respect to the distinct types of procurement process
        if tipo_contratacion == "Cotización " :
           SERCOP_cotizacion_web_scrap(driver=driver,wait=wait,ocid=ocid)
        if tipo_contratacion == "Contratacion directa  ":
           SERCOP_contratacion_directa_web_scrap(driver=driver,wait=wait,ocid=ocid)
        if tipo_contratacion == "Publicación Especial":
           SERCOP_publicacion_especial_web_scrap(driver=driver,wait=wait,ocid=ocid)
        if tipo_contratacion == "Menor Cuantía ":
           SERCOP_menor_cuantia_web_scrap(driver=driver,wait=wait,ocid=ocid)
        if tipo_contratacion == "Subasta Inversa Electrónica ":
           SERCOP_subasta_inversa_web_scrap(driver=driver,wait=wait,ocid=ocid)
        if tipo_contratacion == "Licitación de Seguros ":
           SERCOP_licitacion_seguros_web_scrap(driver=driver,wait=wait,ocid=ocid)
    
        # Make the computer speak
        out_mess =  "Nico, iteracion completa"
        engine.say(out_mess) # Insert the message
        engine.runAndWait()                    # Play the message
        return out_mess

# Call the function
for i in range(6,num_iters):
  print("Currently the ocid: ", i, " of ", num_iters) # Print a message for the loop
  # Set the parameters
 # if ocid != "VPN-GADPSDT-06-2012"
  ocid        = ocids[i]          # Public procurement process id
  ocid_fecha  = ocids_fechas[i]   # Public procurement process date 
  sdate_input = ocid_fecha[1:11]  # Start date in the function format
  edate_input = ocid_fecha[1:11]  # End date in the function format
  print(ocid)
  print(sdate_input)
  print(edate_input)
  # Call the function
  SERCOP_web_scrap_details(sdate_input,edate_input,ocid,sleep_time)

# Save the dataframes
# Procedure to save the dataframes (works for elements between 10 and 99), needs an upgrade when it hits 100
sc_files = glob.glob(descripcion_path)                            # Get the files in the directory
sc_files_last6chars = [file[-6:] for file in sc_files]            # Get the last 6 characters of the file
sc_files_last_iter  = [file[:+2]  for file in sc_files_last6chars]  # Get the first character of the last 5 characters
sc_files_last_iter  = [file.replace("_","0") for file in sc_files_last_iter ] # Transform _ to 0
sc_files_last_iter = [int(elem) for elem in sc_files_last_iter]   # Convert the elements to integers
last_iter = max(sc_files_last_iter)                               # Get the maximum element
current_iter = last_iter + 1                                      # Get the next element
current_iter_text = str(current_iter)                             # Convert the element to string
current_iter_text
# Save the dataframes
descripcion_global_df.to_csv("data\\raw\\sercop_SOCE\\descripcion\\descripcion_iter_"+current_iter_text+".csv", index=False)                          # descripcion global dataframe
fechas_global_df.to_csv("data\\raw\\sercop_SOCE\\fechas\\fechas_iter_"+current_iter_text+".csv", index=False)                                           # fecha global dataframe
resumen_invitaciones_global_df.to_csv("data\\raw\\sercop_SOCE\\resumen_invitaciones\\resumen_invitaciones_iter_"+current_iter_text+".csv", index=False) # resumen invitaciones global dataframe
ver_invitaciones_global_df.to_csv("data\\raw\\sercop_SOCE\\ver_invitaciones\\ver_invitaciones_iter_"+current_iter_text+".csv", index=False)             # ver invitaciones global dataframe
ver_invitaciones_sinversa_global_df.to_csv("data\\raw\\sercop_SOCE\\ver_invitaciones_subasta_inversa\\ver_invitaciones_sinversa_iter_"+current_iter_text+".csv", index=False) # ver invitaciones sinversa global dataframe
productos_global_df.to_csv("data\\raw\\sercop_SOCE\\productos\\productos_iter"+current_iter_text+".csv", index=False)                                  # productos global dataframe
calificacion_global_df.to_csv("data\\raw\\sercop_SOCE\\calificacion\\calificacion_iter_"+current_iter_text+".csv", index=False)                         # calificacion global dataframe
award_global_df.to_csv("data\\raw\\sercop_SOCE\\award\\award_iter_"+current_iter_text+".csv", index=False)                                              # award global dataframe
award2_global_df.to_csv("data\\raw\\sercop_SOCE\\award2\\award2_iter_"+current_iter_text+".csv", index=False)                                           # award2 global dataframe
contract_global_df.to_csv("data\\raw\\sercop_SOCE\\contract\\contract_iter_"+current_iter_text+".csv", index=False)                                     # contract global dataframe
contract2_global_df.to_csv("data\\raw\\sercop_SOCE\\contract2\\contract2_iter_"+current_iter_text+".csv", index=False)                                  # contract2 global dataframe
respuesta_aceptacion_global_df.to_csv("data\\raw\\sercop_SOCE\\respuesta_aceptacion\\respuesta_aceptacion_iter_"+current_iter_text+".csv", index=False) # respuesta aceptacion global dataframe




######## ERROR HANDLING ########
#### PLEASE BE AWARE THAT THE PATHS IN THIS SECTION ARE 100% USER INPUT, BE CAREFULL WHEN USING THIS SECTION
problematic_iter = str(10)
special_descripcion_df = pd.read_csv("data\\raw\\sercop_SOCE\\descripcion\\descripcion_iter_"+problematic_iter+ ".csv") # Get the file that catches the problematic error
ocid_problem = "LI-INIAP-AC-001-12"                                                               # Select the problematic process
special_descripcion_df = special_descripcion_df[special_descripcion_df['Codigo'] != ocid_problem]  # Remove the problematic process
special_descripcion_df.to_csv("data\\raw\\sercop_SOCE\\descripcion\\descripcion_iter_"+problematic_iter+".csv", index=False)                          # descripcion global dataframe
print(special_descripcion_df)



# Test the function
ocid_problem  = "MCBS-EPMAPS-038-2014"
ocid_problem  = "MCBS-CDP-DF-008-2014"
problem_sdate = "2014-09-30"
problem_edate = "2014-09-30"
SERCOP_web_scrap_details(problem_sdate,problem_edate,ocid_problem,sleep_time)




## BLACK LIST OF OCIDS THAT ARE GHOSTS
ghosts_ocids = ["MCBS-SC-0023--2012 ","MCO-EEA--Z-001-2012 "]   # List of ghost ocids
ghosts_mess  = "Ghost ocids"                                    # Message to be added to the dataframe
ghosts_messv =  [ghosts_mess] * len(ghosts_ocids)               # Vector of messages
ghosts_df = pd.DataFrame({'Código':ghosts_ocids ,               # Create a dataframe
                          'GMessage': ghosts_messv})            # Create a dataframe
procesos_clean_df_m = procesos_clean_df.merge(ghosts_df, on='Código', how='left') # Left-join
procesos_clean_df_m2 = procesos_clean_df_m[procesos_clean_df_m['GMessage'].isnull()] # Filter the processes that have not been scrapped



filtered_df = procesos_clean_df.loc[procesos_clean_df['Código'] == "MCO-EEA--Z-001-2012 "]
print(filtered_df)