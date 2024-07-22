                # Oil Shocks on private sector companies #
             # Open Purchase Portal data cleansing functions #
# Objective: Build the functions for the data cleansing procedure 
# Author  : Nicolás Chuquimarca
# version01: 2023-09-29 Clean the SERCOP data
# version02: 2023-11-21 Clean SRI registry data
# version03: 2024-01-04 Get the tenderers data directly from the API
# version04: 2024-01-05 Prepare the tenders data before calling the API
# version05: 2024-03-15 Modify the tenderers function and source the first and second stage mined ocids
# version06: 2024-03-17 Source the third stage (manual) mined ocids and function to open all the mined ocids
# version07: 2024-03-18 Unify all the tenderers to the final data
# version08: 2024-03-19 Put the type of tenderer company
# version09: 2024-03-20 Get unique name and ruc id for public entities
# version10: 2024-03-21 Add the manually matched ruc id for public entities
# version11: 2024-04-10 Add the Kapak cleaning process
# version12: 2024-04-15 Add CIUU and econ activity for suppliers and tenderers
# version13: 2024-04-16 Format the ocds data frame after inputting the tenderers ciiu and econ activity
# version14: 2024-04-18 Add the Kapak cleaning process (GEN processes)
# version15: 2024-04-22 Handle special cases in the GEN processes
# version16: 2024-04-23 Answer the question about the differences between SOCE and Kapak data
# version17: 2024-04-25 Input the distinct level of the ciiu codes for further analysis
# version18: 2024-04-26 Insert formant and cleaning functions for ocds data
# version19: 2024-05-24 Add the tenderers information for the SIE 12-14
# version20: 2024-07-22 Try to run the parallel processing from the source code

# Function List
# Fn1:  clean_file = Cleans a given df from the Open Purchase Portal in xlsx format
# Fn2:  clean_sri_file = Clean SRI registry data files
# Fn3:  prepare_tender_df = Prepares tenders df to get the tenderers
# Fn4:  three_stages_mined_ocids = Retrieves the ocids remained to be mined
# Fn5:  prepare_tender_api = Prepare the public procurement data before the api
# Fn6:  api_get_tender = Get and clean the API info to get tenderers
# Fn7:  fix_problem_batch = Removes a problematic tender from the batch, and returns a clean list
# Fn8:  get_all_tenders_tenderers = Get all the ocids with two or more tenderers
# Fn9:  two_way_tenderers_test = Test the number of tenderers coincide
# Fn10: separate_ocds_df = Separates the ocds data into simple (tenderers=NA | 1) or complex (tenderers>1)
# Fn11: complex_ocds_tenders = Get the cleaned complex ocids with the tenderers info
# Fn12: ruc_name_clean = Get the name and ruc id for government entities
# Fn13: ruc_name_d_sri_clean = Clean the duplicated names by using SRI registry (it returns unique but again duplicated dfs)
# Fn14: manual_ruc_name = Get the manually matched name ruc combinations for public buyers
# Fn15: format_kapak_sie_12_14_01 = Format the 2012-2014 Subasta Inversa Electrónica Information provided by the Kapak team
# Fn16: format_kapak_sie_12_14_02 = Format the 2012-2014 Subasta Inversa Electrónic Information (seect vars)
# Fn17: sri_supp_tend_clean = Format the names to put ciiu and econ activity to suppliers and tenders
# Fn18: ocds_ecu_format = Format the final dataframes after inputting the ciiu code and economic activity
# Fn19: format_kapak_sie_12_14_02 = Format the 2012-2014 Giro Especifico de Negocio Information provided by the Kapak team
# Fn20: df_gen_ruc_name_type = Handles all te cases in which there is no ruc firm id
# Fn21: soce_list_files = Retrieve all the files in a folder
# Fn22: soce_processes = Open the file inputed by the user
# Fn23: ciiu_levels = Add the distinct ciiu levels classes and classifications
# Fn24: format_ocds_ecu = Format the ocds data (to save space)
# Fn25: sie_get_all_tenders_tenderers  = Prepare the tenderers of the SIE processes in the 12-14 time span
# Fn26: clean_sri_file_parallel = Clean SRI registry data files in parallel computing process

# Fn1: clean_file = Cleans a given dataset from the Open Purchase Portal in xlsx format
clean_file <- function(file_name,wd){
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
  suppliers <- suppliers %>% select(award_id,id,name) %>% 
    rename(supplierid=id,suppliername=name)
  # 6 Merge the award buyer info with the suppliers
  awdbuysell <- merge(awdbuy,suppliers, by.x="id",by.y="award_id", all.x=T)
  rm(awards,buyers,awdbuy,suppliers)  # Remove all of non used stuff
  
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
  
  # 9 Return the final dataframe
  return(awdbuysell)
}


# Fn2: clean_sri_file = Clean SRI registry datafile
clean_sri_file <- function(file_name,wd){
  # 1 Open the file
  sri_f <- read.csv(file=paste0(wd,"/",file_name),
                    header=T,sep="|")
  
  # 2 Get ruc, name, ciiu and activity name only
  sri_fr <- sri_f %>% 
    select(NUMERO_RUC,RAZON_SOCIAL,CODIGO_CIIU,
           ACTIVIDAD_ECONOMICA) %>% unique() # Delete duplicates
  
  # 3 Rescue the 0 in the ruc for certain provinces
  sri_fr <- sri_fr %>% 
    mutate(RUC_L=nchar(NUMERO_RUC),
           NUMERO_RUC=ifelse(RUC_L==12,
                             paste0("0",NUMERO_RUC),NUMERO_RUC),
           RUC_L2=nchar(NUMERO_RUC)) %>%
    filter(RUC_L2==13) %>%  select(-c(RUC_L,RUC_L2))
  
  # 4 Change names in order to make the merge
  sri_fr <- sri_fr %>% 
    rename(buyer_id2=NUMERO_RUC,
           buyer_name2=RAZON_SOCIAL,
           buyer_ciiu=CODIGO_CIIU,
           buyer_econ_activity=ACTIVIDAD_ECONOMICA)
  
  # 5 Return the clean file
  return(sri_fr)
}


# Fn3: prepare_tender_df = Prepares tenders dataframe to get the tenderers
prepare_tender_df <- function(df,type){
  starttime <- Sys.time() # Start time
  # 0 Test the user introduced the correct string
  if(type %in% c("simple","complex")){    # True condition
  # 1 Add new columns common for tenders=NA,0, and tenders>1
  fdf <- df %>% 
    mutate(tender_comment=ifelse(is.na(tender_numberofcompetitors),
                                 "Procurement process does not register tenderers",
                          ifelse(tender_numberofcompetitors==1,
                                 "Procurement process has one tenderer",
                          ifelse(tender_numberofcompetitors>1,
                                 "Procurement process has more than one tenderer",
                                 "Other"))))
  # 2 Split and format the dataframa with respect to type
    # Simple tenders
    if(type == "simple"){
      fdf <- fdf %>% 
            filter(is.na(tender_numberofcompetitors) | tender_numberofcompetitors==1)
      }
    # Complex tenders
    else{
      fdf <- fdf %>%
        filter(tender_numberofcompetitors>1)
    }
  
  # 3 Print the performance message
  endtime <- Sys.time()
  fntime  <- round(endtime-starttime,1)
  mess    <- cat("Tender ",type," clean and ready. Tiempo: ",fntime," segundos \n")
  mess2    <- cat("Type chosen by user is: ",type,"\n")
  # 4 Return the final dataframe
  return(fdf)
  }
  
  # 0 Test the user introduced the correct string
  else{
    stop("Error: function only accepts 'simple' or 'complex' type")
  }
}


