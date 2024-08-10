/////////////// OIL SHOCKS ON PRIVATE SECTOR COMPANIES /////////////////////////
//////////////            CLEAN SUPPLIER RUC DATA       ////////////////////////
////////////////////////////////////////////////////////////////////////////////

/*
Author: Nicolás Chuquimarca, under the guidance of Wladimir Zanoni
version 0.1, 2024-03-08: Document the RUC cleaning procedure
version 0.2, 2024-03-09: Export the tables, and export the clean dta file
version 1.0, 2024-03-19: Export the final dta
version 1.1, 2024-06-12: Export the final dta to a shared folder
*/

***************************** SET STATA ****************************************
{
clear all
set more off 
set maxvar 50000
set scheme s2mono
set seed 1234
set processors 2
cd "C:\Users\nicoc\Dropbox\IDB\ComprasAbierta-Ecuador\data\final"
global datain  "C:\Users\nicoc\Dropbox\IDB\ComprasAbierta-Ecuador\data\raw\sercop_proveedores"
global dataout "C:\Users\nicoc\Dropbox\IDB\ComprasAbierta-Ecuador\data\final"
global tabtexout "C:\Users\nicoc\Dropbox\Apps\Overleaf\ShocksPetroleros\tables"
global data_share_out "C:\Users\nicoc\Dropbox\IDB\ShocksPetroleros\data\raw"
}
di "End of SET STATA section"

