* Share the dataframe with the proper labels
* Use the corrected dta file (2024-01-16)
clear all
set more off

cd "C:\Users\nicoc\Dropbox\IDB\ComprasAbierta-Ecuador\data\final"

global dataout "C:\Users\nicoc\Dropbox\IDB\ShocksPetroleros\data"

* Open the original df and create year_id var
use "$dataout\FirmsPanel_2012_2021.dta", clear
egen year_id = concat(year FirmsID)
* Drop firms that do not enable the 1:1 relation for the merge
duplicates tag year_id , gen(dupid)
keep if dupid==0
* Merge
merge 1:1 year_id using "firms_gs.dta", nogenerate
* Final datacleansing
drop year_id dupid
replace gov_sales=0 if gov_sales==. & year>2014
label variable gov_sales "Sales to Government entities (since 2015)"

* Write the final dataset (uncomment for changes)
//save "$dataout\FirmsPanel_2012_2021_gov_sales.dta",replace

di "Finish!"