# Fn4: three_stages_mined_ocids = Retrieves the ocids remained to be mined
three_stages_mined_ocids <- function(df,s1fpths,s2fpths,s3fpths){
  starttime <- Sys.time() # Start time
  # 1. Open all the files from stage 1
    s1files  <- list.files(path=s1fpths, pattern=".Rdata") # List files names
    s1_tenderers <- data.frame()                           # Stage 1 df
    for (i in 1:(length(s1files))){                        # Start the loop
        s1_file_path <- paste0(s1fpths,"/",s1files[i])     # Get the file path
        load(s1_file_path)                                 # Load the file
        s1_tenderers <- rbind(s1_tenderers,                # Append the file 
                              complex_tenderers_df)        # Append the file
        rm(complex_tenderers_df)                           # Remove the temp df
    }                                                      # End the loop
  # 2. Get procurement processes that require a second stage mining
    s1_tenderers <- s1_tenderers %>% unique() %>%  # Delete duplicates (due to a bug)
                    mutate(s1mess="Already mined") # Insert a message
    s1_ocids <- s1_tenderers %>%                   # Get unique 
                select(ocid,s1mess) %>% unique()   # ocids and already mined mess
    s2_ocids <- merge(df,s1_ocids,by="ocid",       # Left join between df (user)
                      all.x = T)                   # and stage1 mined ocids
    s2_ocids <- s2_ocids %>%                       # Ocids that are mined in stage 2
                filter(is.na(s1mess)) %>%          # All that have null message
                select(-c(s1mess))                 # Get only the ocid id
  # 3. Open all the files from stage 2
    s2files  <- list.files(path=s2fpths, pattern=".Rdata") # List files names
    s2_tenderers <- data.frame()                           # Stage 2 df
    for (i in 1:(length(s2files))){                        # Start the loop 
      s2_file_path <- paste0(s2fpths,"/",s2files[i])       # Get the file path
      load(s2_file_path)                                   # Load the file
      s2_tenderers <- rbind(s2_tenderers,                  # Append the file
                            complex_tenderers_df)          # Append the file
      rm(complex_tenderers_df)                             # Remove the temp df
    }                                                      # End the loop
  # 4. Get procurement processes that require a third stage mining
    s2_tenderers <- s2_tenderers %>%               # Stage 2 processes
                    mutate(s1mess="Already mined") # Insert a message
    s3_ocids <- s2_tenderers %>%                   # Get ocids unique
                select(ocid,s1mess) %>% unique()   # ocids and already mined mess
    s3_ocids <- merge(s2_ocids,s3_ocids,by="ocid", # Left join between s2_ocids
                      all.x = T)                   # and stage2 mined processes
    s3_ocids <- s3_ocids %>%                       # Ocids mined in stage 3
                filter(is.na(s1mess)) %>%          # All that have null message
                select(-c(s1mess))                 # Get only the ocid id
  # 5. Open all files from stage 3
    s3_file <- paste0(s3fpths,"/manual_tenderers.xlsx")   # Get the manual ocids file name
    s3_tenderers <- read.xlsx(s3_file,sheet="Hoja1") # Open the file
  # 6. Get procurement process that require  detailed check
    s3_tenderers <- s3_tenderers %>%               # Stage 3 processes
      mutate(s1mess="Already mined")               # Insert a message
    s4_ocids <- s3_tenderers %>%                   # Get ocids unique
      select(ocid,s1mess) %>% unique()             # ocids and already mined mess
    s4_ocids <- merge(s3_ocids,s4_ocids,by="ocid", # Left join between s2_ocids
                      all.x = T)                   # and stage2 mined processes
    s4_ocids <- s4_ocids %>%                       # Ocids mined in stage 3
      filter(is.na(s1mess)) %>%                    # All that have null message
      select(-c(s1mess))                           # Get only the ocid id
  # User message and fn output
  endtime <- Sys.time()
  fntime  <- round(endtime-starttime,1)
  mess    <- cat("function runs in ",fntime," seconds \n")
  return(s4_ocids)
}


# Fn5: prepare_tender_api = Prepare the public procurement data before the api
prepare_tender_api <- function(df,lista,vec_size=50){
  starttime <- Sys.time() # Start time
  # Set the parameters
  ocids     <- df$ocid
  ocidsnum  <- nrow(df)
  maxiter <- round(ocidsnum/vec_size,0)+1
  # Fill the container list
  for (i in 1:maxiter) {
    lista[[i]] <- ocids[(vec_size*(i-1)+1):(vec_size*(i))]
  }
  # Print the performance message
  endtime <- Sys.time()
  fntime  <- round(endtime-starttime,1)
  mess    <- cat("Tender information in sizes ",vec_size," correctly partitioned. Time spent: ",fntime,"\n")
  # Return the list
  return(lista)
}


# Fn6: api_get_tender = Get and clean the API info to get tenderers
api_get_tender <-function(ocid){
  starttime <- Sys.time() # Start time
  # 1. Set parameters and call the API
    # 1.1 Set parameters
    main_link <- "https://datosabiertos.compraspublicas.gob.ec/PLATAFORMA/api/record?ocid=" # This is constant
    url <- paste0(main_link,ocid) 
    # 1.2 Call the API
    api_d <- fromJSON(url)
    
  # 2. Get the data retrieved by the API
    # 2.1 dataframes
    api_d_releases         <- api_d$releases
    api_d_releases_tender  <- api_d_releases$tender
    api_d_releases_tender_tenderers <- api_d_releases_tender$tenderers
    api_d_releases_tender_tenderers <- api_d_releases_tender_tenderers[[1]]
    # 2.2 Constant values (ocid and tender_id)
    tender_id <- api_d_releases_tender$id
    ocid_id   <- api_d_releases$ocid
  
  # 3. Wrap everything and return a final df
  fdf <- api_d_releases_tender_tenderers %>%
        mutate(ocid=ocid_id,tender_id=tender_id) %>%
        rename(tenderer_id=id, tenderer_name=name) %>% 
        select(ocid,tender_id,tenderer_id,tenderer_name)
  
  # 4. Check that the number of tendereres matches from the input
  # Pending to programm  
  
  
  # 4. Print a sucess message
  endtime <- Sys.time()
  fntime  <- round(endtime-starttime,1)
  mess <- paste0("Proceso de compra ",ocid," rescatado correctamente del API \n")
  cat(mess)
  mess2    <- paste0("Tiempo de ejecución: ",fntime, "segundos \n")
  cat(mess2)
  
  
  # 5. Return the final dataframe  
  return(fdf)
}


# Fn7: fix_problem_batch = Removes a problematic tender from the batch, and returns a clean list
fix_problem_batch <- function(df=NULL,container=NULL,batch_number=NULL,failed_ocds=NULL){
  starttime <- Sys.time() # Start time
  # 0 Test whether the user introduced all the needed parameters
  if(is.null(df) | is.null(container) | is.null(batch_number) | is.null(failed_ocds)){
    stop("Error: The function needs all 4 parameters to be non-NULL")
  }
  else{
    # 1. Select the problematic batch from the problem_container
    # 1.1 Get the position of the batch in the problem_container
    batch_pos <- batch_number == df$batch          # Vector of 0 and 1's
    batch_pos <- which(batch_pos)                  # Get the position where test=1
    # 1.2 Print guidance messages for the user
    cat("Currently cleaning batch num: ",batch_number,"\n")
    cat("Batch position in problem container list: ",batch_pos,"\n")
    # 1.3 Get the batch and filter
    pbatch <- container[[batch_pos]]                # Get the batch from the container
    pbatch <- subset(pbatch, pbatch != failed_ocds) # Delete the problematic ocds
    # 2. With the batch filtered, put it back in the same position
    container[[batch_pos]] <- pbatch           
    # 3 Print the performance message
    endtime <- Sys.time()
    fntime  <- round(endtime-starttime,4)
    mess    <- cat("Batch ",batch_number," clean. Perfomance time: ",fntime,"\n")
  }
  # 4. Return the clean container
  return(container)
}

