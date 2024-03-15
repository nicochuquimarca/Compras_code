# Open data from the Kapak project

# Packages
packs <- list("tidyverse","dplyr","foreign","haven")
lapply(packs, library, character.only=T)

# Set wd
wd_path <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador"
setwd(wd_path)
ocds_ec_p <- "./data/final/ocds_ecu.Rdata"

# 01 Número de participantes por proceso de subasta SIE
file_path <- "./data/raw/Kapak/01_num participantes x proceso sie.csv"
num_particip_df <- read.csv(file_path,header=T)

# 02 Información sobre adjudicaciones de procesos SIE (merge RUC for government institutions)
file_path  <- "./data/raw/Kapak/02_adjudicaciones de procesos sie finalizados.csv"
adj_sie_fin <- read.csv(file_path,header = T)
load(ocds_ec_p)
ocds_ecu_rn <- ocds_ecu %>% select(buyer_name,buyer_id2) %>% unique() %>%
               rename(entidad_ruc=buyer_id2,entidad=buyer_name)
# Handle duplicated entidad and entidad_ruc
ocds_ecu_rn <- ocds_ecu_rn %>% 
               mutate(entidad=if_else(entidad_ruc=="0560011070001", # Hay varias casas de la cultura
                      "CASA DE LA CULTURA ECUATORIANA BENJAMIN CARRION NUCLEO COTOPAXI",
                      if_else(entidad_ruc=="1768115520001",         # Hay dos parroquias Checa (Pichincha y Azuay)
                      "GOBIERNO AUTONOMO DESCENTRALIZADO PARROQUIAL RURAL CHECA",
                      if_else(entidad_ruc=="0760037770001",          # Hay dos parroquias San Roque con la misma razón social
                      "GOBIERNO AUTONOMO DESCENTRALIZADO PARROQUIAL RURAL DE SAN ROQUE EO",
                      if_else(entidad_ruc=="1768087640001",
                      "GOBIERNO AUTONOMO DESCENTRALIZADO PARROQUIAL RURAL DE SEVILLA.",
                      if_else(entidad_ruc=="0560012550001",
                      "HOSPITAL GENERAL LATACUNGA2",
                      if_else(entidad_ruc=="1768099060001",
                      "GOBIERNO AUTONOMO DESCENTRALIZADO PARROQUIAL RURAL DE RUMIPAMBA.",
                      if_else(entidad_ruc=="1260030130001" & entidad=="GOBIERNO AUTONOMO DESCENTRALIZADO PARROQUIAL RURAL DE RICAURTE",
                      "GOBIERNO AUTONOMO DESCENTRALIZADO PARROQUIAL RURAL DE RICAURTE LR",
                      if_else(entidad_ruc=="0660823500001",
                      "GOBIERNO AUTONOMO DESCENTRALIZADO PARROQUIAL RURAL DE SAN JUAN.",
                      entidad)))))))))
adj_sie_fin2 <- merge(adj_sie_fin,ocds_ecu_rn,by="entidad",all.x = T)

adj_sie_fin_nulls <- adj_sie_fin2 %>% filter(is.na(entidad_ruc))

# Share to Mara
adj_sie_fin_ent_rucs <- adj_sie_fin2 %>% select(entidad,entidad_ruc) %>% unique()
write.csv(adj_sie_fin_ent_rucs,"./data/raw/Kapak/02_adjudicaciones de procesos sie finalizados_rucs.csv",
          row.names = F)

# Write the complete database to dta and R formats
outpth <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/final/sie1214"
save(adj_sie_fin2, file=paste0(outpth,".Rdata")) # R format
write_dta(adj_sie_fin2,paste0(outpth,".dta"))   # Stata format


# 03 Información sobre adjudicaciones de procesos GEN - Publicación
file_path  <- "./data/raw/Kapak/03_adjudicaciones de procesos pub finalizados.csv"
adj_pub_fin <- read.csv(file_path,header = T)
adj_pub_fin2 <- merge(adj_pub_fin,ocds_ecu_rn,by="entidad",all.x = T)
# Write the complete database to dta and R formats
outpth <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/final/pub1214"
save(adj_sie_fin2, file=paste0(outpth,".Rdata")) # R format
write_dta(adj_sie_fin2,paste0(outpth,".dta"))   # Stata format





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


