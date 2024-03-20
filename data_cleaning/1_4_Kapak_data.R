                  # Oil Shocks on private sector companies #
# Clean the 2012-2014 period public procurement processes
# Objective    : Clean the transactions between the Ecuadorian government and private companies 
# Author       : Nicolás Chuquimarca, USFQ
# Date created : 2024-03-18
# Last date mod: 2024-03-20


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
# Name-ruc 15-23 combinations
load("./data/final/ocds_ecu_final.Rdata") # Open 2015-2023 data
df_list <- ruc_name_clean(ocds_ecu_new)   # Get names and Ruc
ruc_name_u <- df_list[[1]]                # Unique name-ruc
ruc_name_d <- df_list[[2]]                # Non-unique name-ruc
# Handle duplicates
file_path <- "./data/raw/Kapak/ocds_ruc_name_duplicates.xlsx" # xlsx file to check the non-unique name-ruc
df_list <- ruc_name_d_sri_clean(ruc_name_d,file_path)
ruc_name_d_corrected  <- df_list[[1]]
ruc_name_d_ncorrected <- df_list[[2]]
ruc_name_u <- rbind(ruc_name_u,ruc_name_d_corrected)
rm(df_list,ruc_name_d,ruc_name_d_corrected) # Remove nonuseful objects
# End of S1
  
# S1: SIE 2012-2014
file_path  <- "./data/raw/Kapak/02_adjudicaciones de procesos sie finalizados.csv" # File path
adj_sie_fin <- read.csv(file_path,header = T)  # Open SIE 2012-2014


## Clean this mess when we have all the RUCS manually searched 

# Do the merge
ruc_name_u <- ruc_name_u %>% select(-c(dupe_count))
sie_fin <- merge(adj_sie_fin,ruc_name_u,
              by="entidad",all.x=T)
# Split into the cases that are done and the pending ones
sie_fin_done    <- sie_fin %>% filter(!is.na(entidad_ruc))
sie_fin_pending <- sie_fin %>% filter(is.na(entidad_ruc))
# For the pending ones, check cases that will be needed to be revises process by process

sie_fin_pending_en <- sie_fin_pending %>% select(entidad) %>% unique() %>%
                      mutate(ind=1)

ppcheck <- merge(ruc_name_d_ncorrected,sie_fin_pending_en,
                 by="entidad",all.x=T)
ppcheck2 <- ppcheck %>% filter(!is.na(ind)) %>% select(entidad,ind) %>% unique()
sie_fin_pending_en2 <- merge(sie_fin_pending_en,ppcheck2,
                             by="entidad",all.x=T)


toexp <- sie_fin_pending_en2 %>% filter(is.na(ind.y))







adj_sie_fin2 <- merge(adj_sie_fin,ocds_ecu_rn,by="entidad",all.x = T)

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


