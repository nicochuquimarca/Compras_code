# Prepare data for Juan Pablo
# S0: Preamble ----
# S0.1: Package setup
(lapply(c("tidyverse","readxl","data.table", "foreach", 
          "doSNOW", "parallel","foreign","haven",
          "janitor"), library, character.only = T))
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

# Function
jp_clean_sri_file <- function(file_name,wd){
  # 1 Open the file
  sri_f <- read.csv(file=paste0(wd,"/",file_name),
                    header=T,sep="|")
  
  # 2 Filter for companies that have one establishment in Quito
  sri_fr <- sri_f %>%
    filter(DESCRIPCION_CANTON_EST=="QUITO")
  
  # 3 Rescue the 0 in the ruc for certain provinces
  sri_fr <- sri_fr %>% 
    mutate(RUC_L=nchar(NUMERO_RUC),
           NUMERO_RUC=ifelse(RUC_L==12,
                             paste0("0",NUMERO_RUC),NUMERO_RUC),
           RUC_L2=nchar(NUMERO_RUC)) %>%
    filter(RUC_L2==13) %>%  select(-c(RUC_L,RUC_L2))
  
  # 4 Return the clean file
  return(sri_fr)
}

# Get the data
setwd(srir_ddir)          # Temporary wd change
files <- list.files(".")  # List all the files (fn input)
wd    <- getwd()          # Data main folder as wd (fn input)
sri_reg <- foreach(f=files,.packages = c("tidyverse","readxl"),.combine = "rbind") %dopar% {
  a <- jp_clean_sri_file(f,wd)
}

# Save the data
outpth <- paste0("C:/Users/nicoc/Downloads/EST_QUITO")
save(sri_reg, file=paste0(outpth,".Rdata")) # R format

