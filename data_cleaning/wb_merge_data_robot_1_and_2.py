                # Oil Shocks on private sector companies #
# SOCE SERCOP web scrapping: Merge the dataframes #
# Objective: SERCOP data web scrapping 
# Author   : Nicolás Chuquimarca

# Load packages and set working directory
import pandas as pd
pd.set_option('display.max_columns', None)  # Show all the columns in a df
import glob, os
os.chdir("C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\procesos")

# Get a list of all csv files in the target directory
files = glob.glob("C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\raw\\sercop_SOCE\\procesos\\*.csv")

# Declare an empty dataframe
df_list = []

# Loop through the list of files and read each one into a dataframe
for file in files:
    df = pd.read_csv(file)
    df_list.append(df)

# Concatenate all the dataframes in the list into one dataframe
procesos_df = pd.concat(df_list, ignore_index=True)

# Delete the list of dataframes to release memory
del df_list

# Save the final dataframe as a csv file ()
# procesos_df.to_csv("C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador\\data\\final\\sercop_12_14\\procesos.csv", index=False)

