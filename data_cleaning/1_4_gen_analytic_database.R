                      # Oil Shocks on private sector companies #
# Create the analytic database that will be shared among collaborators
# Objective    : Clean the transactions between the Ecuadorian government and private companies 
# Author       : Nicolás Chuquimarca, USFQ
# Date created : 2024-01-24
# Last date mod: 2024-05-24

# Pending Job  : Merge the info for tenderers for SIE in the 2012-2014 section
#                Create a test that searches for duplicated values of award_id and checks whether those values need to be deleted or not.


# S0: Preamble ----
  # S0.1: Package setup
  packs <- list("dplyr","tidyr","jsonlite","foreach","data.table","doSNOW",
              "parallel","foreign","haven","janitor","openxlsx")  # Declare packages
  lapply(packs,library, character.only=T) # Call packages
  # S0.2: Parallel Set-up
  n.cores <- parallel::detectCores() - 1
  my.cluster <- parallel::makeCluster(n.cores, type = "PSOCK")
  registerDoSNOW(my.cluster)
  # S0.3: Set the wd and clean some prior paths
  global_wd <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador"                       # Global working directory
  srir_ddir <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/raw/catastro_sri" # SRI registry data
  setwd(global_wd)
  source(paste0(global_wd,"/Compras_code/source_code/cleandata_fns.R")) # Call functions
  rm(packs)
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
simple_tenders  <- separate_ocds_df(ocds_ecu,stenderers_total,type="simple",0)
complex_tenders <- complex_ocds_tenders_df(ocds_ecu,stenderers_total,type="complex",2)
ocds_ecu_new <- rbind(simple_tenders,complex_tenders)
# End of S2 ----

# S3: Open the SIE 12-14 and separate the simple and complex datasets ----
load("data/final/sie_1214.Rdata")
sie_simple_tenders  <- separate_ocds_df(sie_fin,stenderers_total,type="simple",0)
tfp <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/raw/Kapak/sie_participantes_man.xlsx"
sie_stenderers_total <- sie_get_all_tenders_tenderers(fpath=tfp)
sie_complex_tenders <- complex_ocds_tenders_df(sie_fin,sie_stenderers_total,type="complex",2)
sie_fin_complete <- rbind(sie_simple_tenders,sie_complex_tenders)
ocds_ecu_new <- rbind(ocds_ecu_new,sie_fin_complete)
# End of S3 ----

# S4: Input the CIIU code and econ activity description to each tenderer ----
setwd(srir_ddir)          # Temporary wd change
files <- list.files(".")  # List all the files (fn input)
wd    <- getwd()          # Data main folder as wd (fn input)
sri_reg <- foreach(f=files,.packages = c("tidyverse","readxl"),.combine = "rbind") %dopar% {
  a <- clean_sri_file(f,wd)
}
sri_reg_tends <- sri_supp_tend_clean(sri_reg,type="tenderers") # SRI registry for the suppliers
setwd(global_wd)                                               # Set back the previous working directory
sri_reg_tends <- sri_reg_tends %>% select(-c(tenderer_name2))  # Change the names to match the tenderers
ocds_ecu_new <- ocds_ecu_format(df=ocds_ecu_new,sri_df=sri_reg_tends) # Format the variables
#ocds_ecu_new <- ciiu_levels(df=ocds_ecu_new,type="tenderers")  # Adds all the ciiu levels
# End of S4 ----

# S5: Save the final data frame ----
save(ocds_ecu_new, file = "./data/final/ocds_ecu_final.Rdata") # R format
write_dta(ocds_ecu_new,"./data/final/ocds_ecu_final.dta")      # Stata format
# End of S5, end of file ----