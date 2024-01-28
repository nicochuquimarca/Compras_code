                # Oil Shocks on private sector companies #
# SOCE SERCOP web scrapping: Individual procces scrap #
# Objective: SERCOP data web scrapping 
# Author   : Nicolás Chuquimarca

# 0. Packages and working directory
import os, time, winsound, math, pyttsx3
os.chdir("C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\Compras_code\\source_code")
import wb_scrap_fns
import pandas as pd
pd.set_option('display.max_columns', None)  # Show all the columns in a df
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
os.chdir("C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador")

# Global parameters to test the new script
sdate_input = "2018-01-01"
edate_input = "2018-03-31"
ocid = ".COTBS.-UTA-001-2018"
sleep_time = 0.5

# Set the computer to speak
engine = pyttsx3.init()         # Call the voice engine
engine.setProperty('rate', 150) # setting up new voice rate

# Call the main page to scrap
url = 'https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/PC/buscarProceso.cpe?sg=1#'
driver = webdriver.Chrome()
driver.get(url)

# Wait fot the page to load 
time.sleep(sleep_time)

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



## I am stuck here since I do not know how to falsify the captcha error (that is, when the user does good)

# Check if the user inputed correctly the captcha
captcha_incorrecto_xpath = "/html/body/div/div[5]/div/form/div[2]/b/font"
captcha_incorrecto_xpath = "/html/body/div/div[5]/div/form/div[2]/b/font"
captcha_incorrecto_element = driver.find_element(By.XPATH, captcha_incorrecto_xpath)
captcha_incorrecto_message = captcha_incorrecto_element.text
print(captcha_incorrecto_message)



# Sleep the driver to let the driver load
time.sleep(sleep_time*2) # Because we do not know the constant speed of the web page

if captcha_incorrecto_element:
    print("You misspelled the captcha code")
    # Make the computer speak
    engine.say("Nico fachero facherito, te jalaste el captcha") # Insert the message
    engine.runAndWait()                  # Play the message
else:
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
    descripcion_df.columns = ['Entidad', 'ObjetodeProceso', # Name the columns
                'Codigo','TipoCompra',
                'PresupuestoReferencialTotalSinIva','TipodeContratacion',
                'FormadePago','TipodeAdjudicacion',
                'PlazodeEntrega','VigenciadeOferta',
                'Funcionario','EstadodelProceso',
                'EstadoenelcualfinalizoelProceso','Descripcion',
                'Costosdelevantamiento']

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
    fechas_col1 = ['FechadePublicacion', 'FechaLimitedePreguntas',
                'FechaLimitedeRespuestas','FechaLimitedePropuestas',
                'FechaAperturadeOfertas','FechaEstimadadeAdjudicacion']
    ocid_vector = [ocid] * len(fechas_df)
    fechas_df['TipoFecha'] = fechas_col1
    fechas_df['Codigo'] = ocid_vector
    fechas_df = fechas_df[['Codigo','TipoFecha', 'Fecha', 'ComentarioFecha']]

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

    # contract information (extract the table)
    contract_table_xpath = "/html/body/div/div[5]/div/form/table/tbody/tr[18]/td/table/tbody/tr[3]"
    contract_table_element = driver.find_element(By.XPATH, contract_table_xpath)
    contract_table_html = contract_table_element.get_attribute('outerHTML')
    soup = BeautifulSoup(contract_table_html, 'html.parser')    # Parse the HTML content with BeautifulSoup
    contract_table_data = [[cell.text for cell in row.find_all('td')] for row in soup.find_all('tr')] # Extract the table rows and columns with BeautifulSoup
    contract_df = pd.DataFrame(contract_table_data)   # Convert the extracted data into a pandas DataFrame
    contract_df = contract_df.iloc[2:]  # Keep rows from the third one onwards
    contract_df.columns = ['Num','RUC','RazonSocial','MontoContractual','PlazoContractual',
                        'PlazoContraEntrega','RenunciaAnticipo','AnticipoPorcentaje',
                            'AnticipoValor','ContratoInicia','FechaSuscripcionContrato',
                            'FechaNotificacionAnticipo','FechaOtraCondicion',
                            'NumeroEntregasParciales','FechaTerminacionContrato',
                            'AdministradorContrato']
    ocid_vector = [ocid] * len(contract_df)
    contract_df['Codigo'] = ocid_vector
    contract_df = contract_df[['Num','RUC','RazonSocial','MontoContractual',
                'PlazoContractual','PlazoContraEntrega','RenunciaAnticipo',
                'AnticipoPorcentaje','AnticipoValor','ContratoInicia',
                'FechaSuscripcionContrato','FechaNotificacionAnticipo',
                'FechaOtraCondicion','NumeroEntregasParciales',
                'FechaTerminacionContrato','AdministradorContrato']]


# Test all the dataframes extracted so far
print(descripcion_df)
print(fechas_df)
print(resumen_invitaciones_df)
print(productos_df)
print(calificacion_df)
print(award_df)
print(contract_df)