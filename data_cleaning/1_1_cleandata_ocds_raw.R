                  # Oil Shocks on private sector companies #
                   # Open Purchase Portal data cleansing #
# Objective    : Clean the transactions between the Ecuadorian government and private companies 
# Author       : Nicolás Chuquimarca, USFQ
# Date created : 2023-09-04
# Last date mod: 2024-01-18
# Pending job  : Get the data from 2012 to 2015 

# S0: Preamble ----
# S0.1: Package setup
  (lapply(c("tidyverse","readxl","data.table", "foreach", "doSNOW", "parallel",
            "foreign","haven","janitor"), library, character.only = T))
# S0.2: Parallel Setup
  n.cores <- parallel::detectCores() - 1
  my.cluster <- parallel::makeCluster(n.cores, type = "PSOCK")
  registerDoSNOW(my.cluster)
# S0.3 Set up data paths, working directory and call cource code
  # Paths
  scod_path <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/Compras_code/source_code/cleandata_fns.R" # Source code paths
  ocds_ddir <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/raw/sercop"                  # OCDS (SERCOP) data
  srir_ddir <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/raw/catastro_sri"            # SRI registry data
  global_wd <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador"
  # Working directory and source code
  setwd(global_wd)
  source(scod_path)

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
  # S1.3 Merge OCDS and SRI data and do some clean
  # Pending job: Do this correctly
  ocds_ecu_dup <- ocds_ecu %>% select(buyer_id2,buyer_name) %>% 
                  unique() %>% get_dupes(buyer_id2) %>% 
                  select(-buyer_name) %>% unique()
  #ocds_ecu <- merge(ocds_ecu,ocds_ecu_dup,by="buyer_id2",all.x=T)
  ocds_ecu <- merge(ocds_ecu,sri_reg,by="buyer_id2",all.x=T)
  #  ocds_ecu <- ocds_ecu %>%
  #              mutate(buyer_name=ifelse(dupe_count>1,buyer_name2,buyer_name)) %>%
  #              select(-c(dupe_count,buyer_name2))
 # Performance check
 endtime <- Sys.time()
 print("OCDS and SRI data clean!")
 print(endtime-starttime)

# Keep data for tenders
ocds_ecu_tenders <- ocds_ecu %>% select(award_id,ocid,release_id,tender_id,
                    tender_title,tender_description,tender_status,
                    tender_numberofcompetitors,supplier_id,supplier_name,
                    buyer_type_id,supplier_type_id,supplier_id2,supplier_type,
                    file_name,file_published_date)

# Keep transaction data
ocds_ecu <- ocds_ecu %>% select(ocid,award_id,release_id,award_date,
         award_yearmonth,award_amount,tender_description,tender_numberofcompetitors,
         buyer_id,buyer_id2,buyer_type_id,buyer_name,buyer_ciiu,buyer_econ_activity,
         procurementMethod,procurementMethodDetails,mainProcurementCategory,
         supplier_id,supplier_id2, supplier_type_id,supplier_type,supplier_name,
         category,file_name,file_published_date)
# Get rid of special characters
ocds_ecu <- ocds_ecu %>% mutate(tender_description=gsub(":","",tender_description))
ocds_ecu$tender_description <- gsub(":", "", ocds_ecu$tender_description)

# Aggregate information ----
ocds_agg <- ocds_ecu %>%  mutate(year=year(award_date),
                                 year_month=award_yearmonth) %>% 
  group_by(year,year_month,buyer_id2,buyer_name,buyer_type_id,buyer_ciiu,
           buyer_econ_activity,supplier_id2,supplier_name,supplier_type,
           supplier_type_id) %>%
  summarise(award_amount=sum(award_amount, na.rm = T)) %>%
  rename(buyer_id = buyer_id2, supplier_id=supplier_id2)

# Save data ----
# Tender data
outpth <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/final/ocds_ecu_tenders"
save(ocds_ecu_tenders, file=paste0(outpth,".Rdata")) # R format
write_dta(ocds_ecu_tenders,paste0(outpth,".dta"))   # Stata format

# Transaction data
outpth <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/final/ocds_ecu"
save(ocds_ecu, file = paste0(outpth,".Rdata")) # R format
write_dta(ocds_ecu,paste0(outpth,".dta"))      # Stata format
# Aggregated data
outpth <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/final/ocds_ecu_agg"
save(ocds_agg, file = paste0(outpth,".Rdata")) # R format
write_dta(ocds_ecu,paste0(outpth,".dta"))      # Stata format
# end of file