# Fn8: get_all_tenders_tenderers = Get all the ocids with two or more tenderers
get_all_tenders_tenderers <- function(s1fpths,s2fpths,s3fpths){
  starttime <- Sys.time() # Start time
  # 1. Open all the files from stage 1
   s1files  <- list.files(path=s1fpths, pattern=".Rdata") # List files names
   s1_tenderers <- data.frame()                           # Stage 1 df
   for (i in 1:(length(s1files))){                        # Start the loop
       s1_file_path <- paste0(s1fpths,"/",s1files[i])     # Get the file path
       load(s1_file_path)                                 # Load the file
       s1_tenderers <- rbind(s1_tenderers,                # Append the file 
                          complex_tenderers_df)           # Append the file
       rm(complex_tenderers_df)                           # Remove the temp df
   }                                                      # End the loop
   s1_tenderers <- s1_tenderers %>% unique() # Delete duplicates (due to a bug)
  # 2. Open all the files from stage 2
    s2files  <- list.files(path=s2fpths, pattern=".Rdata") # List files names
    s2_tenderers <- data.frame()                           # Stage 2 df
    for (i in 1:(length(s2files))){                        # Start the loop 
        s2_file_path <- paste0(s2fpths,"/",s2files[i])     # Get the file path
        load(s2_file_path)                                 # Load the file
        s2_tenderers <- rbind(s2_tenderers,                # Append the file
                          complex_tenderers_df)            # Append the file
        rm(complex_tenderers_df)                           # Remove the temp df
    }                                                      # End the loop
    s2_tenderers <- s2_tenderers %>% unique() # Delete duplicates (just in case)  
  # 3. Open all files from stage 3
    s3_file <- paste0(s3fpths,"/manual_tenderers.xlsx")    # Get the manual ocids file name
    s3_tenderers <- read.xlsx(s3_file,sheet="Hoja1")       # Open the file
    s3_tenderers <- s3_tenderers %>% unique() # Delete duplicates (just in case)
  # 4. Append the stages 1, 2, and 3 dfs
    stenders_total <- rbind(s1_tenderers,s2_tenderers,s3_tenderers)
  # 5. Put the firms id in a proper format
    stenders_total <- stenders_total %>% 
      mutate(tenderer_type_id=ifelse(substr(tenderer_id,4,6)=="RUC",
                                     substr(tenderer_id,4,6),
                                     substr(tenderer_id,0,2)),
             tenderer_id2=ifelse(substr(tenderer_id,4,6)=="RUC",
                                substr(tenderer_id,8,20),
                                sub(".*-(.*)-.*", "\\1",tenderer_id))) %>%
      mutate(tenderer_type=ifelse(tenderer_type_id=="ID" & nchar(tenderer_id2)!=13,
                                  "Foreign","Domestic"))
  # 6. Put the number of tenderers
    stenders_total <- stenders_total %>% group_by(ocid) %>% # Group by ocid 
      mutate(tenderers_num = n_distinct(tenderer_id)) %>%     # Count tenderers
      ungroup()                                       # Go back to un-grouped data
  # Out message and fn output
    endtime <- Sys.time()
    fntime  <- round(endtime-starttime,1)
    mess    <- cat("function runs in ",fntime," seconds \n")
    return(stenders_total)
}


# Fn9:two_way_tenderers_test = Test the number of tenderers coincide
two_way_tenderers_test <- function(stenderers_total,complex_tenders){
  # S1: Get the total number of tenderers by ocid
  stenders_total <- stenderers_total %>% group_by(ocid) %>% # Group by ocid 
    mutate(tenderers_num = n_distinct(tenderer_id)) %>%     # Count tenderers
    ungroup()                                       # Go back to un-grouped data
  # S2: stenderers_total vs complex_tenders test (First test)
  cttm <- complex_tenders %>%                          # Call the complex_tenders df
    select(ocid,tender_numberofcompetitors) %>%  # Select only two variables
    unique()                                     # Delete plausible duplicates
  stenders_total_t <- merge(stenders_total,cttm,       # df x and df y
                            by="ocid",all.x = T)       # Left-join with ocid as key
  stenders_total_t <- stenders_total_t %>%             # Call the test df
    mutate(num_comp_test=tenderers_num-tender_numberofcompetitors) # Get differences
  # s2.1 Test 1.1: The number of competitors coincide exactly
  t1nc <- stenders_total_t %>% group_by() %>%        # Group the data
    summarise(rowt=sum(num_comp_test))         # Get row totals in a column
  t1ncnum <- as.numeric(t1nc[1,1])                   # Row total as number
  if(t1ncnum==0){                                    # Perform test
    cat("Test1.1 approved, the mined ocid tenderers number is the same as the complex df \n")
  }
  else{                                              # Error message if the test fails
    stop("Error: Test1.1 failed the mined ocid tenderers number is not the same as the complex df \n")
  }
  # s2.2 Test 1.2: The rows from the original and the merged dataframes are the same
  t1nrowst <- nrow(stenders_total)-nrow(stenders_total_t) # Get the number of rows
  if(t1nrowst==0){                                        # Perform test
    cat("Test1.2 approved, the original and the merged dfs have the same number of rows \n")
  }
  else{                                              # Error message if the test fails
    stop("Error: Test1.2 failed, the original and the merged dfs have different number of rows \n")
  }
  # S3: complex_tenders vs stenderers_total
  sttm <- stenders_total %>%                # Call the tenderers df 
    select(ocid,tenderers_num) %>%  # Select only the ocids and the tenderers number
    unique()                        # Delete duplicates
  complex_tenders_t <- merge(complex_tenders,sttm, # df x and df y
                             by="ocid",all.x=T)  # Left-join with ocid as key
  complex_tenders_t <- complex_tenders_t %>%       # Call the test df
    mutate(num_comp_test=tender_numberofcompetitors-tenderers_num) # Get differences
  # S3.1 Test 2.1: The number of competitors coincide exactly
  t2nc <- complex_tenders_t %>% group_by() %>%     # Group the data
    summarise(rowt=sum(num_comp_test))       # Get row totals in a column
  t2ncnum <- as.numeric(t2nc[1,1])                 # Row total as number
  if(t2ncnum==0){                                  # Perform test
    cat("Test2.1 approved, complex tenders df is the same as the mined ocid tenderers number \n")
  }
  else{                                            # Error message if the test fails
    stop("Error: Test2.1 failed, complex tenders df is not the same as the mined ocid tenderers number  \n")
  }
  # s3.2 Test 2.2: The rows from the original and the merged dataframes are the same
  t2nrowst <- nrow(complex_tenders)-nrow(complex_tenders_t) # Get the number of rows
  if(t2nrowst==0){                                        # Perform test
    cat("Test2.2 approved, the original and merfed dfs have the same number of rows \n")
  }
  else{                                              # Error message if the test fails
    stop("Error: Test2.2 failed, the original and the merged dfs have different number of rows \n")
  }
  # Out message
  mess <- "Tests 1 and 2 done"
  return(mess)
}


