                  # Oil Shocks on private sector companies #
# Clean the 2012-2014 period public procurement processes
# Objective    : Clean the transactions between the Ecuadorian government and private companies 
# Author       : Nicolás Chuquimarca, USFQ
# Date created : 2024-03-18
# Last date mod: 2024-03-21


# S0: Preamble ----
  # S0.1: Package setup
  packs <- list("dplyr","tidyr","jsonlite","foreach","data.table","doSNOW",
                "parallel","foreign","haven","janitor","openxlsx")  # Declare packages
  lapply(packs,library, character.only=T)                           # Call packages
  # S0.2: Set the wd, call the source code, and clean some prior paths
  global_wd <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador"
  setwd(global_wd)
  scp <- "./Compras_code/source_code/cleandata_fns.R"
  source(scp)
  rm(packs,global_wd,scp)
# End of S0 ----
  
# S1: Prepare ruc_name data from 15-23 to retrieve RUC ids for 12-14 ----
  # S1.0  2015-2023 information on name and Ruc ids
  load("./data/final/ocds_ecu_final.Rdata") # Open 2015-2023 data
  df_list <- ruc_name_clean(ocds_ecu_new)   # Get names and Ruc
  ruc_name_u <- df_list[[1]]                # Unique name-ruc
  ruc_name_d <- df_list[[2]]                # Non-unique name-ruc
  # S1.1 Handle name-ruc duplicates
  dup_fpath <- "./data/raw/Kapak/ocds_ruc_name_dup.xlsx" # Check the non-unique name-ruc
  df_list <- ruc_name_d_sri_clean(ruc_name_d,dup_fpath)  # Function that 
  ruc_name_d_corrected  <- df_list[[1]]
  ruc_name_d_ncorrected <- df_list[[2]]
  # S2.2 Insert the manually searched name-ruc combinations
  man_fpath  <- "./data/raw/Kapak/publ_ruc_name_man.xlsx" # Manually ruc name assignations
  ruc_name_m <- manual_ruc_name(man_fpath)
  # S2.3 Merge the revised unique name-ruc combinations
  ruc_name_u <- ruc_name_u %>% select(-c(dupe_count)) # Remove non-necessary column
  ruc_name_d_corrected <- ruc_name_d_corrected %>%    # Remove non-necessary column
                          select(-c(dupe_count))      # Remove non-necessary column
  ruc_name_u <- rbind(ruc_name_u,ruc_name_d_corrected,ruc_name_m) # Append vertically
  rm(df_list,ruc_name_d,ruc_name_d_corrected,ruc_name_m)          # Remove prior objects
# End of S1 ----
  
  
# S1: SIE 2012-2014
file_path  <- "./data/raw/Kapak/02_adjudicaciones de procesos sie finalizados.csv" # File path
adj_sie_fin <- read.csv(file_path,header = T)  # Open SIE 2012-2014


## Clean this mess when we have all the RUCS manually searched 

# Do the merge
sie_fin <- merge(adj_sie_fin,ruc_name_u,
              by="entidad",all.x=T)




adj_sie_fin_nulls <- adj_sie_fin2 %>% filter(is.na(entidad_ruc))

# Share to Mara
adj_sie_fin_ent_rucs <- adj_sie_fin2 %>% select(entidad,entidad_ruc) %>% unique()
write.csv(adj_sie_fin_ent_rucs,"./data/raw/Kapak/02_adjudicaciones de procesos sie finalizados_rucs.csv",
          row.names = F)

# Write the complete database to dta and R formats
outpth <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/final/sie1214"
save(adj_sie_fin2, file=paste0(outpth,".Rdata")) # R format


# 03 Información sobre adjudicaciones de procesos GEN - Publicación
file_path  <- "./data/raw/Kapak/03_adjudicaciones de procesos pub finalizados.csv"
adj_pub_fin <- read.csv(file_path,header = T)
adj_pub_fin2 <- merge(adj_pub_fin,ocds_ecu_rn,by="entidad",all.x = T)
# Write the complete database to dta and R formats
outpth <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/final/pub1214"
save(adj_sie_fin2, file=paste0(outpth,".Rdata")) # R format





# 04 Información sobre adjudicaciones de procesos GEN - Empresas Públicas, Mercantiles y Subsidiarias
file_path  <- "./data/raw/Kapak/04_adjudicaciones de procesos emps finalizados.csv"
adj_emps_fin <- read.csv(file_path,header = T)

# 05 Participantes de procesos de subasta SIE con estado Finalizado
file_path  <- "./data/raw/Kapak/05_participantes procesos sie finalizados.csv"
part_sie_fin <- read.csv(file_path,header = T, sep = ";")

# 06 Participantes de procesos de subasta SIE sin discriminar estado
file_path  <- "./data/raw/Kapak/06_participantes procesos sie.csv"
part_sie <- read.csv(file_path,header = T, sep = ";")

other_estados <- part_sie %>% select(estado_del_proceso) %>% unique()


