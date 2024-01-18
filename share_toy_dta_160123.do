* Toy dta file for sending to Carlos Uribe
clear all
set more off

cd "C:\Users\nicoc\Dropbox\IDB\ComprasAbierta-Ecuador\data\final"
global dataout "C:\Users\nicoc\Dropbox\IDB\ShocksPetroleros\data"

* Open the original df and create year_id var
use "ocds_ecu.dta", clear



* Get carlos his database * Document this please 
gen year = substr(award_year,1,4)
keep year supplier_id2
duplicates drop
save "$dataout\winners_rucs_years.dta",replace



*keep if ocid =="ocds-5wno2w-MCO-GADPC-41-2021-54001"

browse if supplier_id2 == "0990604169001"




keep if buyer_name == "HOSPITAL DE ESPECIALIDADES CARLOS ANDRADE MARIN"



use "tenderers_temp_files\888_889_batches.dta", clear

keep if ocid == "ocds-5wno2w-MCO-GADPC-41-2021-54001"


count if buyer_name == "