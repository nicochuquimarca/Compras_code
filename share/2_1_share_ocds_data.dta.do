/////////////// OIL SHOCKS ON PRIVATE SECTOR COMPANIES /////////////////////////
//////////////            CLEAN SUPPLIER RUC DATA       ////////////////////////
////////////////////////////////////////////////////////////////////////////////

/*
Author: Nicolás Chuquimarca, under the guidance of Wladimir Zanoni
Objective: Central script that produces the shared files with USFQ team (Sara, Carlos and Diego)
version 0.1, 2023-11-09: First share script draft
version 1.0, 2024-03-19: Re-organize, optimize and document the shared files
version 1.1, 2024-04-05: Share a new variable named states_contract
version 1.2, 2024-04-15: Update the script given that SIE 12-14 data was binded
version 1.3, 2024-04-26: Update the script since I added CIIU distinct levels
*/

***************************** SET STATA ****************************************
{
clear all
set more off 
set maxvar 50000
set scheme s2mono
set seed 1234
set processors 2
cd "C:\Users\nicoc\Dropbox\IDB\ComprasAbierta-Ecuador"
global dataout "C:\Users\nicoc\Dropbox\IDB\ShocksPetroleros\data"
}
di "End of SET STATA section"

****************** ocds_ecu_final SHARED FILE **********************************
{
	* Open the final dataset
	use "data\final\ocds_ecu_final.dta", clear  // Contains winners and losers
	* Label vars and do some variable trimming
	do "Compras_code/source_code/ocds_ecu_final_labels.do"
	drop file_name file_published_date          // Remove two variables
	* Save the shared file
	save "$dataout\ocds_ecu_final.dta", replace // Save the file
}
di "End of ocds_ecu_final SHARED FILE"

**************** winners_rucs_years and other_years SHARED FILES ***************
{
	** winners_rucs_years
	* Open the final dataset
	use "data\final\ocds_ecu_final.dta", clear   // Contains winners and losers
	* Create variables, label vars and trim the data
	do "Compras_code/source_code/ocds_ecu_final_labels.do"
	keep if tenderer_winner == "winner"
	gen year = substr(award_year,1,4)    // Create year variable
	gen num_contracts = 1
	collapse (sum) award_amount num_contracts, by(year supplier_id2)
	keep year supplier_id2 award_amount num_contracts         // Keep only year and ruc
	duplicates drop                    // Delete duplicates
	rename supplier_id2 FirmsID        // rename variable to match Sara dta
	rename award_amount states_contract // Change the name
	* Save the shared file
	save "$dataout\winners_rucs_years.dta",replace // save the final shared file
	
	** other_years
	* Open winners_rucs_years 
	use "$dataout\winners_rucs_years.dta", clear // Contains winners in the 15-23 time span for all ocds types and 12-14 for SIE
	tempfile winners                             // Declare a temp-file
	drop if year=="2012" | ///					 // Keep only 2015-2023 time span obs
			year=="2013" | year=="2014"			 // Keep only 2015-2023 time span obs
	drop year states_contract num_contracts		 // Stay only with the supplier id
	duplicates drop						         // Remove duplicates
	save `winners'								 // Store the tempfile
	* Open the suppliers_clean dataset
	use "data\final\suppliers_clean.dta", replace // Contains the all-time state suppliers
	* Prepare for the merge
	clonevar FirmsID = Ruc						  // Change name to match Sara's
	format %-29s FirmsID                          // Change the string type to match Sara's
	clonevar supplier_name = RazónSocial		  // Firm name
	gen treated0814 = 1							  // Identifier variable
	* Do the merge with winners_rucs_years
	merge 1:1 FirmsID using `winners',gen(FirmsID_matched)
	* Trim and store the data
	keep if FirmsID_matched == 1             // Non-matched: obs from master only
	keep FirmsID supplier_name treated0814   // Keep three relevant variables
	save "$dataout\rucs_other_years.dta", replace // save the final shared file
}
di "End of winners_rucs_years and other_years SHARED FILES, end of file!"