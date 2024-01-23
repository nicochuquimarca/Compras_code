# Learn to use the rvest package
# Package
packs <- list("tidyverse","dplyr","rvest","polite")
lapply(packs, library, character.only=T)

# Tutorial
purl     <- "https://rvest.tidyverse.org/articles/starwars.html"
starwars <- read_html("https://rvest.tidyverse.org/articles/starwars.html")
# Search the html sections
films <- starwars %>% html_elements("section")
films
# Now use html_element() to extract one element per film
title <- films %>% html_element("h2") %>% html_text2()
# Use html_attr()to get data attributes
episode <- films %>% html_element("h2") %>% html_attr("data-id") %>% readr::parse_integer()

episode

# Transform directly to a table
html <-  read_html("https://en.wikipedia.org/w/index.php?title=The_Lego_Movie&oldid=998422565")
rshtml <- read_html("https://en.wikipedia.org/wiki/Robert_Solow")

html_df <- html %>% html_element(".tracklist") %>% html_table()






# See how to get the prices and check the 
# Try to scrap price data from mercado libre
ml_url <- "https://listado.mercadolibre.com.ec/playstation-4#D[A:playstation%204]"
ml <- read_html(ml_url)
ml_sections <- ml %>% html_elements("section")
ml_sections

# 