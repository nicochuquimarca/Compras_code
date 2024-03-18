                # Oil Shocks on private sector companies #
  # Retrieve the companies that participated in public procurement processes #
# Objective    : Get the participant companies in public procurement processes 
# Author       : Nicolás Chuquimarca, USFQ
# Date created : 2024-01-03
# Last date mod: 2024-03-15
# Pending job  : For the cleaned tenderers, do a check for the number of tenderers

# S0: Preamble ----
# Packages, wd setup, functions calls, and parallel setup (ps)
packs <- list("dplyr","tidyr","jsonlite","foreach","data.table","doSNOW",
              "parallel","foreign","haven","janitor","openxlsx") # Declare packages
lapply(packs,library, character.only=T)                          # Call packages
global_wd <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador" # Declare wd
setwd(global_wd)                                                 # Call wd
source(paste0(global_wd,"/Compras_code/source_code/cleandata_fns.R")) # Call functions
n.cores <- 10                                                # ps: processors
my.cluster <- parallel::makeCluster(n.cores, type = "PSOCK") # ps: declare ps
registerDoSNOW(my.cluster)                                   # ps: set ps
# End of S0 ----


# S1: Open all the tenderers data ----
load("data/final/ocds_ecu_tenders.Rdata")
# Divide them in simple tenders or complex tenders
simple_tenders  <- prepare_tender_df(ocds_ecu_tenders,"simple")  # tenders=0,NA,1 
complex_tenders <- prepare_tender_df(ocds_ecu_tenders,"complex") # tenderers>1
rm(ocds_ecu_tenders,packs,global_wd) # remove objects that will not be used
# End of S1 ----

# S2: Get the pending to be mined ocids ----
s1fpths  <-"data/final/s1_tenderers_temp_files"  # sub folder path
s2fpths  <-"data/final/s2_tenderers_temp_files"  # sub folder path
s3fpths  <-"data/final/s3_tenderers_temp_files"  # sub folder path
s3_ocids   <- three_stages_mined_ocids(complex_tenders,s1fpths,s2fpths,s3fpths)
# End of S2 ----

# S3: Mine the tenderers left-overs ---- The data mining is over, however this is the script that makes this possible
ocids_container <- list()                             # Ocids container
vsize <- 50                                          # List element size
ocids_container <- prepare_tender_api(s3_ocids,       # Get the ocids in lists
                                     ocids_container, # List name
                                     vec_size=vsize)  # Element size 
out_container <- list()                               # Output List
maxiter <- round(nrow(s3_ocids)/vsize,0)+1              # Maximum number of iterations
first_batch_today <- 1                                # User param to run the loop
current_batch     <- 1                                # User param to run the loop
# Get tenderers data from the API
for (i in current_batch:maxiter){                     # Start the loop
Sys.sleep(5)                                         # Computer sleep for 15 seconds
ocids_v <- ocids_container[[i]]                       # Call the list element
for_mess <- cat("Currently running the container ", i, " element \n")
complex_tenders_complete <- foreach(ocid=ocids_v,     # Set packages to each core
                            .packages = c("dplyr",    # Set packages to each core 
                                          "tidyr",    # Set packages to each core
                                          "jsonlite"),# Set packages to each core
                            .combine = "rbind",       # Append each core output
                            .errorhandling = "remove") %dopar% { # Set the action
  Sys.sleep(5)                                       # Computer sleep for 15 sec
  ocid <- gsub(" ", "%20", ocid)                      # String handling for special cases
  a <- api_get_tender(ocid)                           # Call the API
  }                                                   # End of parallel computing
out_container[[(i-first_batch_today+1)]] <- complex_tenders_complete # Store the output in the outlist
}                                                     # End the loop
complex_tenderers_df <- do.call(rbind,out_container)  # Save the new mined info 
iter_num <- 27                                        # Name part to be saved
outpth <- paste0("C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/final/s2_tenderers_temp_files/newprocedure_iter_",iter_num)
save(complex_tenderers_df, file=paste0(outpth,".Rdata")) # R format
write_dta(complex_tenderers_df,paste0(outpth,".dta"))    # Stata format
# End of S3, end of file ----