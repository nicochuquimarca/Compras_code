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
                             880)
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



clean_container <- fix_problem_batch(df=problem_batches,container=problem_container,
                   batch_number = 31,
                   failed_ocds = "ocds-5wno2w-SIE-GADMCP-011-2022.-8098")