# Fn10: separate_ocds_df = Separates the ocds data into simple (tenderers=NA | 1) or complex (tenderers>1)
separate_ocds_df <- function(df,df2,type,num_competitors){
  starttime <- Sys.time() # Start time
  fdf <- df
  # 0 Test the user introduced the correct string
  if(type %in% c("simple","complex")){    # True condition
    # 2 Split and format the data frame with respect to type
    # Simple tenders
    if(type == "simple"){
      fdf <- fdf %>% 
        filter(is.na(tender_numberofcompetitors) |tender_numberofcompetitors==1) %>%
        mutate(tenderer_id=supplier_id,tenderer_name=supplier_name,
               tenderer_type_id=supplier_type_id, tenderer_id2=supplier_id2,
               tenderer_type=supplier_type,
               tenderers_num=1,
               tenderer_winner="winner") %>%
        mutate(tenderer_type_company=ifelse(supplier_type=="Foreign",supplier_type,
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
                                            "Natural Person","Other type")))))
    }
    # Complex tenders
    if(type=="complex") {
      fdf <- fdf %>%
       filter(tender_numberofcompetitors==num_competitors)
      fdf_nrows <- nrow(fdf)
      cat(paste0("Number of ocids with ",num_competitors, " different tenders ",fdf_nrows, " \n"))
      expnrows <- num_competitors * fdf_nrows
      cat(paste0("Expected number of rows: ",expnrows, " \n"))
      df2 <- df2 %>% filter(tenderers_num==num_competitors) %>%
             select(-c(tender_id))
      fdf <- merge(fdf,df2,by="ocid",all.x=T)
      fdf <- fdf %>% mutate(tenderer_winner=ifelse(supplier_id2==tenderer_id2,
                                                   "winner","loser")) %>%
             mutate(tenderer_type_company=ifelse(tenderer_type=="Foreign",tenderer_type,
                                          ifelse(tenderer_type=="Domestic" & 
                                                 nchar(tenderer_id2)==13 &
                                                 substr(tenderer_id2,3,3)=="9",
                                                 "Legal Entity",
                                          ifelse(tenderer_type=="Domestic" &
                                                 nchar(tenderer_id2)==13 &
                                                 substr(tenderer_id2,3,3) =="6",    
                                                 "State-own",
                                          ifelse(tenderer_type=="Domestic" &
                                                 nchar(tenderer_id2)==13 &
                                                 substr(tenderer_id2,3,3) !="9" &
                                                 substr(tenderer_id2,3,3) !="6",   
                                                 "Natural Person","Other type")))))
        
      # Do some checks
      fdf_nrows <- nrow(fdf) # Get the number of rows after the merge
      if(fdf_nrows == expnrows){
        cat("Number of rows == Number of expected rows \n")
      }
      else{
        stop("Number of rows in merged df != Number of expected rows")
      }
    }
    # 3 Print the performance message
    endtime <- Sys.time()
    fntime  <- round(endtime-starttime,1)
    mess    <- cat("Public procurement processes ",type," clean and ready. Tiempo: ",fntime," segundos \n")
    mess2    <- cat("Type chosen by user is: ",type,"\n")
    # 4 Return the final dataframe
    return(fdf)
  }
  
  # 0 Test the user introduced the correct string
  else{
    stop("Error: function only accepts 'simple' or 'complex' type")
  }
}

# Fn11: complex_ocds_tenders = Get the cleaned complex ocids with the tenderers info
complex_ocds_tenders_df <- function(df,df2,type,num_competitors){
  complex_tenders_list <- list() # List that will store the cleaned dataframes
  nc_df   <- df %>% select(tender_numberofcompetitors) %>% # Retrieve only number of competitors
    unique() %>% filter(tender_numberofcompetitors>1)      # Get unique values
  nc_vec  <- nc_df$tender_numberofcompetitors[order(nc_df$tender_numberofcompetitors)] # Get the number of competitors in a vector for the loop
  maxiter <- length(nc_vec) # Define the maximum element of the vector
  # Run the loop
  for (i in 1:maxiter){
    num_competitors <- nc_vec[i] # Get the number of competitors
    user_message <- paste0("Currently working with ocids with ",num_competitors," distinct tenderers \n")
    cat(user_message)
    cdf <- separate_ocds_df(df,df2,type="complex",num_competitors)
    complex_tenders_list[[i]] <- cdf
    rm(cdf)
  }
  complex_tenders <- do.call(rbind,complex_tenders_list)
  return(complex_tenders)
}


# Fn12: ruc_name_clean = Get the name and ruc id for government entities
ruc_name_clean <- function(ocds_ecu_new){
  
  # S1. Get name and ruc id only from 15-23 data
  df <- ocds_ecu_new %>%                                 # From 15-23 info
        select(buyer_name,buyer_id2) %>% unique() %>%    # Get RUC and name
        rename(entidad_ruc=buyer_id2,entidad=buyer_name) # rename to match Kapak var names
  # S2. Get the names with various RUC ids in a new df
  df_d <- df %>% get_dupes(entidad) %>%               # Get duplicated names
              select(entidad,dupe_count) %>% unique() # Get unique values only
  # S3. Identify the duplicated names in the original dataframe
  df <- merge(df,df_d,by="entidad",all.x=T) # Merge that with the prior df
  df <- df %>%                              # Call ruc_name df
        mutate(dupe_count=ifelse(is.na(dupe_count), # Put 0 for unique names
                                 0,dupe_count))     # Otherwise dupe_count
  # S4. Split the ruc and name df into unique and duplicated
  df_u <- df %>% filter(dupe_count==0)  # Unique
  df_d <- df %>% filter(dupe_count!=0)  # Duplicated
  # S5. Prepare to export the two dataframes as lists
  df_list <- list() # Define the list
  df_list[[1]] <- df_u   # Unique     = first list element
  df_list[[2]] <- df_d   # Duplicated = second list element
  
  return(df_list) 
}
  

# Fn13: ruc_name_d_sri_clean = Clean the duplicated names by using SRI registry (it returns unique but again duplicated dfs)
ruc_name_d_sri_clean <- function(df,file_path){
  # S1. Open xlsx file with the name as given by the SRI
  df_xlsx <- read.xlsx(file_path,sheet="Sheet 1") # Open the file
  # S2. Test that every RUC number from the df is in the xlsx file
  df_xlsx_t <- df_xlsx %>% select(buyer_id2,buyer_name_sri,same_sri_name) # Stay only with the ruc id and the check column from the xlsx file
  mdf <- merge(df,df_xlsx_t,                      # Do a left-join based in the ruc id
               by.x="entidad_ruc",by.y="buyer_id2",all.x=T)
  tdf <- mdf %>% filter(is.na(same_sri_name)) # Get all the Null values (searching for new cases)
  tnum <- nrow(tdf)                           # Number of rows in the df
  if(tnum == 0){                              # Check if I need to add new cases
    cat("All the state entities in the ruc_name_d df are in the xlsx file")             # Message when succesful
  }
  else {
    stop("Error: There are some entities that are not in the xlsx file, please check")  # Message if an error happens
  }
  # S3. Format the two dataframes that will be exported
  df_u <- mdf %>% filter(same_sri_name==1) %>%         # Filter the corrected cases
    select(entidad_ruc,buyer_name_sri,dupe_count) %>%  # Select only interest vars
    rename(entidad=buyer_name_sri) %>%                 # Rename to match the prior dfs
    select(entidad,entidad_ruc,dupe_count)             # Reorder to match the prior dfs
  df_d <- mdf %>% filter(same_sri_name>1) %>%          # Filter the non-corrected cases
    select(entidad,entidad_ruc,dupe_count)             # Select only interest vars
  # S4. Export the two dataframes into a list
  df_list <- list()    # Define the output list
  df_list[[1]] <- df_u # The corrected, now unique df
  df_list[[2]] <- df_d # The unable to be corrected, duplicated df
  
  return(df_list)
}  


# Fn14: manual_ruc_name = Get the manually matched name ruc combinations for public buyers
manual_ruc_name <- function(fpath){
  # S1. Open the excel file
  df <- read.xlsx(fpath,sheet="Sheet 1") # xlsx files providing ruc and name
  # S2. Select the output
  df <- df %>% select(entidad,entidad_ruc) # Ruc and name columns are enough
  # S3. Export the df
  return(df)
}

