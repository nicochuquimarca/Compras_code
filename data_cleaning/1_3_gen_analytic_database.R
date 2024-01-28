                      # Oil Shocks on private sector companies #
# Create the analytic database that will be shared among collaborators
# Objective    : Clean the transactions between the Ecuadorian government and private companies 
# Author       : Nicolás Chuquimarca, USFQ
# Date created : 2024-01-24
# Last date mod: 2024-01-24
# Pending job  : Merge the data from tenders

# S0: Preamble ----
  # S0.1: Package setup
  packs <- list("dplyr","tidyr","jsonlite","foreach","data.table","doSNOW",
              "parallel","foreign","haven","janitor")            # Declare packages
  lapply(packs,library, character.only=T)                          # Call packages
  # S0.2: Set the wd
  global_wd <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador"
  setwd(global_wd)
  source(paste0(global_wd,"/Compras_code/source_code/cleandata_fns.R")) # Call functions
# End of S0 ----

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