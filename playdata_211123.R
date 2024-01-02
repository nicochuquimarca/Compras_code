# Two objectives (Ob1-2)
# Ob1: Check for the type of public entity 
# Ob2: Classify the sellers by CIU.


# Packages
packs <- list("dplyr","ggplot2","writexl","readxl","janitor")
lapply(packs, library, character.only=T)
rm(packs)

# Load the data
setwd("C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador")

# Test zone
test <- read_xlsx(path="Buyers_Test.xlsx",sheet = "Sheet1")
test2 <- test %>% get_dupes(buyer_id2) %>% mutate(t=dup-dupe_count)
load("data\\final\\ocds_ecu.Rdata")

# Ob1
buyers <- ocds_ecu %>% 
             select(buyer_id2,buyer_type_id,buyer_name) %>%
             unique() %>% arrange(buyer_name)


buyers_ruc <-  unique(buyers$buyer_id2)
write_xlsx(buyers,path="Buyers_Test.xlsx")


# Ob2