# Fn15: format_kapak_sie_12_14_01 = Format the 2012-2014 Subasta Inversa Electrónica Information provided by the Kapak team
format_kapak_sie_12_14_01 <- function(df){
  # S0. Get the proper firms ID for some records
  file_path <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/raw/Kapak/supc_ruc_name_corr.xlsx"
  df_xlsx  <- read.xlsx(file_path,sheet="Hoja1")                # Open the file with the corrected IDs (ruc) 
  df_xlsx  <- df_xlsx %>%                                       # Select the prior ruc and the corrected ruc 
    select(ruc_del_adjudicatario,ruc_corregido) %>%             # Select the prior ruc and the corrected ruc 
    mutate(indicator=1)                                         # Input an indicator var
  fdf <- merge(df,df_xlsx,by="ruc_del_adjudicatario",all.x = T) # Left-join to get the corrected ruc
  # S1. Get the number of tenderers for some cases
  tenderers_fp <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/raw/Kapak/sie_participantes_man.xlsx"
  tdf_xlsx <- read.xlsx(tenderers_fp,sheet="tenderers") # Open tenderers file
  tdf_xlsx <- tdf_xlsx %>%                              # Format the df
              filter(!is.na(tenderer_id2)) %>%          # Filter and get only the proccesses with valid tenderers
              select(codigo,conteo)        %>%          # Stay with the process code  
              unique() %>%                              # Unique values
              rename(tender_numberofcompetitors=conteo) # Rename for the merge 
  fdf <- merge(fdf,tdf_xlsx,by="codigo",all.x=T)         # Left-join to get the number of competitors 
  # S2. Create vars and format names
  fdf <- fdf %>%                                               # Call the df
    mutate(ruc_del_adjudicatario=ifelse(is.na(indicator),      # Indicates the ruc is correct
                                        ruc_del_adjudicatario, # Not change the correct rucs
                                        ruc_corregido)) %>%    # Input the proper id (for the incorrect ones)
    mutate(ruc_nn=grepl("\\D",ruc_del_adjudicatario),          # ID with non-numeric characters
           ruc_nc=nchar(ruc_del_adjudicatario)) %>%            # ID length
    rename(buyer_name=entidad,tender_description=descripcion,  # Change names
           buyer_name=entidad,                                 # Change names
           supplier_name=nombre_del_adjudicatario) %>%         # Change names
    mutate(award_date=as.Date(fecha_de_adjudicacion),          # Date from string to date format
           award_amount=as.numeric(gsub(",", "",monto_de_adjudicacion))) %>% # Award amount from string to number format 
    mutate(ocid= paste0("ocds-5wno2w-",codigo),                # Unique public procurement process id (Add text to meet format for other years)
           release_id=paste0(codigo,"-2024-03-01T00:00:00.000Z"), # Add text to meet format for other years 
           award_yearmonth=substring(fecha_de_adjudicacion,1,7),  # Year - Month in string format 
           tender_id = codigo,tender_title=codigo,             # String variable to meet format
           tender_status="complete",                           # String variable to meet format
           #tender_numberofcompetitors=NA,                     # Null since idk the number of competitors (this remain as pending work)
           buyer_id=paste0("EC-RUC-",entidad_ruc,"-0000"),     # Add text to meet format for other years
           buyer_type_id = "RUC",                              # String variable to meet format  
           procurementMethod="open",                           # String variable to meet format
           procurementMethodDetails="Subasta Inversa Electrónica", # String variable to meet format
           mainProcurementCategory=NA,                         # Null since idk if the process is a good or service (this remain as pending work) 
           supplier_id=ifelse(ruc_nn==T,                       # Test non-numeric characters  
                              paste0("ID-",ruc_del_adjudicatario,"-0000"), # IDs with characters --> ID-XXX-0000
                       ifelse(ruc_nc!=13,                      # Test length != 13 characters
                              paste0("ID-",ruc_del_adjudicatario,"-0000"), # IDS with nchar!=13  --> ID-XXX-0000 
                              paste0("EC-RUC-",ruc_del_adjudicatario,"-0000"))), # All other IDs --> RUC-XXX-0000
           supplier_id2=ruc_del_adjudicatario,                 # Supplier ID
           supplier_type_id=ifelse(ruc_nn==T,"ID",             # IDs with characters --> ID
                            ifelse(ruc_nc!=13,"ID",            # IDS with nchar!=13  --> ID
                                          "RUC")),             # All other IDs       --> RUC
           supplier_type=ifelse(ruc_nn==T,"Foreign",           # IDs with characters --> Foreign
                         ifelse(ruc_nc!=13,"Foreign",          # IDS with nchar!=13  --> Foreign
                                       "Domestic"))) %>%       # All other IDs       --> Domestic
    mutate(supplier_type_company=ifelse(supplier_type=="Foreign",supplier_type, # Foreign supplier --> Foreign
                                 ifelse(supplier_type=="Domestic" &     # Test Domestic supplier
                                        nchar(supplier_id2)==13 &       # Test RUC has 13 characters
                                        substr(supplier_id2,3,3)=="9",  # Test the 3rd char = 9
                                        "Legal Entity",                 # Domestic & RUC 13 chars & 3rd char == 9 --> Legal Entity
                                 ifelse(supplier_type=="Domestic" &     # Test Domestic supplier
                                        nchar(supplier_id2)==13 &       # Test RUC has 13 characters
                                        substr(supplier_id2,3,3)=="6",  # Test the 3rd char = 6    
                                        "State-own",                    # Domestic & RUC 13 chars & 3rd char == 6 --> State-own
                                 ifelse(supplier_type=="Domestic" &     # Test Domestic supplier
                                        nchar(supplier_id2)==13 &       # Test RUC has 13 characters
                                        substr(supplier_id2,3,3)!="9" & # Test the 3rd char != 9
                                        substr(supplier_id2,3,3)!="6",  # Test the 3rd char != 6 
                                        "Natural Person","Other type")))), # Domestic & RUC 13 chars & 3rd char != 6 & 9 --> Natural Person, Other otherwise
           category="subasta_inversa_electronica",                      # Category name
           file_name="02_adjudicaciones de procesos sie finalizados_rucs.csv", # File name (information origin)
           file_published_date=as.Date("2024-03-03")) %>%               # File date
    rename(award_id=codigo,buyer_id2=entidad_ruc)                       # Change names
  # S3. Export the df
  return(fdf)
}

# Fn16: format_kapak_sie_12_14_02 = Format the 2012-2014 Subasta Inversa Electrónic Information (seect vars)
format_kapak_sie_12_14_02 <- function(df){
  fdf <- df %>% select(ocid,award_id,                        # Select variables
         release_id,award_date,                              # Select variables
         award_yearmonth,award_amount,                       # Select variables
         tender_id,tender_title,                             # Select variables
         tender_status,tender_description,                   # Select variables
         tender_numberofcompetitors,buyer_id,                # Select variables
         buyer_id2,buyer_type_id,                            # Select variables
         buyer_name,buyer_ciiu,                              # Select variables
         buyer_ciiu_section,buyer_ciiu_division,             # Select variables
         buyer_ciiu_group,buyer_ciiu_class,                  # Select variables
         buyer_econ_activity,buyer_ciiu_section_des,         # Select variables
         buyer_ciiu_division_des,buyer_ciiu_group_des,       # Select variables
         buyer_ciiu_class_des, procurementMethod,            # Select variables
         procurementMethodDetails,mainProcurementCategory,   # Select variables
         supplier_id,supplier_id2,                           # Select variables
         supplier_type_id,supplier_type,                     # Select variables
         supplier_name,supplier_ciiu,                        # Select variables
         supplier_ciiu_section,supplier_ciiu_division,       # Select variables
         supplier_ciiu_group,supplier_ciiu_class,            # Select variables
         supplier_econ_activity,supplier_ciiu_section_des,   # Select variables
         supplier_ciiu_division_des,supplier_ciiu_group_des, # Select variables
         supplier_ciiu_class_des,supplier_type_company,      # Select variables
         category,file_name,                                 # Select variables
         file_published_date)                              # Select variables
  return(fdf)
}

