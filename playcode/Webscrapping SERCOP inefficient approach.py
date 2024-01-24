# Learn to use the pyautogui module to control the mouse and keyboard
# Load package and set working directory
import pyautogui as pag
import pandas as pd
import os
import math
wdp = "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador"
# Change the working directory
os.chdir(wdp)
os.getcwd()

# Pending job: Call the module that contains the functions
# Call the source code
#scode_directory = "C:/Users/nicoc/Dropbox/IDB/ComprasAbierta-Ecuador/Compras_code/playcode"
#os.chdir(scode_directory)
#from pyautoguifns.py import hellofn


# Get all the possible keyboard keys uncomment if needed
# pag.KEYBOARD_KEYS

# --- Global parameters --- #
mtime            = 1

# SOCE positions#
soce_wb_begin_x       = 30
soce_wb_begin_y       = 260
soce_wb_select_x      = 1800
soce_wb_select_y      = 1040
soce_wb_silly_click_x = soce_wb_select_x - 800
soce_wb_silly_click_y = soce_wb_select_y - 400
soce_wb_nextpage_x    = 140
soce_wb_nextpage_y    = 975


# Excel and Chrome icons location
excel_icon_x     = 750
excel_icon_y    = 1050
chrome_icon_x   = excel_icon_x - 50
chrome_icon_y   = excel_icon_y 

# Top of the excel file
excel_filetop_x = 50
excel_filetop_y = 350

# Remove formar button in the excel file
excel_fileqformat_x = 750
excel_fileqformat_y = 115

# Function list
# Fn1: top_soce_copy = Goes to the top of the page and copy the info
def top_soce_copy(time=1):
  pag.moveTo(soce_wb_begin_x, soce_wb_begin_y, duration=time)    # Move the mouse to the top-left of the screen
  pag.dragTo(soce_wb_select_x, soce_wb_select_y, duration=time)  # Drag the mouse to the bottom-right of the screen
  pag.hotkey('ctrl', 'c')                                        # Press Ctrl-C to copy the selected text

# Fn2: enter_excel = Enters into the excel file
def enter_excel(time=1):
  pag.moveTo(excel_icon_x, excel_icon_y, duration=time) # Go to the excel icon in the task bar
  pag.click(button='left')                               # Click the left button  

# Fn3: paste_excel1 = Paste the copied text in the excel file (in the first iteration)
def paste_excel1(time=1):
  pag.moveTo(excel_filetop_x,excel_filetop_y, duration=time)
  pag.click(button='left') # Click the left button
  pag.hotkey('ctrl', 'v') # Press Ctrl-V to paste the text

# Fn4: remove_format = Remove the format of the pasted text in the excel file
def remove_format(time=1):
  pag.moveTo(excel_fileqformat_x,excel_fileqformat_y, duration=1)
  pag.click(button='left') # Click the left button

# Fn5: delete_3lastsrows_jumps (not used at the moment) = Delete the last 3 rows that have no relevant information
def delete_3lastsrows_jumps(time=1):
  pag.moveTo(excel_filetop_x+300,excel_filetop_y, duration=1)
  pag.click(button='left')     # Click the left button    
  pag.hotkey('ctrl', 'up')     # Go to the top row
  pag.hotkey('ctrl', 'left')   # Go to the left most column  
  pag.hotkey('ctrl', 'down')   # Press Ctrl-Shift-Down to select the last row
  pag.hotkey('shift', 'space') # Press Ctrl-Shift-Down to select the last row
  pag.hotkey('ctrl', '-')      # Press Ctrl-Shift-Down to select the last row
  pag.hotkey('up')             # Go to upper row
  pag.hotkey('shift', 'space') # Press Ctrl-Shift-Down to select the last row
  pag.hotkey('ctrl', '-')      # Press Ctrl-Shift-Down to select the last row
  pag.hotkey('up')             # Go to upper row
  pag.hotkey('shift', 'space') # Press Ctrl-Shift-Down to select the last row
  pag.hotkey('ctrl', '-')      # Press Ctrl-Shift-Down to select the last row
#  pag.click(button='left')     # Click the left button

