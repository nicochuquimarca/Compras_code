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


# Open and prepare the data ----
load("data/final/ocds_ecu_tenders.Rdata")
simple_tenders  <- prepare_tender_df(ocds_ecu_tenders,"simple")  # tenders=0,NA,1 
complex_tenders <- prepare_tender_df(ocds_ecu_tenders,"complex") # tenderers>1
rm(ocds_ecu_tenders,packs)
ocids_container <- list()
vsize <- 50
ocids_container <- prepare_tender_api(complex_tenders,ocids_container,
                                      vec_size=vsize)
# Get tenderers data from the API ----
out_container <- list()  # output list
maxiter <- round(nrow(complex_tenders)/vsize,0)+1

# Loop
for (i in 5:maxiter){    
ocids_v <- ocids_container[[i]] # Call the bartch
for_mess <- cat("Currently running the container ", i, " element \n")
complex_tenders_complete <- foreach(ocid=ocids_v,.packages = c("dplyr","tidyr","jsonlite"),.combine = "rbind") %dopar% {
  Sys.sleep(2)
  ocid <- gsub(" ", "%20", ocid) # Replace string when SERCOP made mistake
  a <- api_get_tender(ocid)
}
out_container[[i]] <- complex_tenders_complete
}


# Check for possible errors
test_ocid         <- "ocds-5wno2w-LICO-GPA-005-2016-30745"
problematic_ocid  <- "ocds-5wno2w-SIE-GADC- 18989-2015-2616"
other_ocid        <- "ocds-5wno2w-SIE-GADC-%2018989-2015-2616"
problematic_ocid2 <- "ocds-5wno2w-SIE-GADC-13396- 2016-2616"
other_ocid2       <- "ocds-5wno2w-SIE-GADC-13396-%202016-2616"
corrected_ocid2    <-  gsub(" ", "%20", test_ocid) 

test_ocid == corrected_ocid2
  
p_ocid <- api_get_tender(other_ocid2)

# Jorge Paredes tip
# str_remove(string,pattern)