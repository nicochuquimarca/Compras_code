# Prepare data to merge transaction data to FirmsPanel_2012-2021.dta base
# The merge will be done in Stata
# Preamble ----
packs <- list("tidyverse","readxl","data.table","foreign","haven","labelled")
(lapply(packs, library, character.only = T))
rm(packs)
# Set up wd
datadir <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/final"
setwd(datadir)
# Open and aggregate the gov purchase data ----
# Open the sellers data
load("ocds_ecu_agg.Rdata")
# Aggregate by year and by supplier
firms_gs <- ocds_agg %>% 
            mutate(year_id=paste(year,supplier_id,sep = "")) %>% 
            group_by(year_id) %>% 
            summarise(gov_sales=sum(award_amount,na.rm = T)) %>%
            arrange(year_id)
# Do the merge in Stata
write_dta(firms_gs,"firms_gs.dta")

# Open Firms data ----
firms <- read_dta("C:\\Users\\nicoc\\Dropbox\\IDB\\ShocksPetroleros\\data\\FirmsPanel_2012_2021.dta")
firms <- firms %>% mutate(year_id=paste(year,FirmsID,sep = "-"))


# Merge and clean the data ----
firms <- merge(firms,firms_gs,by="year_id",all.x = T)
# Replace null values with 0 and remove year_id
firms <- firms %>% 
         select(-year_id) %>% 
         mutate(gov_sales=ifelse(is.na(gov_sales) & year>2014,0,gov_sales))
