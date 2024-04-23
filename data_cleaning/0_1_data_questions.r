                  # Oil Shocks on private sector companies #
                   # Open Purchase Portal data cleansing #
# Objective    : Get a notion of the extent of the Kapak shared data 
# Author       : Nicolás Chuquimarca, USFQ
# Date created : 2023-04-23
# Last date mod: 2024-04-23

# S0: Preamble ----
# S0.1: Package setup
(lapply(c("tidyverse","readxl","data.table", "foreach", "doSNOW", "parallel",
          "foreign","haven","janitor"), library, character.only = T))
# S0.2: Parallel Setup
n.cores <- parallel::detectCores() - 1
my.cluster <- parallel::makeCluster(n.cores, type = "PSOCK")
registerDoSNOW(my.cluster)
# S0.3 Set up data paths, working directory and call source code
# Paths
scod_path <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/Compras_code/source_code/cleandata_fns.R" # Source code paths
global_wd <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador"
# Working directory and source code
setwd(global_wd)
source(scod_path)
# S0 end ----

# S1: Open SOCE directly scrapped processes


