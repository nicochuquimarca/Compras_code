# Test the duplicates problem - Identify files in which this happens #
setwd(ocds_ddir)          # Temporary wd change
wd <- getwd()
files <- list.files(".")  # List all the files (fn input)
fails  <-  c("releases_2021_catalogo_electronico_mejor_oferta.xlsx",
             "releases_2015_catalogo_electronico_mejor_oferta.xlsx",
             "releases_2015_subasta_inversa_electronica.xlsx",
             "releases_2016_catalogo_electronico_mejor_oferta.xlsx",
             "releases_2017_catalogo_electronico_compra_directa.xlsx",
             "releases_2017_subasta_inversa_electronica.xlsx",
             "releases_2018_catalogo_electronico_mejor_oferta.xlsx",
             "releases_2018_subasta_inversa_electronica.xlsx",
             "releases_2019_catalogo_electronico_mejor_oferta.xlsx",
             "releases_2019_subasta_inversa_electronica.xlsx",
             "releases_2021_catalogo_electronico_mejor_oferta.xlsx",
             "releases_2021_catalogo_electronico_compra_directa.xlsx",
             "releases_2021_subasta_inversa_electronica.xlsx",
             "releases_2022_catalogo_electronico_compra_directa.xlsx",
             "releases_2022_catalogo_electronico_gran_compra_mejor_oferta.xlsx",
             "releases_2022_catalogo_electronico_mejor_oferta.xlsx",
             "releases_2022_subasta_inversa_electronica.xlsx",
             "releases_2023_subasta_inversa_electronica.xlsx")

r_files <- files[!files %in% fails]

num_iters <- length(r_files)
for (i in 1:num_iters) {
  f <- r_files[i]
  print(paste0("Currently in iteration ",i," in file ", f))
  x <- test_fn(f,wd)
}

