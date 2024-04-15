                      # Oil Shocks on private sector companies #
# Create the analytic database that will be shared among collaborators
# Objective    : Clean the transactions between the Ecuadorian government and private companies 
# Author       : Nicolás Chuquimarca, USFQ
# Date created : 2024-01-24
# Last date mod: 2024-04-10

# S0: Preamble ----
  # S0.1: Package setup
  packs <- list("dplyr","tidyr","jsonlite","foreach","data.table","doSNOW",
              "parallel","foreign","haven","janitor","openxlsx")  # Declare packages
  lapply(packs,library, character.only=T)                          # Call packages
  # S0.2: Set the wd and clean some prior paths
  global_wd <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador"
  setwd(global_wd)
  source(paste0(global_wd,"/Compras_code/source_code/cleandata_fns.R")) # Call functions
  rm(packs,global_wd)
# End of S0 ----
  
# S1: Open the original data and do some robustness checks----
load("data/final/ocds_ecu.Rdata")
complex_tenders <- prepare_tender_df(ocds_ecu,"complex") # tenderers>1
s1fpths  <-"data/final/s1_tenderers_temp_files"  # sub folder path
s2fpths  <-"data/final/s2_tenderers_temp_files"  # sub folder path
s3fpths  <-"data/final/s3_tenderers_temp_files"  # sub folder path
stenderers_total  <- get_all_tenders_tenderers(s1fpths,s2fpths,s3fpths) # Get all the mined tenderers
two_way_tenderers_test(stenderers_total,complex_tenders)
rm(complex_tenders)
# End of S1 ----

# S2: Bind the simple and the complex tenderers data frame ----
simple_tenders <- separate_ocds_df(ocds_ecu,stenderers_total,type="simple",0)
complex_tenders <- complex_ocds_tenders_df(ocds_ecu,stenderers_total,type="complex",2)
ocds_ecu_new <- rbind(simple_tenders,complex_tenders)
# End of S2 ----

# S3: Open the SIE 12-14 and bind with the prior data ----
load("data/final/sie_1214.Rdata") 
ocds_ecu_new <- rbind(ocds_ecu_new,sie_fin)
# End of S3 ----

# S3: Save the final data frame
save(ocds_ecu_new, file = "./data/final/ocds_ecu_final.Rdata") # R format
write_dta(ocds_ecu_new,"./data/final/ocds_ecu_final.dta")   # Stata format
# End of S2, end of file ----