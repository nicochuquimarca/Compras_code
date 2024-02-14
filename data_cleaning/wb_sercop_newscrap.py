                # Oil Shocks on private sector companies #
# SOCE SERCOP web scrapping: Individual procces scrap #
# Objective: SERCOP data web scrapping 
# Author   : Nicolás Chuquimarca

# Emy and Jorge Feedback: Do not program an exact if, but rather a contained list. Deal with special characters, by deleting the
#                         special characters and replacing them with regultar letters.

# List of pending job: 
# 1. Add one column in the descripcion dataframes for iterations 1-4
# 2. Get the tenderers information in the case when tipo_contratacion = "Subasta Inversa"
# 3.  

# 0. Packages and working directory
import os, time, winsound, math, pyttsx3, glob
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
pd.set_option('display.max_columns', None)  # Show all the columns in a df
os.chdir("C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador")

# Global dataframes and parameters
sleep_time                     = 0.5             # Time to wait for the page to load
test_iter_num                  = 3               # Number of iterations
descripcion_global_df          = pd.DataFrame()  # descripcion global dataframe
fechas_global_df               = pd.DataFrame()  # fecha global dataframe
resumen_invitaciones_global_df = pd.DataFrame()  # resumen invitaciones global dataframe
ver_invitaciones_global_df     = pd.DataFrame()  # ver invitaciones global dataframe
productos_global_df            = pd.DataFrame()  # productos global dataframe
calificacion_global_df         = pd.DataFrame()  # calificacion global dataframe
award_global_df                = pd.DataFrame()  # award global dataframe
award2_global_df               = pd.DataFrame()  # award2 global dataframe
contract_global_df             = pd.DataFrame()  # contract global dataframe
contract2_global_df            = pd.DataFrame()  # contract2 global dataframe
respuesta_aceptacion_global_df = pd.DataFrame()  # respuesta aceptacion global dataframe

# Open the csv files and filter get the codes that will be used
procesos_df = pd.read_csv("data\\final\\sercop_12_14\\procesos.csv")
procesos_df = procesos_df[procesos_df['Estado del Proceso'] == '\nFinalizada']
# Open the processes that have already been scrapped and prepare for a left join
sc_files = glob.glob("C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\descripcion\\*.csv")
df_list = []                                           # Declare an empty dataframe
for file in sc_files:                                  # Open the files and append them to the list
    df = pd.read_csv(file)
    df_list.append(df)
procesos_sc_df = pd.concat(df_list, ignore_index=True) # Concatenate the dfs into one dataframe
del df_list                                            # Delete the list of dfs to release memory
mess = "Process already scrapped"                      # Create a message vector
mess_vector = [mess] * len(procesos_sc_df)             # Create a message vector
procesos_sc_df['Message'] = mess_vector                # Add the message vector to the dataframe
procesos_sc_df = procesos_sc_df[['Codigo','Message']]  # Keep only the relevant columns
procesos_sc_df = procesos_sc_df.rename(columns={'Codigo': 'Código'}) # Rename the column to match the other dataframe
procesos_sc_df['Código'] = procesos_sc_df['Código'].astype(str) + ' ' # Add a space to the right of the string
# Left-join and filter to get only the processes that have not been scrapped
procesos_df = procesos_df.merge(procesos_sc_df, on='Código', how='left')
procesos_clean_df = procesos_df[procesos_df['Message'].isnull()]

# Set the ocids to be searched
ocids        = procesos_clean_df['Código'].tolist()
ocids_fechas = procesos_clean_df['Fecha de Publicación'].tolist()
num_iters = len(ocids)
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
    
    # Get the types of dates depeding on the type of procurement process
    fechas_col1 = ['FechadePublicacion',     'FechaLimitedePreguntas',
                      'FechaLimitedeRespuestas','FechaLimitedePropuestas',
                      'FechaAperturadeOfertas', 'FechaEstimadadeAdjudicacion']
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
    fechas_col1 = ['FechadePublicacion',     'FechaLimitedePreguntas',
                   'FechaLimitedeRespuestas','FechaLimiteEntregaOfertas',
                   'FechaAperturadeOfertas','FechaInicioEvaluacionOferta',
                   'FechaLimiteResultadosFinales','FechaEstimadadeAdjudicacion']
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
  # Get the types of dates depeding on the type of procurement process
  fechas_col1 = ['FechadePublicacion', 
                'FechaLimiteAceptacionProveedor',
                'FechaLimitedePreguntas',
                'FechaLimitedeRespuestas',
                'FechaLimitedePropuestas',
                'FechaAperturadeOfertas', 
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
  # Get the table from the tenderers details
  ver_invitaciones_table_xpath  = "/html/body/div/div[5]/div[1]/div[2]/table/tbody/tr[5]/td"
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
  ver_invitaciones_df = ver_invitaciones_df[ver_invitaciones_df['Estado'].notnull()] # remove NA rows
  ver_invitaciones_global_df = pd.concat([ver_invitaciones_global_df, ver_invitaciones_df], ignore_index=True, axis=0) # Store the df in the final data frame
# tipo_contratacion = "Subasta inversa"
def SERCOP_subasta_inversa_web_scrap(driver,wait,ocid):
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



#################
# Main function #
#################  
def SERCOP_web_scrap_details(sdate_input,edate_input,ocid,sleep_time=0.5):
    # Set the computer to speak and define the global dataframes
    engine = pyttsx3.init()         # Call the voice engine
    engine.setProperty('rate', 150) # setting up new voice rate
    global descripcion_global_df, fechas_global_df, resumen_invitaciones_global_df, ver_invitaciones_global_df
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
    
    # Make the computer speak
    out_mess =  "Nico, iteracion completa"
    engine.say(out_mess) # Insert the message
    engine.runAndWait()                    # Play the message
    return out_mess

# Call the function
for i in range(0,num_iters):
  print("Currently the ocid: ", i, " of ", num_iters) # Print a message for the loop
  # Set the parameters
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
  
# Procedure to save the dataframes (works for elements between 1 and 9), needs an upgrade when it hits 10
sc_files_last5chars = [file[-5:] for file in sc_files]            # Get the last 5 characters of the file
sc_files_last_iter  = [file[0]  for file in sc_files_last5chars]  # Get the first character of the last 5 characters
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
productos_global_df.to_csv("data\\raw\\sercop_SOCE\\productos\\productos_iter"+current_iter_text+".csv", index=False)                                  # productos global dataframe
calificacion_global_df.to_csv("data\\raw\\sercop_SOCE\\calificacion\\calificacion_iter_"+current_iter_text+".csv", index=False)                         # calificacion global dataframe
award_global_df.to_csv("data\\raw\\sercop_SOCE\\award\\award_iter_"+current_iter_text+".csv", index=False)                                              # award global dataframe
award2_global_df.to_csv("data\\raw\\sercop_SOCE\\award2\\award2_iter_"+current_iter_text+".csv", index=False)                                           # award2 global dataframe
contract_global_df.to_csv("data\\raw\\sercop_SOCE\\contract\\contract_iter_"+current_iter_text+".csv", index=False)                                     # contract global dataframe
contract2_global_df.to_csv("data\\raw\\sercop_SOCE\\contract2\\contract2_iter_"+current_iter_text+".csv", index=False)                                  # contract2 global dataframe
respuesta_aceptacion_global_df.to_csv("data\\raw\\sercop_SOCE\\respuesta_aceptacion\\respuesta_aceptacion_iter_"+current_iter_text+".csv", index=False) # respuesta aceptacion global dataframe