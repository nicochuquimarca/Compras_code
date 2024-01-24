                # Oil Shocks on private sector companies #
  # Retrieve the companies that participated in public procurement processes #
# Objective    : Get the participant companies in public procurement processes 
# Author       : Nicolás Chuquimarca, USFQ
# Date created : 2024-01-03
# Last date mod: 2024-01-18
# Pending job  : xxxxxxxxxx

# S0: Preamble ----
# Packages, wd setup, functions calls, and parallel setup (ps)
packs <- list("dplyr","tidyr","jsonlite","foreach","data.table","doSNOW",
              "parallel","foreign","haven","janitor")            # Declare packages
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


# S2: First stage tenderers data ----
# Get the path and names of the first stage files
s1fpths  <-"data/final/s1_tenderers_temp_files"          # subfolder path
s1files  <- list.files(path=s1fpths, pattern=".Rdata") # list the temps files names
# Open the data (Open each file and append it to stage 1 df)
s1_tenderers <- data.frame()    # stage1 df
for (i in 1:(length(s1files))){ 
  # Get the final path
  s1_file_path <- paste0(s1fpths,"/",s1files[i])
  # Load the data and do the append
  load(s1_file_path)
  s1_tenderers <- rbind(s1_tenderers, complex_tenderers_df)
  # Remove the temp df (avoids trash in the environment when the loop finishes)
  rm(complex_tenderers_df)
}
rm(s1files,s1_file_path,s1fpths) # remove objects that will not be used
# Delete the duplicate tenderers (duplicates due to a prior bug)
s1_tenderers <- s1_tenderers %>% unique() %>% mutate(s1mess="Already mined")
# Detect the procurement procces that require a second stage mining
s1_ocids <- s1_tenderers %>% select(ocid,s1mess) %>% unique()
s2_ocids <- merge(complex_tenders,s1_ocids,by = "ocid",all.x = T)
s2_ocids <- s2_ocids %>% filter(is.na(s1mess)) %>% select(-c(s1mess)) # df ready to continue mining
# End of S2 ----


# S3: Second stage tenderers data mining  ----
# Open the second stage mined data
s2fpths  <-"data/final/s2_tenderers_temp_files"          # subfolder path
s2files  <- list.files(path=s2fpths, pattern=".Rdata") # list the temps files names
# Open the data (Open each file and append it to stage 1 df)
s2_tenderers <- data.frame()    # stage1 df
for (i in 1:(length(s2files))){ 
  # Get the final path
  s2_file_path <- paste0(s2fpths,"/",s2files[i])
  # Load the data and do the append
  load(s2_file_path)
  s2_tenderers <- rbind(s2_tenderers, complex_tenderers_df)
  # Remove the temp df (avoids trash in the environment when the loop finishes)
  rm(complex_tenderers_df)
}
rm(s2files,s2_file_path,s2fpths) # remove objects that will not be used
s2_tenderers <- s2_tenderers %>% mutate(s1mess="Already mined")
# Detect the procurement procces that require a second stage mining
s3_ocids <- s2_tenderers %>% select(ocid,s1mess) %>% unique()
s3_ocids <- merge(s2_ocids,s3_ocids,by="ocid",all.x = T)
s3_ocids <- s3_ocids %>% filter(is.na(s1mess)) %>% select(-c(s1mess))


# Mine the left-overs
ocids_container <- list()
vsize <- 50
ocids_container <- prepare_tender_api(s3_ocids,ocids_container,
                                      vec_size=vsize)
# Get tenderers data from the API ----
out_container <- list()  # output list
maxiter <- round(nrow(s3_ocids)/vsize,0)+1# Loop
first_batch_today <- 1 # Parameter to save the file
current_batch     <- 1 # Parameter to run the loop and save the file

for (i in current_batch:maxiter){
Sys.sleep(15)
ocids_v <- ocids_container[[i]] # Call the batch
for_mess <- cat("Currently running the container ", i, " element \n")
complex_tenders_complete <- foreach(ocid=ocids_v,
                                    .packages = c("dplyr","tidyr","jsonlite"),
                                    .combine = "rbind",
                                    .errorhandling = "remove") %dopar% {
  Sys.sleep(15)
  ocid <- gsub(" ", "%20", ocid) # Replace string when SERCOP made mistake
  a <- api_get_tender(ocid)
}
out_container[[(i-first_batch_today+1)]] <- complex_tenders_complete
}

# Collapse and save the already run info ----
complex_tenderers_df <- do.call(rbind,out_container)
# Save the temporary file in case we needed for late

iter_num <- 26


# Change the naming pattern to make it consistent with the system time rathern than batches
# since I changed this
outpth <- paste0("C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/final/s2_tenderers_temp_files/newprocedure_iter_",iter_num)
save(complex_tenderers_df, file=paste0(outpth,".Rdata")) # R format
write_dta(complex_tenderers_df,paste0(outpth,".dta"))    # Stata format



# Check for possible errors ----
test_ocid <-"ocds-5wno2w-CLC-EEQ-PSA001-2020-3214"
p_ocid <- api_get_tender(test_ocid)






# Problematic batches:
problematic_batches     <- c(1,3,4,6,7)


num_problematic_batches <- length(problematic_batches)
problematic_batches_c <- c(rep("502 Bad Gateway",num_problematic_batches))
problem_batches <- data.frame(batch=problematic_batches,
                              comment=problematic_batches_c)