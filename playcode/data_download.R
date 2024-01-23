start <- Sys.time()

invisible(lapply(c("doSNOW", "parallel", "devtools", "rvest", "tidyverse", "utils", "data.table"), library, character.only = T))

laptop <- "C:/Users/nicoc/Dropbox"

setwd(laptop); wd <- getwd()
rm(laptop)

n.cores <- parallel::detectCores() - 1
my.cluster <- parallel::makeCluster(n.cores, type = "PSOCK")
registerDoSNOW(my.cluster)

download_data <- FALSE
csv_folder <- paste0(wd, "/ChileAttendance/data/csv")
# Download data ----
## Check the file for October, 2022.
if(download_data == TRUE){
  page <- read_html("https://datosabiertos.mineduc.cl/asistencia-declarada-mensual-2/")
  
  # Get zip and rar files
  zip_links <- page %>%
    html_nodes("a[href*='.zip'], a[href*='.rar']") %>%
    html_attr("href")
  
  # where you should save the compressed files
  zip_folder <- paste0(wd,"/ChileAttendance/data/zip")
  
  
  # Actually download the files
  download_ <- function(zip_link, destination = zip_folder){
    zip_url <- zip_link
    zip_file <- file.path(destination, basename(zip_link))
    
    download.file(zip_url, destfile = zip_file, cacheOK = FALSE, mode = "wb")
  }
  # Parallelization for speeding things up
  foreach(zip = zip_links, .packages = c("dplyr", "stringr", "rvest")) %dopar% {
    download_(zip_link = zip)
  }
}

# Decompress files ----
## To do list (check for the unrar function)
decompress <- function(zip_file){
  name_ <- tools::file_path_sans_ext(basename(zip_file))
  temp_folder <- file.path(tempdir(), name_)
  
  name_1 <- basename(zip_file)
  
  type <- substr(name_1, nchar(name_1)-3, nchar(name_1))
  
  if(type == ".rar"){
    z7 <- shQuote("C:/Program Files/7-Zip/7z.exe")
    cmd <- paste(z7, "x", zip_file, paste0("-o", temp_folder))
    system(cmd)
  } else if(type == ".zip"){
    unzip(zip_file, exdir = temp_folder)
  }
  
  subfolders <- list.dirs(temp_folder, full.names = T)
  
  if (length(subfolders) == 0) {
    csv_files <- list.files(temp_folder, pattern = "\\.csv$", full.names = TRUE, ignore.case = TRUE)
    if(length(csv_files)==0){
      csv_files <- list.files(temp_folder, pattern = "\\.xlsx$", full.names = TRUE, ignore.case = TRUE)
    }
    
    for (csv_file in csv_files) {
      objective <- file.path(csv_folder, basename(csv_file))
      file.copy(csv_file, objective)
    }
  } else {
    for (subfolder in subfolders) {
      csv_files <- list.files(subfolder, pattern = "\\.csv$", full.names = TRUE, ignore.case = TRUE)
      if(length(csv_files)==0){
        csv_files <- list.files(temp_folder, pattern = "\\.xlsx$", full.names = TRUE, ignore.case = TRUE)
      }
      for (csv_file in csv_files) {
        objective <- file.path(csv_folder, basename(csv_file))
        file.copy(csv_file, objective)
      }
    }
  }
  unlink(temp_folder, recursive = T)
}
zip_folder <- paste0(wd, "/ChileAttendance/data/zip_manually")
zip_files <- list.files(zip_folder, full.names = T)
foreach(zip = zip_files)%dopar%{
  decompress(zip_file = zip)
}

# Rename the CSV files ----
rename_csv <- function(csv_file){
  
  name_original <- basename(csv_file)
  
  name_lower <- tolower(name_original)
  
  values <- unlist(strsplit(name_lower, "_"))
  
  if(substr(name_lower, 0,1) == "2"){
    month <- values[3]; year <- values[4]
  }else{
    month <- values[2]; year <- values[3]
  }
  
  new_name <- paste0(paste(year, month, sep = "_"),".csv")
  
  file.rename(from = paste(csv_folder, name_original, sep="/"), to = paste(csv_folder, year, new_name, sep ="/"))
}
csv_files <- list.files(csv_folder, full.names = T)
foreach(csv = csv_files)%dopar%{
  rename_csv(csv_file = csv)
}

