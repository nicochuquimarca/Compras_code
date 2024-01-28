# Clean the tenders data - Deal with problematic tenders #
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
complex_tenders <- prepare_tender_df(ocds_ecu_tenders,"complex") # tenderers>1
rm(ocds_ecu_tenders,packs)
ocids_container <- list()
vsize <- 50
ocids_container <- prepare_tender_api(complex_tenders,ocids_container,
                                      vec_size=vsize)
# Problematic tenders
problematic_batches     <- c(31,122,141,151,152,153,154,233,234,235,291,292,293,
                             294,309,312,316,357,606,648,725,733,734,739,809,816,
                             880,881)
num_problematic_batches <- length(problematic_batches)
problematic_batches_c <- c(rep("502 Bad Gateway",num_problematic_batches))
problem_batches <- data.frame(batch=problematic_batches,
                              comment=problematic_batches_c)
# Build the container with the problematic cases
problem_container <- list()
for (i in 1:nrow(problem_batches)){
  cat("Selected batch: ", problem_batches$batch[i], "\n")
  problem_container[[i]] <- ocids_container[[problem_batches$batch[i]]]
}
# Call the API ans detect the problematic ocds'
cp_batch <- 1
maxiter  <- nrow(problem_batches)
p_out_container <- list()
for (i in cp_batch:maxiter){
  Sys.sleep(10)
  or_batch <- problem_batches$batch[[i]]
  cat("Running the ",or_batch," original batch \n")
  ocids_v <- problem_container[[i]] # Call the batch
  for_mess <- cat("Currently running the problematic container ", i, " element \n")
  probl_complex_tenders_complete <- foreach(ocid=ocids_v,.packages = c("dplyr","tidyr","jsonlite"),.combine = "rbind") %dopar% {
    Sys.sleep(10)
    ocid <- gsub(" ", "%20", ocid) # Replace string when SERCOP made mistake
    a <- api_get_tender(ocid)
  }
  out_container[[(i-cp_batch+1)]] <- complex_tenders_complete
}
# Check individual errors
test_ocid  <- "ocds-5wno2w-MCO-GADPRJ-002-2018-100560"
p_ocid <- api_get_tender(test_ocid)
# Clean the container
clean_container <- fix_problem_batch(df=problem_batches,
                   container=clean_container,
                   batch_number = 141,
                   failed_ocds = "ocds-5wno2w-RSIE-GADPRGÜEL-005-118007")
# Store the problematic ocds
pocds <- c("ocds-5wno2w-MCO–GADMCP–006–2015-8098",
           "ocds-5wno2w-MCO-GADPSA-05–2019-90926",
           "ocds-5wno2w-MCO–GADPSA-03–2020-90926",
           "ocds-5wno2w-RSIE-GADPRGÜEL-005-118007"
           )
bocds <- c(31,122,122,141)
df_pocds <- data.frame(ocds=pocds,batch_num=bocds)
# Run the clean container
#clean_out_container <- list()
for (i in 3:maxiter){
  Sys.sleep(10)
  or_batch <- problem_batches$batch[[i]]
  cat("Running the ",or_batch," original batch \n")
  ocids_v <- clean_container[[i]] # Call the batch
  for_mess <- cat("Currently running the problematic container ", i, " element \n")
  probl_complex_tenders_complete <- foreach(ocid=ocids_v,.packages = c("dplyr","tidyr","jsonlite"),.combine = "rbind") %dopar% {
    Sys.sleep(10)
    ocid <- gsub(" ", "%20", ocid) # Replace string when SERCOP made mistake
    a <- api_get_tender(ocid)
  }
  clean_out_container[[(i-cp_batch+1)]] <- probl_complex_tenders_complete
}




# Collapse and save the already run info ----
probl_complex_tenderers_df <- do.call(rbind,out_container)
# Save the temporary file in case we needed for later
outpth <- paste0("C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/final/tenderers_temp_files/",first_batch_today,"_",current_batch,"_batches")
save(complex_tenderers_df, file=paste0(outpth,".Rdata")) # R format
write_dta(complex_tenderers_df,paste0(outpth,".dta"))    # Stata format
