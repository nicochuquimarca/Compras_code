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
#n.cores <- parallel::detectCores() - 1 # 15 cores
n.cores <- 5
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
first_batch_today <- 31 # Parameter to save the file
current_batch     <- 31    # Parameter to run the loop and save the file
for (i in current_batch:maxiter){
print(i)
ocids_v <- ocids_container[[i]] # Call the batch
for_mess <- cat("Currently running the container ", i, " element \n")
complex_tenders_complete <- foreach(ocid=ocids_v,.packages = c("dplyr","tidyr","jsonlite"),.combine = "rbind") %dopar% {
  Sys.sleep(10)
  ocid <- gsub(" ", "%20", ocid) # Replace string when SERCOP made mistake
  a <- api_get_tender(ocid)
}
out_container[[(i-first_batch_today+1)]] <- complex_tenders_complete
}




# Collapse and save the already run info ----
complex_tenderers_df <- do.call(rbind,out_container)

# Save the temporary file in case we needed for later
outpth <- paste0("C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/final/tenderers_temp_files/",first_batch_today,"_",current_batch,"_batches")
save(complex_tenderers_df, file=paste0(outpth,".Rdata")) # R format
write_dta(complex_tenderers_df,paste0(outpth,".dta"))   # Stata format


# Check for possible errors ----
test_ocid <- "ocds-5wno2w-MCO–GADMCP–006–2015-8098"
p_ocid <- api_get_tender(test_ocid)