# 2013, 2014, and 2018 have issues for row binding, solve them
issues <- function(year, month){
  data <- data.table::fread(paste0(wd,"/ChileAttendance/data/csv/",year,"/", year, "_", month, ".csv"))
  # Solve this issues
  if(year == 2013 & (month != "marzo" | month != "abril")){
    data <- data %>% mutate(SAL_ESTADO = -1)
  }else if(year == 2014 & (month == "marzo" | month == "abril" | month == "mayo")){
    data <- data %>% mutate(COD_PRO_RBD = -1,
                            COD_DEPE2 = -1)
  }else if(year == 2018 & (month != "septiembre" | month != "octubre" | month != "noviembre" | month != "diciembre")){
    data <- data %>% mutate(NOM_REG_RBD_A = "NA")
  }

  
  # change the order
  if(year == 2013){
    data <- relocate(data, AGNO, MES_ESCOLAR, RBD, DGV_RBD, NOM_RBD, COD_REG_RBD,
                     COD_COM_RBD, NOM_COM_RBD, RURAL_RBD, COD_DEPE, COD_ENSE, COD_GRADO,
                     LET_CUR, MRUN, GEN_ALU, FEC_NAC_ALU, COD_COM_ALU,
                     NOM_COM_ALU, SAL_ESTADO, DIAS_ASISTIDOS, DIAS_TRABAJADOS, ASIS_PROMEDIO)
  }else if (year == 2014){
    data <- relocate(data, AGNO, MES_ESCOLAR, RBD, DGV_RBD, NOM_RBD, COD_REG_RBD, COD_PRO_RBD,
                     COD_COM_RBD, NOM_COM_RBD, RURAL_RBD, COD_DEPE, COD_DEPE2, COD_ENSE, COD_GRADO,
                     LET_CUR, MRUN, GEN_ALU, FEC_NAC_ALU, COD_COM_ALU,
                     NOM_COM_ALU, DIAS_ASISTIDOS, DIAS_TRABAJADOS, ASIS_PROMEDIO)
  }else if (year == 2018){
    data <- relocate(data, AGNO, MES_ESCOLAR, RBD, DGV_RBD, NOM_RBD, COD_REG_RBD, COD_PRO_RBD,
                     COD_COM_RBD, NOM_COM_RBD, COD_DEPROV_RBD, NOM_DEPROV_RBD, RURAL_RBD, COD_DEPE, COD_DEPE2, COD_ENSE, COD_ENSE2, COD_GRADO,
                     LET_CUR, MRUN, GEN_ALU, FEC_NAC_ALU, COD_COM_ALU,
                     NOM_COM_ALU, DIAS_ASISTIDOS, DIAS_TRABAJADOS, ASIS_PROMEDIO, NOM_REG_RBD_A)
  }
  write.csv2(data, paste0(wd,"/ChileAttendance/data/csv/",year,"/",year,"_",month,".csv"), row.names = FALSE)
}

foreach(m = c("mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"), .packages = c("data.table", "dplyr"))%dopar%{
  a <- issues(year = 2013, month = m)
}

foreach(m = c("marzo", "abril", "mayo"), .packages = c("data.table", "dplyr"))%dopar%{
  a <- issues(year = 2014, month = m)
}

foreach(m = c("marzo", "abril", "mayo", "junio", "julio", "agosto"), .packages = c("data.table", "dplyr"))%dopar%{
  a <- issues(year = 2018, month = m)
}

# Detener el clúster al finalizar
stopCluster(my.cluster)

end <- Sys.time()
end-start

rm(csv_files, csv_folder, download_data, end, start, zip_files, zip_folder, decompress, rename_csv)

# EOF