/////////////// OIL SHOCKS ON PRIVATE SECTOR COMPANIES /////////////////////////
//////////////        SHARE DATA WITH USFQ PARTNERS   //////////////////////////
////////////////////////////////////////////////////////////////////////////////

/*
Author: Nicolás Chuquimarca, under the guidance of Wladimir Zanoni
Objective: Central script that produces the shared files with USFQ team (Sara, Carlos and Diego)
version 0.1, 2023-11-09: First share script draft
version 1.0, 2024-03-19: Re-organize, optimize and document the shared files
version 1.1, 2024-04-05: Share a new variable named states_contract
version 1.2, 2024-04-15: Update the script given that SIE 12-14 data was binded
version 1.3, 2024-04-26: Update the script since I added CIIU distinct levels
version 2.0, 2024-06-06: Transform the string variables to numerics to save computer memory
version 2.1, 2024-06-07: Put back to strings some vars (due to further programming in the USFQ team)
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
	* Create some custom vars for CIIU section
	global section_vars buyer_ciiu_section_des supplier_ciiu_section_des ///
						tenderer_ciiu_section_des
	foreach vv of global section_vars{
		encode `vv', gen(`vv'_c)
	}
	* Transform string variables to numeric to make the dta lighter
	* Pending to change: buyer_ciiu supplier_ciiu tenderer_ciiu procurementMethod (do not touch these for now, Sara needs them in string type)
	global str_t_num_vars tender_status 			  /// Tender status
	procurementMethodDetails		  				  /// Procurement Methods
	mainProcurementCategory							  /// Procurement category
	category										  /// Procurement category 			
	buyer_type_id								      /// Buyer: ID type
	buyer_econ_activity 							  /// Buyer: Econ activity
	buyer_ciiu_section  buyer_ciiu_section_des   	  /// Buyer: CIIU section
	buyer_ciiu_division buyer_ciiu_division_des       /// Buyer: CIIU division
	buyer_ciiu_group 	buyer_ciiu_group_des          /// Buyer: CIIU group
	buyer_ciiu_class 	buyer_ciiu_class_des		  /// Buyer: CIIU class
	supplier_type supplier_type_company				  /// Supplier: Company type and type
	supplier_type_id								  /// Supplier: ID type
	supplier_econ_activity 							  /// Supplier: Econ activity
	supplier_ciiu_section  supplier_ciiu_section_des  /// Supplier: CIIU section
	supplier_ciiu_division supplier_ciiu_division_des /// Supplier: CIIU division
	supplier_ciiu_group    supplier_ciiu_group_des    /// Supplier: CIIU group
	supplier_ciiu_class    supplier_ciiu_class_des    /// Supplier: CIIU class
	tenderer_type tenderer_type_company				  /// Supplier: Company type and type
	tenderer_type_id								  /// Supplier: ID type
	tenderer_econ_activity							  /// Tenderer: Econ activity
	tenderer_ciiu_section  tenderer_ciiu_section_des  /// Tenderer: CIIU section
	tenderer_ciiu_division tenderer_ciiu_division_des /// Tenderer: CIIU division
	tenderer_ciiu_group    tenderer_ciiu_group_des    /// Tenderer: CIIU group
	tenderer_ciiu_class    tenderer_ciiu_class_des    /// Tenderer: CIIU class
	tenderer_winner									   // Tenderer: Winner or Loser 
	foreach vv of global str_t_num_vars{
		di "Currently transforming the" _skip(2) "`vv'" _skip(2) "var to numeric"
		encode `vv', gen(temp_var) label(`vv'_labs)
		drop `vv'
		rename temp_var `vv'
	}
	* Label vars and reorder them
	do "Compras_code/source_code/ocds_ecu_final_labels.do"
	* Trimm variables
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
	* Create some custom vars for CIIU section
	global section_vars buyer_ciiu_section_des supplier_ciiu_section_des ///
						tenderer_ciiu_section_des
	foreach vv of global section_vars{
		encode `vv', gen(`vv'_c)
	}
	* Create variables, label vars and trim the data
	do "Compras_code/source_code/ocds_ecu_final_labels.do"
	keep if tenderer_winner == "winner"
	gen year = substr(award_year,1,4)    // Create year variable
	gen num_contracts = 1
	collapse (sum) award_amount num_contracts, by(year supplier_id2 supplier_name supplier_type_company)
	rename supplier_id2 FirmsID         // rename variable to match Sara dta
	rename award_amount states_contract // Change the name
	* Save the shared file
	save "$dataout\winners_rucs_years.dta",replace // save the final shared file
	
	** other_years
	* Open winners_rucs_years 
	use "$dataout\winners_rucs_years.dta", clear // Contains winners in the 15-23 time span for all ocds types and 12-14 for SIE
	tempfile winners                             // Declare a temp-file
	drop if inlist(year,"2012","2013","2014")    // Keep only 2015-2023 time span obs
	keep if supplier_type_company == "Legal Entity" // Stay only with firms (remove foreign,individuals and public firms)
	keep FirmsID 
	duplicates drop								 // Remove the duplicates 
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