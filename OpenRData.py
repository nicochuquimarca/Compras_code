# Tenders information
import os, pyreadr, pretty_errors, pandas as pd # Import libraries
from IPython.display import display # Import display function
# Set the working directory
wd_path = "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador" 
os.chdir(wd_path)
print(os.getcwd())

# Open a dta file
fpath = "data/final/ocds_ecu.dta"
df = pd.read_stata(fpath)
# Get a sneak peak of the data
print(df.head()) # Ok I have the data, there is no need to do more for this now
varnames = df.columns

## This is cool for now, but I need to get the data from the OCDS API, so I will do it on R since I am more familiar with it
df = df[['ocid', 'award_id']]



