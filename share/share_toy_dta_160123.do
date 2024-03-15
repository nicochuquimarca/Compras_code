* Toy dta file for sending to Carlos Uribe
clear all
set more off
set processors 2
* 
cd "C:\Users\nicoc\Dropbox\IDB\ComprasAbierta-Ecuador\data\final"
global datain  "C:\Users\nicoc\Dropbox\IDB\ComprasAbierta-Ecuador\data\raw\sercop_proveedores"
global dataout "C:\Users\nicoc\Dropbox\IDB\ShocksPetroleros\data"

* Open the original df and create year_id var
use "ocds_ecu.dta", clear

* Get carlos his database * Document this please 
gen year = substr(award_year,1,4)
keep year supplier_id2
duplicates drop
//save "$dataout\winners_rucs_years.dta",replace

* Give Carlos the suppliers databases for 2008-2023, without the year DOCUMENT THIS
* Prepare for the merge
use "$dataout\winners_rucs_years.dta", clear
tempfile winners
drop year
duplicates drop
save `winners'
* Open the new database
import excel using "$datain\Proveedores.xlsx", ///
	   sheet("Proveedores") cellrange(A5:O415871) firstrow clear
clonevar supplier_id2 = Ruc
clonevar supplier_name = RazónSocial
merge 1:1 supplier_id2 using `winners',gen(supplier_id2_matched)
* Data trimming
keep if supplier_id2_matched == 1   // obs from master only
keep if Tipodepersona == "Jurídica" // Only companies
keep if País == "ECUADOR"			// Only from ECUADOR
gen rucl = strlen(Ruc)			    // Check the number of characters for each RUC
keep if rucl == 13
* Change names to make it comparable
keep supplier_id2 supplier_name
* Identifier variable
gen treated0814 = 1
* Rename RUC variable
rename supplier_id2 FirmsID
* Change the string type to match Sara
format %-29s FirmsID
* Save
save "$dataout\rucs_other_years.dta", replace