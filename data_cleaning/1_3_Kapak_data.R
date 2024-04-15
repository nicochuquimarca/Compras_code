                  # Oil Shocks on private sector companies #
# Clean the 2012-2014 period public procurement processes
# Objective    : Clean the transactions between the Ecuadorian government and private companies 
# Author       : Nicolás Chuquimarca, USFQ
# Date created : 2024-03-18
# Last date mod: 2024-04-15


# S0: Preamble ----
  # S0.1: Package setup
  packs <- list("dplyr","tidyr","jsonlite","foreach","data.table","doSNOW",
                "parallel","foreign","haven","janitor","openxlsx")  # Declare packages
  lapply(packs,library, character.only=T)                           # Call packages
  # S0.2: Parallel setup
  n.cores <- parallel::detectCores() - 1
  my.cluster <- parallel::makeCluster(n.cores, type = "PSOCK")
  registerDoSNOW(my.cluster)
  # S0.3: Set the wd, call the source code, and clean some prior paths
  global_wd <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador"
  setwd(global_wd)
  scp <- "./Compras_code/source_code/cleandata_fns.R"
  source(scp)
  rm(packs,scp)
# End of S0 ----
  

# S1: Prepare ruc_name data from 15-23 to retrieve RUC ids for 12-14 ----
  # S1.0  2015-2023 information on name and Ruc ids
  load("./data/final/ocds_ecu.Rdata") # Open 2015-2023 data
  df_list <- ruc_name_clean(ocds_ecu)   # Get names and Ruc
  ruc_name_u <- df_list[[1]]                # Unique name-ruc
  ruc_name_d <- df_list[[2]]                # Non-unique name-ruc
  # S1.1 Handle name-ruc duplicates
  dup_fpath <- "./data/raw/Kapak/ocds_ruc_name_dup.xlsx" # Check the non-unique name-ruc
  df_list <- ruc_name_d_sri_clean(ruc_name_d,dup_fpath)  # Function that 
  ruc_name_d_corrected  <- df_list[[1]]
  ruc_name_d_ncorrected <- df_list[[2]]
  # S2.2 Insert the manually searched name-ruc combinations
  man_fpath  <- "./data/raw/Kapak/publ_ruc_name_man.xlsx" # Manually ruc name assignations
  ruc_name_m <- manual_ruc_name(man_fpath)
  # S2.3 Merge the revised unique name-ruc combinations
  ruc_name_u <- ruc_name_u %>% select(-c(dupe_count)) # Remove non-necessary column
  ruc_name_d_corrected <- ruc_name_d_corrected %>%    # Remove non-necessary column
                          select(-c(dupe_count))      # Remove non-necessary column
  ruc_name_u <- rbind(ruc_name_u,ruc_name_d_corrected,ruc_name_m) # Append vertically
  rm(df_list,ruc_name_d,ruc_name_d_corrected,ruc_name_m)          # Remove prior objects
# End of S1 ----
  

# S2: Put the buyers RUC for the SIE 2012-2014 data frame
  # S2.0 Open the SIE data
  file_path  <- "./data/raw/Kapak/02_adjudicaciones de procesos sie finalizados.csv" # File path
  adj_sie_fin <- read.csv(file_path,header = T)  # Open the file
  # S2.1 Do a left join to get the RUC
  sie_fin <- merge(adj_sie_fin,ruc_name_u,by="entidad",all.x=T)
# End of S2 ----
  
# S3: Share with Kapak team ----
  write.csv(sie_fin,"./data/raw/Kapak/02_adjudicaciones de procesos sie finalizados_rucs.csv",
            row.names = F)
# End of S3 ----

# S4: Input the CIIU and Econ Activity (SRI registry) and format the final df
  # S4.0 Remove non-necessary objects 
  rm(ruc_name_u,ruc_name_d_ncorrected,ocds_ecu_new,adj_sie_fin) # Remove non-necessary things
  # S4.1 Clean the SRI registry
  srir_ddir <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/raw/catastro_sri" # SRI registry data 
  setwd(srir_ddir)          # Temporary wd change
  files <- list.files(".")  # List all the files (fn input)
  wd    <- getwd()          # Data main folder as wd (fn input)
  sri_reg <- foreach(f=files,.packages = c("tidyverse","readxl"),.combine = "rbind") %dopar% {
    a <- clean_sri_file(f,wd)
  }
  sri_reg_supps <- sri_supp_tend_clean(sri_reg,type="suppliers") # SRI registry for the suppliers
  #sri_reg <- sri_reg %>% select(-c(buyer_name2))
  setwd(global_wd) # Return to the previous wd
  # S4.2 Prepare the public procurement data, do the left join and format
  sie_fin <- format_kapak_sie_12_14_01(sie_fin)               # Format the data
  sie_fin <- merge(sie_fin,sri_reg,by="buyer_id2",all.x=T)    # Add ciiu to buyers
  sie_fin <- merge(sie_fin,sri_reg_supps,by="supplier_id2",all.x=T) # Add ciiu to suppliers
  sie_fin  <- format_kapak_sie_12_14_02(sie_fin)
# End of S4 ----
    
# S5: Save the final data frame ----
  outpth <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/final/sie_1214"
  save(sie_fin, file = paste0(outpth,".Rdata")) # R format
# End of S5, end of file -----
  
  
  
  
  
  
  
  
  # S1. Open xlsx file with the name as given by the SRI
  file_path <- "./data/raw/Kapak/ocds_ruc_name_dup.xlsx" # Check the non-unique name-ruc
  
  df_xlsx <- read.xlsx(file_path,sheet="Sheet 1") # Open the file
  # S2. Test that every RUC number from the df is in the xlsx file
  df_xlsx_t <- df_xlsx %>% select(buyer_id2,buyer_name_sri,same_sri_name) # Stay only with the ruc id and the check column from the xlsx file
  
  mdf <- merge(ruc_name_d,df_xlsx_t,                      # Do a left-join based in the ruc id
               by.x="entidad_ruc",by.y="buyer_id2",all.x=T)
  tdf <- mdf %>% filter(is.na(same_sri_name)) # Get all the Null values (searching for new cas
  
  
  
  
  
  
  
  
  
  
  
  
  
  
  