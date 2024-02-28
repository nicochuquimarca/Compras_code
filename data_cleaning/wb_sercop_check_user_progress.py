                # Oil Shocks on private sector companies #
# SOCE SERCOP web scrapping: Individual proccess scrap #
# Objective: SERCOP data web scrapping 
# Author   : Nicolás Chuquimarca

# Check the individual progress of the users in the SERCOP web scrapping task

# 0. Packages and working directory
import os, glob, io, pandas as pd, numpy as np
pd.set_option('display.max_columns', None)  # Show all the columns in a df
os.chdir("C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador")

# 1. Ocids for all users (as distributed)
ocids_all_users = "C:\\Users\\nicoc\\OneDrive - Universidad San Francisco de Quito\\SERCOP_data_cleaning\\data\\procesos\\*.csv"
ocids_all_files = glob.glob(ocids_all_users)
df_list = []
for file in ocids_all_files:
    df = pd.read_csv(file)
    df_list.append(df)
ocids_users_df = pd.concat(df_list, ignore_index=True)
del df_list

# 2. Open the ghosts ocids
ghosts_path      = "C:\\Users\\nicoc\\OneDrive - Universidad San Francisco de Quito\\SERCOP_data_cleaning\\data\\ghosts_ocids\\ghosts_ocids.csv"
ghosts_ocids_df  = pd.read_csv(ghosts_path)    

# 3. Get the total number of proccesses
total_ocids = ocids_users_df.shape[0]  - ghosts_ocids_df.shape[0]

# 4. Get the ocids that have been scrapped by users
def user_progress(user):
    files_path = "C:\\Users\\nicoc\\OneDrive - Universidad San Francisco de Quito\\SERCOP_data_cleaning\\data\\descripcion\\" + user + "\\*.csv"
    files = glob.glob(files_path)
    df_list = []
    for file in files:
        df = pd.read_csv(file)
        df_list.append(df)
    out_df = pd.concat(df_list, ignore_index=True)
    del df_list
    return out_df
# Progress done by each user 
dcarrera_df = user_progress("dcarrera")
jparedes_df = user_progress("jparedes")
nchuquimarca_df = user_progress("nchuquimarca")
jporellana_df = user_progress("jporellana")
users_progress = pd.concat([dcarrera_df, jparedes_df, nchuquimarca_df, jporellana_df], ignore_index=True) # Concatenate the dataframes vertically
user_progess_num = users_progress.shape[0]

# Pending
pending = total_ocids - user_progess_num
percentage_done = (user_progess_num / total_ocids) * 100
percentage_pending = 100 - percentage_done
# Print the results
percentage_done 
percentage_pending