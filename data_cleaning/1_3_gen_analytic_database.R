                      # Oil Shocks on private sector companies #
# Create the analytic database that will be shared among collaborators
# Objective    : Clean the transactions between the Ecuadorian government and private companies 
# Author       : Nicolás Chuquimarca, USFQ
# Date created : 2024-01-24
# Last date mod: 2024-03-17
# Pending job  : Merge the data from tenders

# S0: Preamble ----
  # S0.1: Package setup
  packs <- list("dplyr","tidyr","jsonlite","foreach","data.table","doSNOW",
              "parallel","foreign","haven","janitor","openxlsx")  # Declare packages
  lapply(packs,library, character.only=T)                          # Call packages
  # S0.2: Set the wd
  global_wd <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador"
  setwd(global_wd)
  source(paste0(global_wd,"/Compras_code/source_code/cleandata_fns.R")) # Call functions
# End of S0 ----
  
# S1: Open all the tenders data ----
load("data/final/ocds_ecu_tenders.Rdata")
simple_tenders <- prepare_tender_df(ocds_ecu_tenders,"simple") # tenderers=NA, 0 or 1  
complex_tenders <- prepare_tender_df(ocds_ecu_tenders,"complex") # tenderers>1
rm(ocds_ecu_tenders,packs,global_wd) # remove objects that will not be used
# End of S1 ----

# S2: Open all the tenderers data ----
s1fpths  <-"data/final/s1_tenderers_temp_files"  # sub folder path
s2fpths  <-"data/final/s2_tenderers_temp_files"  # sub folder path
s3fpths  <-"data/final/s3_tenderers_temp_files"  # sub folder path
stenderers_total  <- get_all_tenders_tenderers(s1fpths,s2fpths,s3fpths) # Get all the mined tenderers
two_way_tenderers_test(stenderers_total,complex_tenders)
# End of S2 ----



  

  
  
  
  
  

# S1: Load the two dataframes ----
  # S1.1: Load the transaction data frame and the tenderers
  load("data/final/ocds_ecu.Rdata")
  load("data/final/ocds_ecu_tenderers_total.Rdata")
# End of S1 ----

# S1: Merge the awards and the tenderers ----
  # S1.1 Divide the ocds into simple (1 or NA competitors) and complex (number of competitors >1)
  ocds_ecu_simplet  <- separate_ocds_df(ocds_ecu,"simple")
  ocds_ecu_complext_socids <- separate_ocds_df(ocds_ecu,"complex",
                                        type_complex = "one ocid")
  ocds_ecu_complext_mocids <- separate_ocds_df(ocds_ecu,"complex",
                                        type_complex = "multiple ocid")
  nrow(ocds_ecu) == nrow(ocds_ecu_simplet)+nrow(ocds_ecu_complext_socids)+nrow(ocds_ecu_complext_mocids)
  # S1.2 Prepare the tenderers df
  stenders_total <- stenders_total %>% select(ocid,tender_id,tenderer_name,
                                              tenderer_type_id,tenderer_id2,
                                              tenderer_type)
  # Do the merge only with the ocds_ecu_complext_socids
  ocds_ecu_complext_socids_m <- merge(ocds_ecu_complext_socids,stenders_total,
                                      by="ocid",all.x = T)
  ocds_ecu_complext_socids_m <- ocds_ecu_complext_socids_m %>%
          mutate(tenderer_winner=ifelse(supplier_id2==tenderer_id2,"winner","looser"))
  

  
# End of S1 ----