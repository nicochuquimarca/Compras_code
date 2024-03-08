                # Oil Shocks on private sector companies #
# SOCE SERCOP web scrapping: Individual proccess scrap #
# Objective: SERCOP data web scrapping 
# Author   : Nicolás Chuquimarca

# Get the ghosts ocids and remove them to avoid errors for users#

# 0. Packages and working directory
import os, glob, io, pandas as pd, numpy as np
pd.set_option('display.max_columns', None)  # Show all the columns in a df
os.chdir("C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador")

# 1. Load the ocids users get
users_data_p = "C:\\Users\\nicoc\\OneDrive - Universidad San Francisco de Quito\\SERCOP_data_cleaning\\data\\procesos\\*.csv"
sc_files = glob.glob(users_data_p)                 # Get the files in the directory
df_list = []                                           # Declare an empty dataframe
for file in sc_files:                                  # Start the loop
    df = pd.read_csv(file)                             # Open the file
    df_list.append(df)                                 # Append the file to the list
procesos_sc_df = pd.concat(df_list, ignore_index=True) # Concatenate the dfs into one dataframe
del df_list                                            # Delete the list of dfs to release memory

# 2. Load the ocids with the new scrap
new_scrap_p = "C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\procesos_rcheck\\*.csv"
nsc_files = glob.glob(new_scrap_p)                 # Get the files in the directory
df_list = []                                           # Declare an empty dataframe
for file in nsc_files:                                 # Start the loop
    df = pd.read_csv(file)                             # Open the file
    df_list.append(df)                                 # Append the file to the list
procesos_nsc_df = pd.concat(df_list, ignore_index=True) # Concatenate the dfs into one dataframe
del df_list                                            # Delete the list of dfs to release memory
mess = "Ocid in the new scrap"                       # Message to print
mess_vec = [mess] * len(procesos_nsc_df)              # Create a vector with the message
procesos_nsc_df['Message'] = mess_vec                 # Add the message to the dataframe
procesos_nsc_df = procesos_nsc_df[['Código','Message']] # Keep only the ocid and the message

# 3. Get the ocids that are not in the new scrap
procesos_df = procesos_sc_df.merge(procesos_nsc_df, on='Código', how='left') # Left-join
procesos_df = procesos_df[procesos_df['Message'].isnull()]                   # Filter the processes that have not been scrapped
procesos_df['Anio'] = procesos_df['AnioMes'].str.slice(0, 4)                 # Get the year

# 4. Save the ocids that are not in the new scrap
unique_anios = procesos_df['Anio'].unique()                       # Get the unique years
procesos_df_filtered = procesos_df[(procesos_df['Anio'] =="2012") |
                                   (procesos_df['Anio'] =="2013") |
                                   (procesos_df['Anio'] =="2014") ] # Filter the years that have been scrapped 2 times
unique_anios_f = procesos_df_filtered['Anio'].unique()             # Check the filter
ghosts_df = procesos_df_filtered[['Código']]
ghosts_path = "C:\\Users\\nicoc\\OneDrive - Universidad San Francisco de Quito\\SERCOP_data_cleaning\\data\\ghosts_ocids\\ghosts_ocids.csv"
ghosts_df.to_csv(ghosts_path, index=False) # Save the ocids that are not in the new scrap

# What percentage of the ocids are ghosts?
procesos_sc_df['Anio'] = procesos_sc_df['AnioMes'].str.slice(0, 4)
procesos_f_years = procesos_sc_df[(procesos_sc_df['Anio'] == "2012") |
                                  (procesos_sc_df['Anio'] == "2013") |
                                  (procesos_sc_df['Anio'] == "2014")]
ghosts_ocids_num = ghosts_df.shape[0]
total_ocids_num_f = procesos_f_years.shape[0]
ghosts_p = (ghosts_ocids_num / total_ocids_num_f) * 100
ghosts_p_s = str(ghosts_p)
ghosts_mess = "Nico, the percentage of ghosts ocids in the doubled checked years is " + ghosts_p_s + "%" 
print(ghosts_mess)