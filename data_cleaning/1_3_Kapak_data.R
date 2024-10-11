                  # Oil Shocks on private sector companies #
# Clean the 2012-2014 period public procurement processes
# Objective    : Clean the transactions between the Ecuadorian government and private companies 
# Author       : Nicolás Chuquimarca, USFQ
# Date created : 2024-03-18
# Last date mod: 2024-09-20
# Pending job:  Format the GEN processes in the 2012-2014 time span, and append that data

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
  df_list <- ruc_name_clean(ocds_ecu) # Get names and Ruc
  ruc_name_u <- df_list[[1]]          # Unique name-ruc
  ruc_name_d <- df_list[[2]]          # Non-unique name-ruc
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
  
# S2: Put the buyers RUC for the SIE 2012-2014 data frame ----
  file_path  <- "./data/raw/Kapak/02_adjudicaciones de procesos sie finalizados.csv" # File path
  adj_sie_fin <- read.csv(file_path,header = T)                                      # Open the file
  sie_fin <- merge(adj_sie_fin,ruc_name_u,by="entidad",all.x=T)                      # Perform the left-join
# End of S2 ----
  
# S3: Input the CIIU and Econ Activity (SRI registry) and format the final df ----
  #rm(ruc_name_d_ncorrected,adj_sie_fin) # Remove non-necessary things
  # S3.1 Clean the SRI registry
  srir_ddir <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/raw/catastro_sri" # SRI registry data 
  setwd(srir_ddir)            # Temporary wd change
  files <- list.files(".")    # List all the files (fn input)
  wd    <- getwd()            # Data main folder as wd (fn input)
  sri_reg <- foreach(f=files,.packages = c("tidyverse","readxl"),.combine = "rbind") %dopar% {
    a <- clean_sri_file(f,wd) # Call the function that cleans the SRI registry
  }                           # Loop end
  sri_reg_supps <- sri_supp_tend_clean(sri_reg,type="suppliers") # SRI registry for the suppliers
  setwd(global_wd) # Return to the previous wd
  # S3.2 Prepare the public procurement data, do the left join and format
  sie_fin <- format_kapak_sie_12_14_01(sie_fin)                     # Format the data
  sie_fin <- merge(sie_fin,sri_reg,by="buyer_id2",all.x=T)          # Add ciiu to buyers
  sie_fin <- merge(sie_fin,sri_reg_supps,by="supplier_id2",all.x=T) # Add ciiu to suppliers
  sie_fin <- ciiu_levels(df=sie_fin,type="buyers,suppliers")        # Adds all the ciiu levels
  sie_fin  <- format_kapak_sie_12_14_02(sie_fin)                    # Format the data
# End of S3 ----

# S4: Clean GEN 2012-2014 data ----
  # S4.1 Open the two GEN files and do a row-bind
  file_path    <- "./data/raw/Kapak/03_adjudicaciones de procesos pub finalizados.csv"  # Publication file path
  adj_pub_fin  <- read.csv(file_path,header = T)  # Open publicacion the file
  file_path    <- "./data/raw/Kapak/04_adjudicaciones de procesos emps finalizados.csv" # Empresas públicas, mercantiles y subsidiarias
  adj_emps_fin <- read.csv(file_path,header = T)  # Open Empresas Públicas, Mercantiles y Subsidiarias
  adj_gen_fin  <- rbind(adj_pub_fin,adj_emps_fin) # Merge in a single GEN file
  rm(adj_pub_fin,adj_emps_fin) # Remove non-used dfs
  # S4.2 Get all the RUC IDs for the buyers
  adj_gen_fin <- merge(adj_gen_fin,ruc_name_u,by="entidad",all.x=T) # Insert the buyer id
  #rm(my.cluster,ocds_ecu,ruc_name_u)                                # Remove non-useful objects
  # S4.3 Prepare the public procurement data, do the left join and format
  adj_gen_test <- format_kapak_gen_12_14_01(adj_gen_fin)
  
  
  
  
# End of S4 ----





  
# Complete this later, now deal with the homologation  
# 10 --> Jorge Drexler
test01 <- adj_gen_test %>% mutate(ruc_largo=nchar(ruc_del_adjudicatario),
                                  ruc_nn=grepl("\\D",ruc_del_adjudicatario)) %>% 
    filter(ruc_nn==T) %>% 
    select(ruc_del_adjudicatario,nombre_del_adjudicatario,ruc_nn) %>% 
    unique() %>%
    mutate(ruc_corr=paste0(ruc_del_adjudicatario,"001")) %>%
    select(ruc_del_adjudicatario,nombre_del_adjudicatario) %>%
    mutate(ruc_largo=nchar(ruc_del_adjudicatario))

# Correct the wrongly imputed firms ids
test <- adj_gen_test %>% mutate(ruc_largo=nchar(ruc_del_adjudicatario),
                                ruc_nn=grepl("\\D",ruc_del_adjudicatario)) %>% 
        filter(ruc_largo==4) %>% filter(ruc_nn==T) %>% 
        select(ruc_del_adjudicatario,nombre_del_adjudicatario,ruc_nn) %>% 
        unique() %>%
        mutate(ruc_corr=paste0(ruc_del_adjudicatario,"001")) %>%
        select(ruc_del_adjudicatario,nombre_del_adjudicatario) %>%
        mutate(ruc_largo=nchar(ruc_del_adjudicatario))
table(test01$ruc_largo)
write.xlsx(test,file="C:/Users/nicoc/Downloads/test.xlsx",rownames=F )  

  
  

  
  

  
  
  
    
# S5: Save the final data frames ----
  # SIE 12-14
  outpth <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/final/sie_1214"
  save(sie_fin, file = paste0(outpth,".Rdata"))
# GEN 12-14
  
# End of S5 -----
  
# SXXX: Share files with the Kapak team ----
  write.csv(sie_fin,"./data/raw/Kapak/02_adjudicaciones de procesos sie finalizados_rucs.csv",row.names = F)
# End of SXX, end of file! ----
  