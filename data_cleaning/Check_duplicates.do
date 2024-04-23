* Duplicates problem *

***************************** SET STATA ****************************************
clear all
set more off 
set maxvar 50000
set scheme s2mono
set seed 1234
set processors 2
cd "C:\Users\nicoc\Dropbox\IDB\ComprasAbierta-Ecuador"
global dataout "C:\Users\nicoc\Dropbox\IDB\ShocksPetroleros\data"

* Open the final dataset
use "data\final\ocds_ecu_final.dta", clear  // Contains winners and losers
do "Compras_code/source_code/ocds_ecu_final_labels.do" // Label vars
gen year = substr(award_yearmonth,1,4)    // Create year variable
* Data triming and tagging
keep if tenderer_winner == "winner"
duplicates tag award_id, gen(dup_award_id)
keep if dup_award_id > 0 
sort award_id
* Questions: which types of procurement processes is causing the duplicates?
tab category // The come mainly from catalogo_electronico_mejor_oferta
tab file_name

* Tackle catalogo_electronico_mejor_oferta first
//keep if category == "catalogo_electronico_mejor_oferta"
//keep if year == "2021"


//export excel using "C:\Users\nicoc\Downloads\problematic_2021_awards_raw.xlsx", ///
//      firstrow(var) replace
