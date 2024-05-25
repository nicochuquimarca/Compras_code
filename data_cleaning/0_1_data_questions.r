                  # Oil Shocks on private sector companies #
                   # Open Purchase Portal data cleansing #
# Objective    : Get a notion of the extent of the Kapak shared data 
# Author       : Nicolás Chuquimarca, USFQ
# Date created : 2023-04-23
# Last date mod: 2024-04-23

# S0: Preamble ----
 # S0.1: Package setup
 (lapply(c("tidyverse","readxl","data.table", "foreach", "doSNOW", "parallel",
           "foreign","haven","janitor","openxlsx"), library, character.only = T))
 # S0.2: Parallel Setup
 n.cores <- parallel::detectCores() - 1
 my.cluster <- parallel::makeCluster(n.cores, type = "PSOCK")
 registerDoSNOW(my.cluster)
 # S0.3 Set up data paths, working directory and call source code
 scod_path <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/Compras_code/source_code/cleandata_fns.R" # Source code paths
 global_wd <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador"
 wd0       <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/raw/sercop_SOCE/procesos"
 wd1       <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/raw/sercop_SOCE/procesos_rcheck"
 wd2       <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/raw/sercop_SOCE/procesos_rcheck2"
 setwd(global_wd)  # Set-up the global wd
 source(scod_path) # Call the source code
# S0 end ----

# S1: Open SOCE directly scrapped processes ---- 
 fs0 <- soce_list_files(wd=wd0,global_wd=global_wd)   # List all the files (Scrap #1)
 fs1 <- soce_list_files(wd=wd1,global_wd=global_wd)   # List all the files (Scrap #2)
 fs2 <- soce_list_files(wd=wd2,global_wd=global_wd)   # List all the files (Scrap #3)
 p_packs <- c("tidyverse","readxl")                   # Packages that will be called to the parallel processors
 processes_r0 <- foreach(f=fs0,.packages = p_packs,   # Call a parallel process
                        .combine = "rbind") %dopar% { # Call a parallel process
             a <- soce_processes(wd=wd0,file_path=f)  # Merge all the SOCE processes (Scrap #1)
 }                                                    # End the parallel process
 processes_r1 <- foreach(f=fs1,.packages = p_packs,   # Call a parallel process 
                        .combine = "rbind") %dopar% { # Call a parallel process
             a <- soce_processes(wd=wd1,file_path=f)  # Merge all the SOCE processes (Scrap #2)
 }                                                    # End the parallel process
 processes_r2 <- foreach(f=fs2,.packages = p_packs,   # Call a parallel process
                        .combine = "rbind") %dopar% { # Call a parallel process
             a <- soce_processes(wd=wd2,file_path=f)  # Merge all the SOCE processes (Scrap #3)
 }                                                    # End the parallel process
# S1. end ----
 
# S2: Open Kapak data in the 2012-2014 time span ---- 
 # S2.1 Open SIE data 
 file_path  <- "./data/raw/Kapak/02_adjudicaciones de procesos sie finalizados.csv"   # File path
 sie <- read.csv(file_path,header = T)                                                # Open the file
 sie <- format_kapak_sie_12_14_03(sie)                                                # Do some minimal formatting
 # S2.2 Open GEN data
 file_path    <- "./data/raw/Kapak/03_adjudicaciones de procesos pub finalizados.csv"  # Publicacion file path
 adj_pub_fin  <- read.csv(file_path,header = T)                                        # Open publicacion the file
 file_path    <- "./data/raw/Kapak/04_adjudicaciones de procesos emps finalizados.csv" # Empresas publicas, mercantiles y subsidiarias
 adj_emps_fin <- read.csv(file_path,header = T)                                        # Open Empresas Públicas, Mercantiles y Subsidiarias
 gen  <- rbind(adj_pub_fin,adj_emps_fin)                                               # Merge in a single GEN file
 rm(adj_pub_fin,adj_emps_fin,file_path)                                                # Remove non-used dfs
# S2. end -----
 
# S3. Answer the questions ----
 # S3.1 Question inputs 
 money_r0 <- sum(processes_r0$presupuesto,na.rm = T) # Money in the scrap #1 
 money_r1 <- sum(processes_r1$presupuesto,na.rm = T) # Money in the scrap #2
 money_r2 <- sum(processes_r2$presupuesto,na.rm = T) # Money in the scrap #3
 money_ka <- sum(sie$award_amount,na.rm=T) + sum(gen$presupuesto_referencial, na.rm=T) # Money in the Kapak data
 awards_r0 <- nrow(processes_r0)    # Transactions number in scrap #1
 awards_r1 <- nrow(processes_r1)    # Transactions number in scrap #2
 awards_r2 <- nrow(processes_r2)    # Transactions number in scrap #3
 awards_ka <- nrow(sie) + nrow(gen) # Transactions number in Kapak data
 # Q1. What % of the $ do we have under the Kapak data?
 q1 <- 100* (money_ka / money_r0)
 # Q2. What % of the # of contract awards we have under the Kapak data?
 q2 <- 100 * (awards_ka/ awards_r0)
# S3. end, end of file ---- 