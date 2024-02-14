# Replicate the error I have been finding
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
sleep_time                     = 0.5                    # Time to wait for the page to load
test_iter_num                  = 3                     # Number of iterations
descripcion_global_df          = pd.DataFrame()         # descripcion global dataframe
fechas_global_df               = pd.DataFrame()         # fecha global dataframe
resumen_invitaciones_global_df = pd.DataFrame()         # resumen invitaciones global dataframe
ver_invitaciones_global_df     = pd.DataFrame()         # ver invitaciones global dataframe
productos_global_df            = pd.DataFrame()         # productos global dataframe
calificacion_global_df         = pd.DataFrame()         # calificacion global dataframe
award_global_df                = pd.DataFrame()         # award global dataframe
award2_global_df               = pd.DataFrame()         # award2 global dataframe
contract_global_df             = pd.DataFrame()         # contract global dataframe
contract2_global_df            = pd.DataFrame()         # contract2 global dataframe
respuesta_aceptacion_global_df = pd.DataFrame()         # respuesta aceptacion global dataframe      
# Test
# Test menor cuantia
ocid        = "SIE-GPA-004-2012" # Public procurement process id
sdate_input = "2012-01-31"       # Start date in the function format
edate_input = "2012-01-31"       # End date in the function format

# Set the computer to speak and define the global dataframes
engine = pyttsx3.init()         # Call the voice engine
engine.setProperty('rate', 150) # setting up new voice rate
    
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
descripcion_global_df = pd.concat([descripcion_global_df, descripcion_df], ignore_index=True, axis=0) # Store the df in the final data frame}



"Subasta Inversa Electrónica "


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