# Fn5.1: delete_3lastsrows_nojumps = Delete the last 3 rows that have no relevant information
def delete_3lastsrows_nojumps(time=1):
  pag.moveTo(excel_filetop_x,excel_filetop_y, duration=time)
  pag.click(button='left')     # Click the left button    
  pag.hotkey('ctrl', 'up')     # Go to the top row
  pag.hotkey('ctrl', 'left')   # Go to the left most column  
  pag.hotkey('ctrl', 'down')   # Press Ctrl-Shift-Down to select the last row
  pag.hotkey('shift', 'space') # Press Ctrl-Shift-Down to select the last row
  pag.hotkey('ctrl', '-')      # Press Ctrl-Shift-Down to select the last row
  pag.hotkey('ctrl', '-')      # Press Ctrl-Shift-Down to select the last row
  pag.hotkey('ctrl', '-')      # Press Ctrl-Shift-Down to select the last row
#  pag.click(button='left')     # Click the left button

# Fn5.1: excel_silly_click = Click on the excel file and go to the last row
def excel_silly_click(time=1):
  pag.moveTo(excel_filetop_x,excel_filetop_y, duration=time)
  pag.click(button='left')     # Click the left button    
  pag.hotkey('ctrl', 'up')     # Go to the top row
  pag.hotkey('ctrl', 'left')   # Go to the left most column  
  pag.hotkey('ctrl', 'down')   # Press Ctrl-Shift-Down to select the last row
  
# Fn6: chrome_goback = go back to google chrome
def chrome_goback(time=1):
  pag.moveTo(chrome_icon_x,chrome_icon_y, duration=time)
  pag.click(button='left') # Click the left button
  pag.moveTo(soce_wb_silly_click_x, soce_wb_silly_click_y, duration=mtime)
  pag.click(button='left') # Click the left button

# Fn7: next_page_scroll = Go to the next page and scroll down
def next_page_scroll(time=1):
  pag.moveTo(soce_wb_nextpage_x,soce_wb_nextpage_y,duration=time)
  pag.click(button='left') # Click the left button
  pag.moveTo(700, 655, duration=mtime)
  pag.click(button='left') # Click the left button
  pag.scroll(-10000)

# Fn8: paste_excel2 = Paste the copied text in the excel file (for iterations 2 to n)
def paste_excel2(time=1):
  pag.moveTo(excel_filetop_x+300,excel_filetop_y, duration=time)
  pag.click(button='left') # Click the left button
  pag.hotkey('ctrl', 'left') # Press Ctrl-Down to go to the left column
  pag.hotkey('ctrl', 'down') # Press Ctrl-Down to go to the last row
  pag.hotkey('ctrl', 'v') # Press Ctrl-V to paste the text

# Fn9: save_excelfile = Save the excel file
def save_excelfile(time=1):
  pag.hotkey('ctrl', 'g') # Press Ctrl-S to save the file
  
# Fn10: maxiter = Maximum number of iterations
def maxiter(num_cases):
  batches = num_cases/20
  batches_r = math.ceil(batches)
  return batches_r

maxi = maxiter(num_cases=8898)

for i in range(1, maxi+1):
  if i == 1:
    # Step on the first iteration
    top_soce_copy(time=mtime)             # step1: go to the top, copy and paste
    enter_excel(time=mtime)               # step2: enter in the excel file
    paste_excel1(time=mtime)              # step3: paste the copied text in the excel file (in the first iteration)
    remove_format(time=mtime)             # step4: remove the format of the pasted text in the excel file
    delete_3lastsrows_nojumps(time=mtime) # step5: delete the last 3 rows that have no relevant information
    chrome_goback(time=mtime)             # step6: go back to google chrome
    next_page_scroll(time=mtime)          # step7: go to the next page and scroll down
    print("Page " + str(i) + " done!")    # step8: print the page number
  else:
    top_soce_copy(time=mtime)
    enter_excel(time=mtime)   
    paste_excel2(time=mtime)  
    remove_format(time=mtime)
    delete_3lastsrows_jumps(time=mtime)
    save_excelfile(time=mtime)
    chrome_goback(time=mtime) 
    next_page_scroll(time=mtime)
    print("Page " + str(i) + " done!")

    # I reached until the case 4281
    