************************* DATA AND TABLES **************************************
{
	* Open data and create variables
	{
	import excel using "$datain\Proveedores.xlsx", /// Open the excel file
	      sheet("Proveedores") cellrange(A5:O415871) firstrow clear // exc. file option
	* Create variables
	gen Other = (País != "ECUADOR") 				 // Identify Ecuador only
	label define Other_labs 0 "Ecuador" 1 "Other"  // Label values Ecuador
	label values Other Other_labs				 // Label values Ecuador 
	gen rucl = strlen(Ruc)							 // Check the number of characters for each RUC
	gen state_firm = ( real(substr(Ruc,3,1))==6 )    // Check that the supplier is a public company
	gen ruc_char = regexm(Ruc, "[A-Za-z]")           // Checks whethers ruc has a string
	}
	di "End of open data and create variables"
	
	* Table 1: Number of suppliers Ecuador and Other countries
	{
	    * Define matrices to be exported
		mat supp_by_country   = J(2,2,.)
		mat supp_by_country_t = J(1,2,.)
		* Name rows
		mat rownames supp_by_country    = "Ecuador" "Other"
		mat rownames supp_by_country_t  = "Total"
		* Get the total number of suppliers and store in a scalar
		count
		scalar supp_total = r(N)
		* Count suppliers
		forvalues i = 0/1{
		    qui count if Other == `i'
			mat supp_by_country[`i'+1,1] = `r(N)'
			mat supp_by_country[`i'+1,2] =  100*(`r(N)'/supp_total)
		}
		mat supp_by_country_t[1,1] = supp_total
		mat supp_by_country_t[1,2] = supp_by_country[1,2] + supp_by_country[2,2]
		* Export the matrices (currently the dropbox folder is not sync)
		esttab matrix(supp_by_country,  fmt(%10.0fc %10.2f))    ///
		using "$tabtexout\suppliers_country.tex", label nomtitles ///
		style(tex) fragment booktabs plain   collabels(,none) replace 
		* Export the total matrix
		esttab matrix(supp_by_country_t, fmt(%10.0fc %10.2f))    ///
		using "$tabtexout\suppliers_country_total.tex", label nomtitles ///
		style(tex) fragment booktabs plain   collabels(,none) replace
		
	}
	di "End of Table 1"
	
	* Table 2: Number of suppliers Persona Natural y Jurídica
	{
	    * Define matrices to be exported
		mat supp_by_type   = J(2,2,.)
		* Name rows
		mat rownames supp_by_type   = "Natural Person" "Legal Entity"
		* Count suppliers by type
		qui count if Tipodepersona == "Natural"
		mat supp_by_type[1,1] = `r(N)'
		mat supp_by_type[1,2] = 100*(`r(N)'/supp_total)
		qui count if Tipodepersona == "Jurídica"
		mat supp_by_type[2,1] = `r(N)'
		mat supp_by_type[2,2] = 100*(`r(N)'/supp_total)
		* Export the matrices (currently the dropbox folder is not sync)
		esttab matrix(supp_by_type, fmt(%10.0fc %10.2f))   		///
		using "$tabtexout\suppliers_type.tex", label nomtitles  ///
		style(tex) fragment booktabs plain   collabels(,none) replace 
	}
	di "End of Table 2"
	
	* Table 3: State-own suppliers
	{
	    * Define matrices to be exported
		mat supp_state_firm = J(2,2,.)
		* Name rows
		mat rownames supp_state_firm = "Other suppliers"  "State-own suppliers"
		* Count suppliers and fill the matrix
		forvalues i = 0/1{
		    qui count if state_firm == `i'
			mat supp_state_firm[`i'+1,1] = `r(N)'
			mat supp_state_firm[`i'+1,2] = 100*(`r(N)'/supp_total)
		}
		* Export the matrices
		esttab matrix(supp_state_firm, fmt(%10.0fc %10.2f))   		///
		using "$tabtexout\suppliers_state_firms.tex", label nomtitles  ///
		style(tex) fragment booktabs plain   collabels(,none) replace 
	}
	di "End of Table 3"
	
	* Table 4: Firms with characters in the RUC
	{
	    * Define the matrix
		mat supp_ruc_char = J(2,2,.)
		* Name rows
		mat rownames supp_ruc_char = "RUC with number characters only" ///	
									 "RUC with non-numeric characters"
		* Fill the matrix
		forvalues i = 0/1 {
			qui count if ruc_char == `i'
			mat supp_ruc_char[`i'+1,1] = `r(N)'
			mat supp_ruc_char[`i'+1,2] = 100*(`r(N)'/supp_total)
		}
		* Export the matrix
		esttab matrix(supp_ruc_char, fmt(%10.0fc %10.2f))   		///
		using "$tabtexout\suppliers_char_ruc.tex", label nomtitles  ///
		style(tex) fragment booktabs plain   collabels(,none) replace 
	}
	di "End of Table 4"
	
	* Table 5: Suppliers RUC length
	{
		* Define the matrix
		mat supp_ruc_length = J(18,2,.)
		* Name rows
		mat rownames supp_ruc_length = "3 characters"  "4 characters" ///
					   "5 characters"  "6 characters" ///
					   "7 characters"  "8 characters" ///
					   "9 characters"  "10 characters" ///
					   "11 characters" "12 characters" ///
					   "13 characters" "14 characters" ///
					   "15 characters" "16 characters" ///
					   "17 characters" "18 characters" ///
					   "19 characters" "20 characters"
		* Fill the matrix
		forvalues i = 1/18 {
			qui count if rucl == `i' + 2
			mat supp_ruc_length[`i',1] = `r(N)'
			mat supp_ruc_length[`i',2] = 100*(`r(N)'/supp_total)
		}
		* Export the matrix
		esttab matrix(supp_ruc_length, fmt(%10.0fc %10.4f))   		///
		using "$tabtexout\suppliers_len_ruc.tex", label nomtitles  ///
		style(tex) fragment booktabs plain   collabels(,none) replace		
		 
	}
	di "End of Table 5"
}
di "End of DATA section!"	   

******************* TRIM AND EXPORT THE DATA ***********************************
{
    * First stage trim 
	keep if Other == 0 				 // Keep only Ecuadorian suppliers
	keep if Tipodepersona == "Jurídica"  // Keep firms only
	keep if state_firm == 0				 // Keep only non-state-own suppliers
	* Second stage trim
	keep if ruc_char == 0 			     // Keep only firms without characters in the ID
	keep if rucl     == 13 				 // Keep only firms with the proper ruc length 
	* Export the data
	save "$dataout\suppliers_clean.dta", replace // final dta file in non-shared folder
	save "$data_share_out\suppliers_clean.dta", replace // dta file in shared folder
}
di "End of TRIM AND EXPORT THE DATA section, end of file"