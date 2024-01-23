# Try to scrape SERCOP data
# Packages
packs <- list("tidyverse","dplyr","rvest","polite","xml2")
lapply(packs, library, character.only=T)
# Links
sercop_url <- "https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/PC/buscarProceso.cpe?sg=1#"
sercop <-  read_html(sercop_url)
sercop
# Get the elements of the html
sercop_el_body <- sercop %>% html_element("body")
sercop_el_head <- sercop %>% html_element("head")
# Get the sub-elements
sercop_el_body_link <- sercop_el_body %>% html_element("link")
sercop_el_body_script <- sercop_el_body %>% html_element("script")
sercop_el_body_style <- sercop_el_body %>% html_element("style")
sercop_el_body


