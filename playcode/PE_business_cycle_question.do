* Oil Shocks on private sector companies *
* Solve the question: Purchases done by PE can be different from macro business cycle

* Set Stata
clear all
set more off
cd "C:\Users\nicoc\Dropbox\IDB\ComprasAbierta-Ecuador\data\final"

* Open the data
use "ocds_ecu.dta", clear


* Aggregate the data
keep if buyer_id2 == "1768153530001"

collapse (sum) award_amount  , by(award_date)
* Plot the year-month data


// Set the time variable
tsset award_date

// Create a two-way plot
twoway (line award_amount award_date, sort) ///
       , title("Procceses") ///
       xtitle("Date") ytitle("Purchases")