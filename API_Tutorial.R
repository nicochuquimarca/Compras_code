# Tutorial to use an API - Open Weather
# Link of tutorial: https://datacornering.com/how-to-use-openweather-api-in-r/

# Load Packages, setwd and call the API key
packs <- list("tidyr","dplyr","jsonlite")
lapply(packs,library,character.only=T)
wdp <- "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador"
setwd(wdp)
source("Compras_code/source_code/ow_api_key.R")

# Parameters to call the API
lat = 56.9496
lon = 24.1052
my_dt = as.numeric(as.POSIXct(strftime(Sys.Date()-0)))
# Merge parameters and call the info
url <- paste0("http://api.openweathermap.org/data/2.5/onecall/timemachine?lat=",lat,
              "&lon=",lon,"&dt=",my_dt,"&appid=",APIk)
ow <- fromJSON(url) # This has an error because my account has not been activated yet
