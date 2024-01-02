# Do the bar plot for the greatest buyer and seller
# Packages
packs <- list("dplyr","ggplot2")
lapply(packs, library, character.only=T)
rm(packs)
# Load the data
setwd("C:\\Users\\nicoc\\Dropbox\\IDB\\ComprasAbierta-Ecuador")
load("data\\final\\ocds_ecu.Rdata")


# Bar plots
# All time top 25 buyers ----
ocds_ecu_b <- ocds_ecu %>% group_by(buyer_name) %>%  # Award by buyer
              summarise(amount=sum(award_amount,na.rm=T)) %>%
              arrange(desc(amount)) %>% head(25)     # Sort and filter top 25
# Plot all the time.
top25b_ally <- ggplot(ocds_ecu_b,aes(x = reorder(buyer_name,amount),y=amount))+
  geom_bar(stat="identity", fill="#004e70") + coord_flip() +
  ggtitle("Ecuador Public Procurement by Buyer Entity top 25 (2015-2023) - US$") +
  labs(x = NULL, y = "Public Procurement US$ millions") +  # Hide axis titles
  theme(axis.text.y = element_text(size = 7)) +
  scale_y_continuous(labels = scales::dollar_format(scale = 1e-6)) +  # Format y-axis labels as US dollars
  geom_text(aes(label = scales::dollar(amount), hjust = 1.1), 
            vjust = 0.5, size = 3, color = "white")

ggsave("results\\figures\\top25buyers.png", plot = top25b_ally, width = 12, height = 4, units = "in")


# Plot for each year
ocds_ecu_by <- ocds_ecu %>% mutate(year= substr(award_yearmonth,1,4)) %>% 
               group_by(buyer_name,year) %>%  # Award by buyer
               summarise(amount=sum(award_amount,na.rm=T))
ocds_ecu_l <- list()
top25b_y <- list()

for (i in 1:9) {
  # Filter the df
  ocds_ecu_l[[i]] <- ocds_ecu_by %>% filter(year==paste0("20",i+14)) %>%
                     arrange(desc(amount)) %>% head(25)     # Sort and filter top 25
  # Do the plot
  top25b_y[[i]] <- ggplot(ocds_ecu_l[[i]],aes(x = reorder(buyer_name,amount),y=amount))+
    geom_bar(stat="identity", fill="#004e70") + coord_flip() +
    ggtitle(paste0("Ecuador Public Procurement by Buyer Entity top 25 20",i+14," - US$")) +
    labs(x = NULL, y = "Public Procurement US$ millions") +  # Hide axis titles
    theme(axis.text.y = element_text(size = 7)) +
    scale_y_continuous(labels = scales::dollar_format(scale = 1e-6)) +  # Format y-axis labels as US dollars
    geom_text(aes(label = scales::dollar(amount), hjust = 1.1), 
              vjust = 0.5, size = 3, color = "white")
  # Store the plot
  ggsave(paste0("results\\figures\\top25buyers",i+14,".png"), plot = top25b_y[[i]], width = 12, height = 4, units = "in")
}


# All time top 25 sellers ----
ocds_ecu_s <- ocds_ecu %>% group_by(supplier_name) %>%  # Award by buyer
  summarise(amount=sum(award_amount,na.rm=T)) %>%
  arrange(desc(amount)) %>% head(25)     # Sort and filter top 25
# Plot all the time0.
top25s_ally <- ggplot(ocds_ecu_s,aes(x = reorder(supplier_name,amount),y=amount))+
  geom_bar(stat="identity", fill="#004e70") + coord_flip() +
  ggtitle("Ecuador Public Procurement by Supplier Company top 25 (2015-2023) - US$") +
  labs(x = NULL, y = "Public Procurement US$ millions") +  # Hide axis titles
  theme(axis.text.y = element_text(size = 7)) +
  scale_y_continuous(labels = scales::dollar_format(scale = 1e-6)) +  # Format y-axis labels as US dollars
  geom_text(aes(label = scales::dollar(amount), hjust = 1.1), 
            vjust = 0.5, size = 3, color = "white")
ggsave("results\\figures\\top25suppliers.png", plot = top25s_ally, width = 12, height = 4, units = "in")


# Plot by year
ocds_ecu_sy <- ocds_ecu %>% mutate(year= substr(award_yearmonth,1,4)) %>% 
  group_by(supplier_name,year) %>%  # Award by buyer
  summarise(amount=sum(award_amount,na.rm=T))
ocds_ecu_sl <- list()
top25s_y <- list()

for (i in 1:9) {
  # Filter the df
  ocds_ecu_sl[[i]] <- ocds_ecu_sy %>% filter(year==paste0("20",i+14)) %>%
    arrange(desc(amount)) %>% head(25)     # Sort and filter top 25
  # Do the plot
  top25s_y[[i]] <- ggplot(ocds_ecu_sl[[i]],aes(x = reorder(supplier_name,amount),y=amount))+
    geom_bar(stat="identity", fill="#004e70") + coord_flip() +
    ggtitle(paste0("Ecuador Public Procurement by Buyer Entity top 25 20",i+14," - US$")) +
    labs(x = NULL, y = "Public Procurement US$ millions") +  # Hide axis titles
    theme(axis.text.y = element_text(size = 7)) +
    scale_y_continuous(labels = scales::dollar_format(scale = 1e-6)) +  # Format y-axis labels as US dollars
    geom_text(aes(label = scales::dollar(amount), hjust = 1.1), 
              vjust = 0.5, size = 3, color = "white")
  # Store the plot
  ggsave(paste0("results\\figures\\top25suppliers",i+14,".png"), plot = top25s_y[[i]], width = 12, height = 4, units = "in")
}
