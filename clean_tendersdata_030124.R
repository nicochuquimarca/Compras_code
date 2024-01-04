# Clean the tenders data #
# Packages, wd setup, functions calls, and parallel setup ----
packs <- list("dplyr","tidyr","jsonlite","foreach","data.table","doSNOW",
              "parallel","foreign","haven","janitor")
lapply(packs,library, character.only=T)
# wd
global_wd <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador"
setwd(global_wd)
# functions
source(paste0(global_wd,"/Compras_code/source_code/cleandata_fns.R"))
# parallel setup
n.cores <- parallel::detectCores() - 1
my.cluster <- parallel::makeCluster(n.cores, type = "PSOCK")
registerDoSNOW(my.cluster)


# Open the tenders file ----
load("data/final/ocds_ecu_tenders.Rdata")

# S1: Prepare the data ----
# S1.0 create three new variables
ocds_ecu_tenders <- ocds_ecu_tenders %>% 
  mutate(tenderer_id=NA,tenderer_id2=NA,tenderer_type_id=NA,tenderer_name=NA,
         tenderer_type=NA,
         tender_comment=ifelse(is.na(tender_numberofcompetitors),
                               "Procurement process does not register tenderers",
                               ifelse(tender_numberofcompetitors==1,
                               "Procurement process has one tenderer",
                               ifelse(tender_numberofcompetitors>1,
                               "Procurement process has more than one tenderer",
                               "Other"))))
# S1.1 split the dataset in two, ones with tenderer info and those without
simple_tenders <- ocds_ecu_tenders %>% 
  filter(is.na(tender_numberofcompetitors) |tender_numberofcompetitors==1) %>%
  mutate(tenderer_id=supplier_id,tenderer_id2=supplier_id2,
         tenderer_type_id=supplier_type_id,tenderer_name=supplier_name,
         tenderer_type=supplier_type)

complex_tenders <- ocds_ecu_tenders %>%
  filter(tender_numberofcompetitors>1)

# Now connect to the API ----
# Parameters for the API
ocids <- complex_tenders$ocid
ocids_50 <- ocids[1:50]
complex_tenders_complete <- foreach(ocid=ocids_50,.packages = c("dplyr","tidyr","jsonlite"),.combine = "rbind") %dopar% {
  Sys.sleep(3)
  a <- api_get_clean(ocid)
}