# Fn17: sri_supp_tend_clean = Format the names to put ciiu and econ activity to suppliers and tenders
sri_supp_tend_clean <- function(df,type){
  # 0 Test the user introduced the correct string
  if(type %in% c("suppliers","tenderers")){     # True condition
    # 1. Rename the variables accordingly to the type
    if(type=="suppliers"){                      # Type == suppliers
      fdf <- df %>%                             # Call the df
             rename(supplier_id2=buyer_id2,     # id name change
                    supplier_name2=buyer_name2, # name change
                    supplier_ciiu=buyer_ciiu,   # ciiu name change
                    supplier_econ_activity=buyer_econ_activity) # econ activity name change
    }                                           # End of type == suppliers
    if(type=="tenderers"){                      # Type == tenderers
      fdf <- df %>%                             # Call the df
        rename(tenderer_id2=buyer_id2,          # id name change
               tenderer_name2=buyer_name2,      # name change
               tenderer_ciiu=buyer_ciiu,        # ciiu name change
               tenderer_econ_activity=buyer_econ_activity) # econ activity name change
    }                                           # End of type == tenderers 
    # 2. Return the data frame
    return(fdf)
  }
  # 0 Error message in case the user has wrongly imputed the type
  else{
    stop("Error: function only accepts 'suppliers' or 'tenderers' type")
  }
}

# Fn18 ocds_ecu_format = Format the final dataframes after inputting the ciiu code and economic activity
ocds_ecu_format <- function(df,sri_df){
  # S1. Merge the data frame with the sri registry
  fdf  <- merge(df,sri_df,by="tenderer_id2",all.x=T)
  # S2. Input the descriptions of the tenderers
  fdf <- ciiu_levels(df=fdf,type="tenderers")  # Adds all the ciiu levels
  # S3. Select the variable order
  fdf <- fdf %>% select(ocid,award_id,                                    # Select variables
                        release_id,award_date,                            # Select variables
                        award_yearmonth,award_amount,                     # Select variables
                        tender_id,tender_title,                           # Select variables
                        tender_status,tender_description,                 # Select variables
                        tender_numberofcompetitors,buyer_id,              # Select variables
                        buyer_id2,buyer_type_id,                          # Select variables
                        buyer_name,buyer_ciiu,                            # Select variables
                        buyer_ciiu_section,buyer_ciiu_division,           # Select variables
                        buyer_ciiu_group,buyer_ciiu_class,                # Select variables
                        buyer_econ_activity,buyer_ciiu_section_des,       # Select variables
                        buyer_ciiu_division_des,buyer_ciiu_group_des,     # Select variables
                        buyer_ciiu_class_des,procurementMethod,           # Select variables
                        procurementMethodDetails,mainProcurementCategory, # Select variables
                        supplier_id,supplier_id2,                         # Select variables
                        supplier_type_id,supplier_type,                   # Select variables
                        supplier_name,supplier_ciiu,                      # Select variables
                        supplier_ciiu_section,supplier_ciiu_division,     # Select variables
                        supplier_ciiu_group,supplier_ciiu_class,          # Select variables
                        supplier_econ_activity,supplier_ciiu_section_des, # Select variables
                        supplier_ciiu_division_des,supplier_ciiu_group_des, # Select variables
                        supplier_ciiu_class_des,supplier_type_company,    # Select variables
                        category,file_name,                               # Select variables
                        file_published_date,tenderer_id,                  # Select variables
                        tenderer_name,tenderer_ciiu,                      # Select variables
                        tenderer_ciiu_section,tenderer_ciiu_division,     # Select variables
                        tenderer_ciiu_group,tenderer_ciiu_class,          # Select variables
                        tenderer_econ_activity,tenderer_ciiu_section_des, # Select variables
                        tenderer_ciiu_division_des,tenderer_ciiu_group_des, # Select variables
                        tenderer_ciiu_class_des,tenderer_type_id,         # Select variables
                        tenderer_id2,tenderer_type,                       # Select variables
                        tenderers_num,tenderer_winner,                    # Select variables
                        tenderer_type_company)                            # Select variables
  # S3. Sort by award_id
  fdf <- fdf %>% arrange(award_id)
  # S4. Return the final data frame
  return(fdf)
}

# Fn19: format_kapak_sie_12_14_02 = Format the 2012-2014 Giro Especifico de Negocio Information provided by the Kapak team
format_kapak_gen_12_14_01 <- function(df){
  # S0. Get the proper firms ID for some records
  file_path <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/raw/Kapak/supc_ruc_name_corr.xlsx"
  df_xlsx  <- read.xlsx(file_path,sheet="Hoja1")                # Open the file with the corrected IDs (ruc) 
  df_xlsx  <- df_xlsx %>%                                       # Select the prior ruc and the corrected ruc 
    select(ruc_del_adjudicatario,ruc_corregido) %>%             # Select the prior ruc and the corrected ruc 
    mutate(indicator=1)                                         # Input an indicator var
  df <- merge(df,df_xlsx,by="ruc_del_adjudicatario",all.x = T)  # Left-join to get the corrected ruc
  # S1. Create vars and format names
  df <- df %>%                                                  # Call the df
        mutate(ruc_del_adjudicatario=ifelse(is.na(indicator),   # Indicates the ruc is correct
                                     ruc_del_adjudicatario,     # Not change the correct rucs
                                     ruc_corregido))  %>%       # Input the proper id (for the incorrect ones)
        mutate(ruc_nn =grepl("\\D",ruc_del_adjudicatario),      # ID with non-numeric characters
               ruc_nc =nchar(ruc_del_adjudicatario),            # ID length  
               name_nc=nchar(nombre_del_adjudicatario))         # Firm name length
  # S2. Handle missing RUC IDs and names
  df_01 <- df_gen_ruc_name_type(df=df,type="Complete")          # Complete (Name and RUC)
  df_02 <- df_gen_ruc_name_type(df=df,type="No RUC, no name")   # No RUC, no name (pending to be dealt with)
  df_03 <- df_gen_ruc_name_type(df=df,type="No RUC, name")      # No RUC, name (pending to map the pending cases)
  fdf   <- rbind(df_01,df_02,df_03)                             # Bind all the dfs 
  #fdf <- df
  return(fdf)
}


