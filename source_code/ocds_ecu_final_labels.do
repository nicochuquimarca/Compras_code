************************* LABEL VARIABLES **************************************
{
label var ocid                        "Procurement process id"
label var award_id                    "Award id" 
label var release_id                  "observation id in SERCOP system"
label var award_date                  "Contract awarding date"
label var award_yearmonth             "Contract awarding year-month"
label var award_amount                "Award value, USD"
label var tender_id                   "Tender id"
label var tender_title                "Procurement process description"
label var tender_status               "Tender status (complete=finished | active=unfinished)"
label var tender_description          "Procurement process description" 
label var tender_numberofcompetitors  "Number of tenderers"
label var buyer_id        		      "State entity id (original string)"
label var buyer_id2       			  "State entity id (RUC format)"
label var buyer_type_id 			  "State entity type of id"
label var buyer_name                  "State entity name"
label var buyer_ciiu 		          "State entitity CIIU code"
label var buyer_ciiu_section          "State entitity CIIU section"
label var buyer_ciiu_division         "State entitity CIIU division"
label var buyer_ciiu_group			  "State entitity CIIU group"
label var buyer_ciiu_class 			  "State entitity CIIU class"
label var buyer_econ_activity         "State entitity CIIU description"
label var buyer_ciiu_section_des      "State entitity CIIU section description"
label var buyer_ciiu_division_des     "State entitity CIIU division description"
label var buyer_ciiu_group_des		  "State entitity CIIU group description"
label var buyer_ciiu_class_des 		  "State entitity CIIU class description"
label var procurementMethod           "Procurement process method (direct, limited, open, selective)"
label var procurementMethodDetails    "Procurement process details (Catálogo electónico,Compra directa,etc)"
label var mainProcurementCategory     "Procuremente process aggregated categories (goods, services and works)"
label var supplier_id                 "Supplier id (original string)"
label var supplier_id2				  "Supplier id (RUC format)"
label var supplier_type_id            "Supplier type of id"
label var supplier_type               "Supplier type (Domestic or Foreign)"
label var supplier_name 			  "Supplier name"
label var supplier_ciiu               "Supplier CIIU code"
label var supplier_ciiu_section       "Supplier CIIU section"
label var supplier_ciiu_division      "Supplier CIIU division"
label var supplier_ciiu_group	      "Supplier CIIU group"
label var supplier_ciiu_class 		  "Supplier CIIU class"
label var supplier_econ_activity      "Supplier CIIU description"
label var supplier_ciiu_section_des   "Supplier CIIU section description"
label var supplier_ciiu_division_des  "Supplier CIIU division description"
label var supplier_ciiu_group_des     "Supplier CIIU group description"
label var supplier_ciiu_class_des     "Supplier CIIU class description"
label var supplier_type_company       "Supplier company type (Natural Person, Legal Entity, State-Own,etc.)"
label var category					  "Procurement process category"
label var file_name 				  "Data origin, file name"
label var file_published_date         "Data origin, file date"
label var tenderer_id                 "Tenderer id (original string)"
label var tenderer_name 			  "Tenderer name"
label var tenderer_ciiu				  "Tenderer CIIU code"
label var tenderer_ciiu_section       "Tenderer CIIU section"
label var tenderer_ciiu_division      "Tenderer CIIU division"
label var tenderer_ciiu_group		  "Tenderer CIIU group"
label var tenderer_ciiu_class 		  "Tenderer CIIU class"
label var tenderer_econ_activity	  "Tenderer CIIU description"
label var tenderer_ciiu_section_des   "Tenderer CIIU section description"
label var tenderer_ciiu_division_des  "Tenderer CIIU division description"
label var tenderer_ciiu_group_des	  "Tenderer CIIU group description"
label var tenderer_ciiu_class_des 	  "Tenderer CIIU class description"
label var tenderer_type_id            "Tenderer type of id"
label var tenderer_id2   		      "Tenderer id (RUC format)"
label var tenderer_type  			  "Tender type (Domestic or Foreign)"
label var tenderers_num 			  "Number of tenderers"
label var tenderer_winner 		      "Indicates whether the tenderer got the award (winner or loser)"
label var tenderer_type_company       "Tenderer company type (Natural Person, Legal Entity, State-Own,etc.)"
label var buyer_ciiu_section_des_c	  "Buyer CIIU custom section"
label var supplier_ciiu_section_des_c "Supplier CIIU custom section"
label var tenderer_ciiu_section_des_c "Tenderer CIIU custom section"



}
di "End of LABEL VARIABLES section!"