# THIS IS THE OLD VERSION OF THE clean_file function
# Fn1: clean_file = Cleans a given dataset from the Open Purchase Portal in xlsx format
test_fn <- function(file_name,wd){
  starttime <- Sys.time() # Start time
  # Open and peform the cleaning process for some data files
  # 1. metadata file info
  metadata  <- read_excel(path=paste0(wd,"/",file_name),sheet="Metadata") 
  metadata  <- metadata %>% mutate(file_name=file_name) %>%     # file name as var
    select(file_name,PublishedDate) %>%              # date and name
    mutate(PublishedDate=as.Date(PublishedDate),     # File date
           category=substring(file_name,15,nchar(file_name)-5)) # Purchase category
  
  # 2. Awards info
  awards <- read_excel(path=paste0(wd,"/",file_name),sheet="Awards")  # Award data
  awards <- awards %>%                                          # Change names
    rename(award_title=title, award_description=description,
           award_status=status,award_date=date, award_amount=amount,
           award_description=description,award_status=status,
           award_date=date,award_amount=amount,award_currency=currency,
           award_correctedValue_amount=correctedValue_amount,
           award_correctedValue_currency=correctedValue_currency,
           award_enteredValue_amount=enteredValue_amount,
           award_enteredValue_currency=enteredValue_currency,
           award_contractPeriod_startDate =contractPeriod_startDate,     
           award_contractPeriod_endDate=contractPeriod_endDate,
           award_contractPeriod_maxExtentDate=contractPeriod_maxExtentDate,
           award_contractPeriod_durationInDays=contractPeriod_durationInDays)
  # 2.1 Get the date for all the awards, get the release date in case we need it
  awards_c <- awards %>% filter(!is.na(award_date))      # Complete awards
  awards_i <- awards %>% filter(is.na(award_date)) %>%   # Incomplete awards
    select(-c(award_date))                     # Date will come from another part
  releases <- read_excel(path=paste0(wd,"/",file_name),sheet="Releases") # Releases information
  releases <- releases %>% select(ocid,date) %>% rename(award_date=date)
  awards_i <- merge(awards_i,releases, by.x="ocid", by.y="ocid",all.x=T)
  awards   <- rbind(awards_c,awards_i)
  
  # 3 Buyers info
  buyers <- read_excel(path=paste0(wd,"/",file_name),sheet="Tender") # Buyers data
  buyers <- buyers %>% select(ocid,id,title,description,status,# Keep useful info only
                              procuringEntity_id,procuringEntity_name,
                              procurementMethod,
                              procurementMethodDetails,
                              mainProcurementCategory,awardCriteria,
                              eligibilityCriteria,numberOfTenderers) %>%
    rename(tender_id=id,tender_title=title,tender_description=description,
           tender_status=status, buyer_id=procuringEntity_id,
           buyer_name=procuringEntity_name,
           tender_numberofcompetitors=numberOfTenderers)
  
  # 4 Merge the award and buyers info
  awdbuy <- merge(awards,buyers,by.x="ocid",all.x=T)
  
  # 5 Suppliers info
  suppliers <- read_excel(path=paste0(wd,"/",file_name),sheet = "AwardSuppliers")
  #suppliers <- suppliers %>% select(ocid,id,name) %>%
  suppliers <- suppliers %>% select(award_id,id,name) %>% 
               rename(supplierid=id,suppliername=name)
  # 6 Merge the award buyer info with the suppliers
  #awdbuysell <- merge(awdbuy,suppliers, by.x="ocid", all.x=T)
  awdbuysell <- merge(awdbuy,suppliers, by.x="id",by.y="award_id", all.x=T)
  #rm(awards,buyers,awdbuy,suppliers)  # Remove all of non used stuff
  
  # 7 Merge the metadata information
  awdbuysell <- awdbuysell %>% mutate(file_name=metadata$file_name,
                                      file_published_date=metadata$PublishedDate,
                                      category=metadata$category)
  
  # 8 Aesthetic changes to variables
  awdbuysell <- awdbuysell %>% rename(award_id=id,    # Rename some special variables 
                                      supplier_id=supplierid,
                                      supplier_name=suppliername) %>%
    # Dates in proper format
    mutate(award_date=as.Date(award_date),
           award_contractPeriod_startDate=as.Date(award_contractPeriod_startDate),
           award_contractPeriod_endDate= as.Date(award_contractPeriod_endDate),
           award_contractPeriod_maxExtentDate= as.Date(award_contractPeriod_maxExtentDate),
           award_yearmonth = ifelse(month(award_date)<10,
                                    paste0(year(award_date),"-0",month(award_date)),
                                    paste0(year(award_date),"-",month(award_date)))) %>%
    # Get the proper buyers and sellers id's
    mutate(buyer_type_id=substr(buyer_id,4,6),
           buyer_id2=substr(buyer_id,8,20),
           supplier_type_id=ifelse(substr(supplier_id,4,6)=="RUC",
                                   substr(supplier_id,4,6),
                                   substr(supplier_id,0,2)),
           supplier_id2=ifelse(substr(supplier_id,4,6)=="RUC",
                               substr(supplier_id,8,20),
                               sub(".*-(.*)-.*", "\\1",supplier_id))) %>%
    mutate(supplier_type=ifelse(supplier_type_id=="ID" & nchar(supplier_id2)!=13,
                                "Foreign","Domestic")) %>%
    mutate(supplier_type_company=ifelse(supplier_type=="Foreign",supplier_type,
                                        ifelse(supplier_type=="Domestic" & 
                                                 nchar(supplier_id2)==13 &
                                                 substr(supplier_id2,3,3)=="9",
                                               "Legal Entity",
                                               ifelse(supplier_type=="Domestic" &
                                                        nchar(supplier_id2)==13 &
                                                        substr(supplier_id2,3,3) =="6",    
                                                      "State-own",
                                                      ifelse(supplier_type=="Domestic" &
                                                               nchar(supplier_id2)==13 &
                                                               substr(supplier_id2,3,3) !="9" &
                                                               substr(supplier_id2,3,3) !="6",   
                                                             "Natural Person","Other type"))))) %>% 
    # Filter the awards with award_amount = NA
    filter(!is.na(award_amount))
  
  
  # 9 Print the message
  endtime <- Sys.time()
  fntime  <- round(endtime-starttime,1)
  mess    <- paste0("Archivo ",file_name," limpio. Tiempo: ",fntime," segundos \n")
  cat(mess)
  
  # Do a duplicates test
  if(nrow(awards)==nrow(awdbuysell)){
    print("Duplicates test passed")
  }
  else{
    stop(paste0("Error, this document failed the duplicates test",file_name))
  }
  
  # 9 Return the final dataframe
  return(awdbuysell)
}