# Fn20: df_gen_ruc_name_type = Handles all te cases in which there is no ruc firm id
df_gen_ruc_name_type <- function(df,type){
  # S0. Test the user introduced the correct string
  if(type %in% c("Complete","No RUC, no name","No RUC, name")){ # True condition start
    # S1. Filter for all the obs that meet the complete criteria
    if(type == "Complete"){                          # Type = Complete sub-case start
       fdf <- df %>% filter(ruc_nc!=0 & name_nc!=0)  # Firm ID and name complete
    }                                                # Type = Complete sub-case end
    # S1. Filter for all the obs that meet the No RUC, no name criteria
    if(type == "No RUC, no name"){                   # Type = No RUC, no name sub-case start
       fdf <- df %>% filter(ruc_nc==0 & name_nc==0)  # No firm ID and no name
    }                                                # Type = No RUC, no name sub-case end
    # S1. Filter for all the obs that meet the No RUC, name criteria
    if(type == "No RUC, name"){                      # Type = Nor RUC, name sub-case start
       # S1.1 Search for those who match the name and have a RUC firm ID
       ldf <- df %>% filter((ruc_nc==0 & name_nc!=0) |    # No firm ID but a name
                            (is.na(ruc_nc) & name_nc!=0)) # No firm ID but a name
       rdf <- df %>% filter(ruc_nc!=0 & name_nc!=0) %>% # Get all the ruc & names combinations 
              select(ruc_del_adjudicatario,          # Ruc and name vars only
                     nombre_del_adjudicatario) %>%   # Ruc and name vars only
              unique()                               # Unique combination
       drdf <- rdf %>%                               # Identify those wit the samename and multiple firms IDs
               get_dupes(nombre_del_adjudicatario) %>% # Same name multiple firms IDs
               select(nombre_del_adjudicatario,      # Retrieve name and dup counter only
                      dupe_count)                    # Retrieve name and dup counter only 
       rdf <- merge(rdf,drdf,by="nombre_del_adjudicatario",all.x=T) # Left-join to detect multiple ruc-name combinations 
       rdf <- rdf %>% filter(is.na(dupe_count)) %>%  # Stay only with the unique combinations
              select(nombre_del_adjudicatario,       # Name and RUC vars only
                     ruc_del_adjudicatario) %>%      # Name and RUC vars only
               rename(ruc_del_adjudicatario_corr=ruc_del_adjudicatario) # Rename to make the left-join 
       mdf <- merge(ldf,rdf,by="nombre_del_adjudicatario",all.x=T)   # Left-join to get the ruc ID for the firms that matched names
       nom_mdf <- mdf %>% filter(!is.na(ruc_del_adjudicatario_corr)) # Filter the non-missing obs (the ones with a successfull left-join) 
       nom_mdf <- nom_mdf %>%                        # Call the sucessful df
                  mutate(ruc_del_adjudicatario=ruc_del_adjudicatario_corr) # Replace the RUC ID
       m_mdf   <- mdf %>% filter(is.na(ruc_del_adjudicatario_corr))  # Filter the missing obs (the ones who failed the left-join)
       fdf     <- rbind(nom_mdf,m_mdf)               # Merge the two dfs
       fdf     <- fdf %>% select(-c(ruc_del_adjudicatario_corr)) # Remove the extra var
    }                                                # Type = Nor RUC, name sub-case end
  }                                                  # True condition end
  else{                                              # False condition, stop if the user inputted this wrong
    stop("Wrong type input, the function only handles 'Complete',
         'No RUC, no name' and 'No RUC, name'")
  }
  return(fdf) # Return the final data frame
}

# Fn21: soce_list_files = Retrieve all the files in a folder
soce_list_files <- function(wd,global_wd){
  setwd(wd)                 # Set the user input as wd
  files <- list.files(".")  # List all the files in the folder
  setwd(global_wd)          # Set back the global wd
  return(files)             # Return the files names vector
}

# Fn22: soce_processes = Open the file imputed by the user
soce_processes <- function(wd,file_path){
  # S1. Open the file
  df <- read.csv(file = paste0(wd,"/",file_path),           # Open each csv file
                 header=T)                                  # Open the csv file
  # S2. Do some cleaning
  df <- df %>%                                              # Filter only finished processes
        filter(Estado.del.Proceso=="\nFinalizada") %>%      # Filter only finished processes
        mutate(presupuesto=gsub("\\$", "",Presupuesto.Referencial.Total.sin.iva.)) %>% # Delete "$" special character
        mutate(presupuesto=gsub("\\,", "",presupuesto)) %>% # Delete "," special character
        mutate(presupuesto=as.numeric(presupuesto))         # String to numeric
  return(df)                                                # Return the final df
}

# Fn23: format_kapak_sie_12_14_03 = Format the SIE data to meet specific questions
format_kapak_sie_12_14_03 <- function(df){
  # S1. Format vars accordingly to a necessity
  fdf <- df %>%                                    # Call the df
    mutate(award_amount=as.numeric(gsub(",", "",monto_de_adjudicacion))) %>% # Award amount from string to number format 
  return(fdf) # Return the final df
}

# Fn23: ciiu_levels = Add the distinct ciiu levels classes and classifications
ciiu_levels <- function(df,type){
  # 0. Test the user introduced the correct string
  if(type %in% c("buyers,suppliers","tenderers")){                         # True condition
     # S1. Open the CIIU codes in all their levels 
     ciiu_fp   <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/data/raw/CIIU/CIIU_codes.xlsx" # File path
     df_ciiu_s <- read.xlsx(ciiu_fp, sheet="section")                      # CIIU section level
     df_ciiu_d <- read.xlsx(ciiu_fp, sheet="division")                     # CIIU division level
     df_ciiu_g <- read.xlsx(ciiu_fp, sheet="group")                        # CIIU group level
     df_ciiu_c <- read.xlsx(ciiu_fp, sheet="class")                        # CIIU class level
     # S2. Buyers, sellers sub-cases
     if(type=="buyers,suppliers"){                                         # Buyers,sellers sub-case start
        # S2.1 Prepare the ciiu df for the merges
        df_ciiu_s_buyer <- df_ciiu_s %>%                                   # Set the buyers ciiu df
                           rename(buyer_ciiu_section=ciiu_section,         # Rename the var for the merge
                                  buyer_ciiu_section_des=ciiu_section_des) # Rename the var for the merge
        df_ciiu_s_supplier <- df_ciiu_s %>%                                # Set the sellers ciiu df
                           rename(supplier_ciiu_section=ciiu_section,      # Rename the var for the merge
                                  supplier_ciiu_section_des=ciiu_section_des) # Rename the var for the merge
        df_ciiu_d_buyer <- df_ciiu_d %>%                                   # Set the buyers ciiu df
                           rename(buyer_ciiu_division=ciiu_division,       # Rename the var for the merge
                                  buyer_ciiu_division_des=ciiu_division_des)  # Rename the var for the merge
        df_ciiu_d_supplier <- df_ciiu_d %>%                                # Set the sellers ciiu df
                              rename(supplier_ciiu_division=ciiu_division, # Rename the var for the merge
                                     supplier_ciiu_division_des=ciiu_division_des) # Rename the var for the merge
        df_ciiu_g_buyer <- df_ciiu_g %>%                                   # Set the buyers ciiu df
                           rename(buyer_ciiu_group=ciiu_group,             # Rename the var for the merge
                                  buyer_ciiu_group_des=ciiu_group_des)     # Rename the var for the merge
        df_ciiu_g_supplier <- df_ciiu_g %>%                                # Set the sellers ciiu df
                              rename(supplier_ciiu_group=ciiu_group,       # Rename the var for the merge
                                     supplier_ciiu_group_des=ciiu_group_des) # Rename the var for the merge
        df_ciiu_c_buyer <- df_ciiu_c %>%                                   # Set the buyers ciiu df
                           rename(buyer_ciiu_class=ciiu_class,             # Rename the var for the merge
                                  buyer_ciiu_class_des=ciiu_class_des)     # Rename the var for the merge
        df_ciiu_c_supplier <- df_ciiu_c %>%                                # Set the sellers ciiu df
                              rename(supplier_ciiu_class=ciiu_class,       # Rename the var for the merge
                                     supplier_ciiu_class_des=ciiu_class_des) # Rename the var for the merge
        # S2.2 Prepare the ocds df for the merge
        df <- df %>% mutate(buyer_ciiu_section=substr(buyer_ciiu,1,1),        # Get the first ciiu string for the buyers
                            buyer_ciiu_division=substr(buyer_ciiu,1,3),       # Get the first three ciiu strings for the buyer
                            buyer_ciiu_group=substr(buyer_ciiu,1,4),          # Get the first four ciiu strings for the buyer
                            buyer_ciiu_class=substr(buyer_ciiu,1,5),          # Get the first five ciiu strings for the buyer
                            supplier_ciiu_section=substr(supplier_ciiu,1,1),  # Get the first ciiu string for the supplier
                            supplier_ciiu_division=substr(supplier_ciiu,1,3), # Get the first three ciiu strings for the supplier
                            supplier_ciiu_group=substr(supplier_ciiu,1,4),    # Get the first four ciiu strings for the supplier
                            supplier_ciiu_class=substr(supplier_ciiu,1,5))    # Get the first five ciiu strings for the buyer
        # S2.3 Do the merges
        fdf <- merge(df,df_ciiu_s_buyer     ,by="buyer_ciiu_section"    ,all.x=T) # Merge to get the buyer ciiu's descriptions
        fdf <- merge(fdf,df_ciiu_s_supplier ,by="supplier_ciiu_section" ,all.x=T) # Merge to get the suppliers ciiu's descriptions
        fdf <- merge(fdf,df_ciiu_d_buyer    ,by="buyer_ciiu_division"   ,all.x=T) # Merge to get the buyer ciiu's descriptions
        fdf <- merge(fdf,df_ciiu_d_supplier ,by="supplier_ciiu_division",all.x=T) # Merge to get the suppliers ciiu's descriptions
        fdf <- merge(fdf,df_ciiu_g_buyer    ,by="buyer_ciiu_group"      ,all.x=T) # Merge to get the buyers ciiu's descriptions
        fdf <- merge(fdf,df_ciiu_g_supplier ,by="supplier_ciiu_group"   ,all.x=T) # Merge to get the suppliers ciiu's descriptions
        fdf <- merge(fdf,df_ciiu_c_buyer    ,by="buyer_ciiu_class"      ,all.x=T) # Merge to get the buyers ciiu's descriptions
        fdf <- merge(fdf,df_ciiu_c_supplier ,by="supplier_ciiu_class"   ,all.x=T) # Merge to get the suppliers ciiu's descriptions
     } # Buyers,sellers sub-case end
     # S3. Tenderer sub-case
    if(type=="tenderers"){ # Tenderer sub-case start
       # S3.1 Prepare the ciiu df for the merges
       df_ciiu_s_tenderer <- df_ciiu_s %>%                                        # Set the buyers ciiu df
                             rename(tenderer_ciiu_section=ciiu_section,           # Rename the var for the merge
                                    tenderer_ciiu_section_des=ciiu_section_des)   # Rename the var for the merge
       df_ciiu_d_tenderer <- df_ciiu_d %>%                                        # Set the buyers ciiu df
                             rename(tenderer_ciiu_division=ciiu_division,         # Rename the var for the merge
                                    tenderer_ciiu_division_des=ciiu_division_des) # Rename the var for the merge
       df_ciiu_g_tenderer <- df_ciiu_g %>%                                        # Set the buyers ciiu df
                             rename(tenderer_ciiu_group=ciiu_group,               # Rename the var for the merge
                                    tenderer_ciiu_group_des=ciiu_group_des)       # Rename the var for the merge
       df_ciiu_c_tenderer <- df_ciiu_c %>%                                        # Set the buyers ciiu df
                             rename(tenderer_ciiu_class=ciiu_class,               # Rename the var for the merge
                                    tenderer_ciiu_class_des=ciiu_class_des)       # Rename the var for the merge
       # S3.2 Prepare the ocds df for the merges
       df <- df %>% mutate(tenderer_ciiu_section=substr(tenderer_ciiu,1,1),       # Get the first ciiu string for the tenderer
                           tenderer_ciiu_division=substr(tenderer_ciiu,1,3),      # Get the first three ciiu strings for the tenderer
                           tenderer_ciiu_group=substr(tenderer_ciiu,1,4),         # Get the first four ciiu strings for the tenderer
                           tenderer_ciiu_class=substr(tenderer_ciiu,1,5))         # Get the first five ciiu strings for the tenderer
       # S3.3 Do the merges
       fdf <- merge(df,df_ciiu_s_tenderer ,by="tenderer_ciiu_section" ,all.x=T)   # Merge to get the tenderer ciiu's descriptions
       fdf <- merge(fdf,df_ciiu_d_tenderer,by="tenderer_ciiu_division",all.x=T)   # Merge to get the tenderer ciiu's descriptions
       fdf <- merge(fdf,df_ciiu_g_tenderer,by="tenderer_ciiu_group"   ,all.x=T)   # Merge to get the tenderer ciiu's descriptions
       fdf <- merge(fdf,df_ciiu_c_tenderer,by="tenderer_ciiu_class"   ,all.x=T)   # Merge to get the tenderer ciiu's descriptions
    } # Tenderers sub-case end
     # S4. Return the final data frame
     return(fdf)  # Return the df
  } # End of the true condition chunk
  # 0. Test the user introduced the correct string
  else{                                          # False condition (anything that is not true)
    stop("The function only accepts type 'buyers,sellers' or 'tenderers'") # Error message
  } # End of the false condition chunk
}

# Fn24: format_ocds_ecu = Format the ocds data (to save space) 
format_ocds_ecu <- function(df){
  # S0. Select key variables
  fdf <- df %>% 
    select(ocid,award_id,release_id,                         # Select variables
           award_date,award_yearmonth,                       # Select variables
           award_amount,tender_id,                           # Select variables
           tender_title,tender_status,                       # Select variables
           tender_description,tender_numberofcompetitors,    # Select variables
           buyer_id,buyer_id2,                               # Select variables
           buyer_type_id,buyer_name,buyer_ciiu,              # Select variables
           buyer_ciiu_section,buyer_ciiu_division,           # Select variables
           buyer_ciiu_group,buyer_ciiu_class,                # Select variables
           buyer_econ_activity,buyer_ciiu_section_des,       # Select variables
           buyer_ciiu_division_des,buyer_ciiu_group_des,     # Select variables
           buyer_ciiu_class_des,procurementMethod,           # Select variables
           procurementMethodDetails,mainProcurementCategory, # Select variables
           supplier_id,supplier_id2,supplier_type_id,        # Select variables
           supplier_type,supplier_name,                      # Select variables
           supplier_ciiu,supplier_ciiu_section,              # Select variables
           supplier_ciiu_division,supplier_ciiu_group,       # Select variables
           supplier_ciiu_class,supplier_econ_activity,       # Select variables
           supplier_ciiu_section_des,supplier_ciiu_division_des, # Select variables
           supplier_ciiu_group_des,supplier_ciiu_class_des,  # Select variables
           supplier_type_company,category,file_name,         # Select variables
           file_published_date)                              # Select variables
  # S1. Delete special characters
  fdf <- fdf %>%                                             # Select the df
         mutate(tender_description=gsub(":","",tender_description)) # Replace a special character
  fdf$tender_description <- gsub(":", "", fdf$tender_description)   # Replace a special character
  # S2. Return the final df
  return(fdf)
}

# Fn25: sie_get_all_tenders_tenderers  = Prepare the tenderers of the SIE processes in the 12-14 time span
sie_get_all_tenders_tenderers <- function(fpath){
  # 1. Open the tenderers file
  tdf <- read.xlsx(fpath,sheet="tenderers") # Open tenderers file
  # 2. Filter only the clean codes
  tdf <- tdf %>% filter(!is.na(tenderer_id2))
  # 3. Put the tenderers id in proper format
  tdf <- tdf %>%                                               # Select the df
    mutate(ocid= paste0("ocds-5wno2w-",codigo),                # Create for format purposes
           tender_id=codigo,                                   # Create for format purposes
           tenderer_id=paste0("EC-RUC-",tenderer_id2,"-0000"), # Add text to meet format for other years 
           tenderer_type_id = "RUC",                           # String variable to meet format
           tenderer_type="Domestic",                           # I only accept domestic suppliers
           tenderers_num=conteo)                               # Only document supported tenderers
  # 4. Filter and return the final data frame
  tdf <- tdf %>%                           # Select the df                   
    select(ocid,tender_id,tenderer_id,     # Select vars
           tenderer_name,tenderer_type_id, # Select vars
           tenderer_id2,tenderer_type,     # Select vars
           tenderers_num)                  # Select vars
  # 5. Return the final dataset 
  return(tdf) 
}

# Fn26: clean_sri_file_parallel = Clean SRI registry data files in parallel computing process
clean_sri_file_parallel <- function(working_directory){
  # 1. Set the wd to the user input and call the files in the wd
  setwd(working_directory)  # Temporary wd change
  files <- list.files(".")  # List all the files (fn input)
  wd    <- getwd()          # Data main folder as wd (fn input)
  # 2. Clean the files in parallel
  sri_reg <- foreach(f=files,.packages = c("tidyverse","readxl"),.combine = "rbind") %dopar% {
    a <- clean_sri_file(f,wd)
  }
  # 3. Return the final data frame
  return(sri_reg)
  }
# End of file