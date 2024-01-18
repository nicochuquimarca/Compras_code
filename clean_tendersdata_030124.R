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
n.cores <- 10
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
first_batch_today <- 2888 # Parameter to save the file
current_batch     <- 2888 # Parameter to run the loop and save the file

for (i in current_batch:maxiter){
Sys.sleep(20)
ocids_v <- ocids_container[[i]] # Call the batch
for_mess <- cat("Currently running the container ", i, " element \n")
complex_tenders_complete <- foreach(ocid=ocids_v,.packages = c("dplyr","tidyr","jsonlite"),.combine = "rbind") %dopar% {
  Sys.sleep(15)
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
write_dta(complex_tenderers_df,paste0(outpth,".dta"))    # Stata format



# Check for possible errors ----
test_ocid <-"ocds-5wno2w-SIE−HBO-010-2021-KM-40576"
p_ocid <- api_get_tender(test_ocid)




# Problematic batches:
problematic_batches     <- c(31,122,141,151,152,153,154,233,234,235,291,292,293,
                             294,309,312,316,357,606,648,725,733,734,739,809,816,
                             880,881,1057,1058,1059,1157,1188,1249,1262,1325,
                             1555,1593,1639,1663,1679,1729,1778,1932,1933,2011,
                             2015,2177,2496,2500,2501,2502,2506,2507,2527,2872,
                             2887)
num_problematic_batches <- length(problematic_batches)
problematic_batches_c <- c(rep("502 Bad Gateway",num_problematic_batches))
problem_batches <- data.frame(batch=problematic_batches,
                              comment=problematic_batches_c)