************************* LABEL VALUES *****************************************
{
* Define the labels
* CIIU section labels
label define buyer_ciiu_section_des_c_labs 	   ///
1  "Hospitality" 							   ///
2  "Health" 							  	   ///
3  "Non-Government Organizations" 		  	   ///
4  "Administrative and Support Services" 	   ///
5  "Finance and Insurance" 					   ///
6  "Real State" 							   ///
7  "Professional and Scientific Consulting."   ///
8  "Public administration and Social Security" ///
9  "Agriculture, Livestock and Fishing" 	   ///
10 "Arts and Entretainment" 				   ///
11 "Retail and Auto Repair" 				   ///
12	"Construction" 							   ///
13 "Water Distribution and Waste Management"   ///
14 "Education" 								   ///
15 "Mining and quarrying" 					   ///
16 "Manufacturing" 							   ///
17 "Informatio and Communications" 			   ///
18 "Services" 								   ///
19 "Gas and Electric Power Supply" 			   ///
20 "Transport and storage"
label define supplier_ciiu_section_des_c_labs  ///
1  "Household Activities" 					   ///
2  "Hospitality"							   ///
3  "Health" 								   ///
4  "Non-Government Organizations" 		  	   ///
5  "Administrative and Support Services" 	   ///
6  "Finance and Insurance" 					   ///
7  "Real State" 							   ///
8  "Professional and Scientific Consulting."   ///
9  "Public administration and Social Security" ///
10 "Agriculture, Livestock and Fishing" 	   ///
11 "Arts and Entretainment" 				   ///
12 "Retail and Auto Repair" 				   ///
13 "Construction" 							   ///
14 "Water Distribution and Waste Management"   ///
15 "Education" 							       ///
16 "Mining and quarrying" 					   ///
17 "Manufacturing" 							   ///
18 "Informatio and Communications" 			   ///
19 "Services" 								   ///
20	"Gas and Electric Power Supply" 		   ///
21	"Transport and storage"
label copy supplier_ciiu_section_des_c_labs tenderer_ciiu_section_des_c_labs
* Insert the labels
//label values buyer_ciiu_section_des_c    buyer_ciiu_section_des_c_labs
//label values supplier_ciiu_section_des_c supplier_ciiu_section_des_c_labs
//label values tenderer_ciiu_section_des_c tenderer_ciiu_section_des_c_labs
}
di "End of LABEL VALUES section!"

{
global varlist_order ocid   ///
award_id         			///
release_id       			///
award_date       			///
award_yearmonth  			///
award_amount     			///
tender_id        			///
tender_title     			///
tender_status    			///
tender_description  		///
tender_numberofcompetitors  ///
buyer_id         			///
buyer_id2        			///
buyer_type_id    			///
buyer_name       			///
buyer_ciiu       			///
buyer_ciiu_section  		///
buyer_ciiu_division  		///
buyer_ciiu_group 			///
buyer_ciiu_class 			///
buyer_econ_activity 		///
buyer_ciiu_section_des 		///
buyer_ciiu_section_des_c	///
buyer_ciiu_division_des 	///
buyer_ciiu_group_des 		///
buyer_ciiu_class_des 		///
procurementMethod 		    ///
procurementMethodDetails    ///
mainProcurementCategory     ///
supplier_id      			///
supplier_id2     			///
supplier_type_id 			///
supplier_type    			///
supplier_name    			///
supplier_ciiu    			///
supplier_ciiu_section 		///
supplier_ciiu_division 		///
supplier_ciiu_group 		///
supplier_ciiu_class 		///
supplier_econ_activity 		///
supplier_ciiu_section_des   ///
supplier_ciiu_section_des_c ///
supplier_ciiu_division_des  ///
supplier_ciiu_group_des     ///
supplier_ciiu_class_des     ///
supplier_type_company       ///
category         			///
file_name        			///
file_published_date 		///
tenderer_id      			///
tenderer_name    			///
tenderer_ciiu    			///
tenderer_ciiu_section       ///
tenderer_ciiu_division      ///
tenderer_ciiu_group 		///
tenderer_ciiu_class 		///
tenderer_econ_activity 	    ///
tenderer_ciiu_section_des   ///
tenderer_ciiu_section_des_c   ///
tenderer_ciiu_division_des  ///
tenderer_ciiu_group_des     ///
tenderer_ciiu_class_des 	///
tenderer_type_id 		    ///
tenderer_id2     		    ///
tenderer_type    		    ///
tenderers_num    		    ///
tenderer_winner  		    ///
tenderer_type_company 
order $varlist_order   
}
di "End of REORDER VARS section!"