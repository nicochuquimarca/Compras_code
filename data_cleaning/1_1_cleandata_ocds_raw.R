                  # Oil Shocks on private sector companies #
                   # Open Purchase Portal data cleansing #
# Objective    : Clean the transactions between the Ecuadorian government and private companies 
# Author       : Nicolás Chuquimarca, USFQ
# Date created : 2023-09-04
# Last date mod: 2024-07-22

# S0: Preamble ----
  # S0.1: Package setup
  (lapply(c("tidyverse","readxl","data.table", "foreach", "doSNOW", "parallel",
            "foreign","haven","janitor","openxlsx"), library, character.only = T))
  # S0.2: Parallel Setup
  n.cores <- parallel::detectCores() - 1
  my.cluster <- parallel::makeCluster(n.cores, type = "PSOCK")
  registerDoSNOW(my.cluster)
  # S0.3 Set up data paths, working directory and call source code
  # Paths
  scod_path <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/Compras_code/source_code/cleandata_fns.R" # Source code paths
  ocds_ddir <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/raw/sercop"                  # OCDS (SERCOP) data
  srir_ddir <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/raw/catastro_sri"            # SRI registry data
  global_wd <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador"
  # Working directory and source code
  setwd(global_wd)
  source(scod_path)
  clusterExport(cl = my.cluster, varlist = c("scod_path")) # Export source code to the cluster
  clusterEvalQ(cl = my.cluster, expr = {source(scod_path)}) # Source code in parallel computing 
# S0. end ----

# S1: Clean all files (OCDS (SERCOP) and SRI registry) ----
starttime <- Sys.time() # Check perfomance
  # S1.1 OCDS (SERCOP)
  setwd(ocds_ddir)          # Temporary wd change
  files <- list.files(".")  # List all the files (fn input)
  wd    <- getwd()          # Data main folder as wd (fn input)
  ocds_ecu <- foreach(f=files,.packages = c("tidyverse","readxl"),.combine = "rbind") %dopar% {
              a <- clean_file(f,wd)
  }
  # S1.2 SRI registry
  setwd(srir_ddir)          # Temporary wd change
  files <- list.files(".")  # List all the files (fn input)
  wd    <- getwd()          # Data main folder as wd (fn input)
  sri_reg <- foreach(f=files,.packages = c("tidyverse","readxl"),.combine = "rbind") %dopar% {
    a <- clean_sri_file(f,wd)
  }
  # S1.2.1 SRI registry in parallel computing
  sri_reg_parallel <- clean_sri_file_parallel(working_directory=srir_ddir)
  sri_reg_supps <- sri_supp_tend_clean(sri_reg,type="suppliers") # SRI registry for the suppliers
  # S1.3 Merge OCDS and SRI data for the buyers and suppliers
  ocds_ecu <- merge(ocds_ecu,sri_reg,      by="buyer_id2",all.x=T)    # Adds ciiu to buyers
  ocds_ecu <- merge(ocds_ecu,sri_reg_supps,by="supplier_id2",all.x=T) # Adds ciiu to suppliers
  ocds_ecu <- ciiu_levels(df=ocds_ecu,type="buyers,suppliers")        # Adds all the ciiu levels
  ocds_ecu <- format_ocds_ecu(ocds_ecu)                               # Format, select variables
# S1 end ----

# S2. Save data ----
  # S2.1 Save the data in R format
  outpth <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/final/ocds_ecu" # Declare the file path
  save(ocds_ecu, file = paste0(outpth,".Rdata")) # R format
  # s2.2 Performance check
  endtime <- Sys.time()
  print("OCDS and SRI data clean!")
  print(endtime-starttime)
# S2. end , end of file ---