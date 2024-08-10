/////////////// OIL SHOCKS ON PRIVATE SECTOR COMPANIES /////////////////////////
///////////////           DESCRIPTIVE STATISTICS       /////////////////////////
////////////////////////////////////////////////////////////////////////////////

/*
Author: Nicolás Chuquimarca (IDB)
Objective: Create informative insights of the data
Versions
version 0.1, 2024-07-09: Answer the first questions

Relevant questions
Q[1]: TOP BUYERS FOR EACH YEAR Q1 = What are the top 10 buyers in each year?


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
}
di "End of SET STATA section"

**************************** DATA **********************************************
{
use "data\final\ocds_ecu_final.dta", clear // Final data: contains winners and losers
}
di "End of DATA section"

************ Q[1]: TOP BUYERS FOR EACH YEAR Q1 *********************************
{
keep if tenderer_winner == "winner"
gen year = year(award_date)
keep if year == 2018



collapse (sum) award_amount, by(buyer_name)
sort award_amount
gen award_amount_thousands = award_amount/1000
gen award_amount_millions  = award_amount/1000000
* Rank the companies
gen ranking = _n
qui summ ranking, d
scalar r_max = r(max)
scalar r_min = r_max - 9
* Filter to get the top 10
keep if ranking > r_min

* Label ranking using buyer name
labmask ranking, values(buyer_name)



// ylabel(`=scalar(r_min)'(1)`scalar(r_max)',valuelabel angle(0) labsize(tiny))

local yrlabel `=scalar(r_min)'(1)`scalar(r_max)'
twoway (bar award_amount_millions ranking, horizontal ///
		ylabel(`yrlabel',valuelabel angle(0) labsize(tiny)) ///
		xtitle("USD Millions")) 
 


}
di "End of Q[1]"