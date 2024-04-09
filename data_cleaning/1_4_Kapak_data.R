                  # Oil Shocks on private sector companies #
# Clean the 2012-2014 period public procurement processes
# Objective    : Clean the transactions between the Ecuadorian government and private companies 
# Author       : Nicolás Chuquimarca, USFQ
# Date created : 2024-03-18
# Last date mod: 2024-04-09


# S0: Preamble ----
  # S0.1: Package setup
  packs <- list("dplyr","tidyr","jsonlite","foreach","data.table","doSNOW",
                "parallel","foreign","haven","janitor","openxlsx")  # Declare packages
  lapply(packs,library, character.only=T)                           # Call packages
  # S0.2: Set the wd, call the source code, and clean some prior paths
  global_wd <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador"
  setwd(global_wd)
  scp <- "./Compras_code/source_code/cleandata_fns.R"
  source(scp)
  rm(packs,global_wd,scp)
# End of S0 ----
  

# S1: Prepare ruc_name data from 15-23 to retrieve RUC ids for 12-14 ----
  # S1.0  2015-2023 information on name and Ruc ids
  load("./data/final/ocds_ecu_final.Rdata") # Open 2015-2023 data
  df_list <- ruc_name_clean(ocds_ecu_new)   # Get names and Ruc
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
  

# S2: Put the buyers RUC forthe SIE 2012-2014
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