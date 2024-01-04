# Clean the tenders data #
# Call packages and set the working directory
packs <- list("dplyr","tidyr","ggplot2")
lapply(packs,library, character.only=T)
global_wd <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador"
setwd(global_wd)

# Open the tenders file
load("data/final/ocds_ecu_tenders.Rdata")

# S1: Prepare the data ----
# S1.0 create three new variables
ocds_ecu_tenders <- ocds_ecu_tenders %>% 
  mutate(tenderer_id=NA,tenderer_id2=NA,tenderer_type_id=NA,tenderer_name=NA,
         tenderer_type=NA,
         tender_comment=ifelse(is.na(tender_numberofcompetitors),
                               "Procurement process does not register tenderers",
                               ifelse(tender_numberofcompetitors==1,
                               "Procurement process has one tenderer",
                               ifelse(tender_numberofcompetitors>1,
                               "Procurement process has more than one tenderer",
                               "Other"))))
# S1.1 split the dataset in two, ones with tenderer info and those without
simple_tenders <- ocds_ecu_tenders %>% 
  filter(is.na(tender_numberofcompetitors) |tender_numberofcompetitors==1) %>%
  mutate(tenderer_id=supplier_id,tenderer_id2=supplier_id2,
         tenderer_type_id=supplier_type_id,tenderer_name=supplier_name,
         tenderer_type=supplier_type)

complex_tenders <- ocds_ecu_tenders %>%
  filter(tender_numberofcompetitors>1)

# Now connect to the API