import os

import gspread
import json

'''
https://docs.gspread.org/en/latest/api.html
'''

# os.system('pip install gspread oauth2gc')

folder_id = '1kNwsLTlujtjTQpXpLu_vnW0O29LbE9un'

gc = gspread.service_account_from_dict(json.load(open("creds.json", "r")))
book = gc.create("Test1", folder_id)

gc.insert_permission(
  file_id=book.id, 
  value=None,
  perm_type='anyone', 
  role='reader', 
  notify=False, 
  email_message=None, 
  with_link=False
  )

print(book.url)

sheet = book.sheet1
sheet.update_title("Vehicle")

sheet.format("A2:B2", {
    "backgroundColor": {
      "red": 0.0,
      "green": 0.0,
      "blue": 0.0
    },
    "horizontalAlignment": "CENTER",
    "textFormat": {
      "foregroundColor": {
        "red": 1.0,
        "green": 1.0,
        "blue": 1.0
      },
      "fontSize": 12,
      "bold": True
    }
})

sheet.freeze(rows=2, cols=1)
sheet.merge_cells("A3:A5", merge_type='MERGE_ALL')


sheet.append_rows(
  values = [
    [1,2,3,4],
    ['a','b','c'],
    ['hello']
  ], 
  value_input_option='RAW', 
  insert_data_option=None, 
  table_range=None
  )

sheet.batch_update([{
    'range': 'A1:B1',
    'values': [['42', '43']],
}, {
    'range': 'C5:D5',
    'values': [['44', '45']],
}])


# book.share(
#   value='abarajithan07@gmail.com', 
#   perm_type='anyone', 
#   role='reader', 
#   notify=True, 
#   email_message="Dear Aba\nYou sheet is here", 
#   with_link=True
#   )

sheet.update_cell(2,2, "CHANGED")  # Update one cell

# sheet = gc.open("tutorial").sheet1  # Open the spreadhseet
# data = sheet.get_all_records()  # Get a list of all records
# row = sheet.row_values(3)  # Get a specific row
# col = sheet.col_values(3)  # Get a specific column
# cell = sheet.cell(1,2).value  # Get the value of a specific cell
# insertRow = ["hello", 5, "red", "blue"]
# sheet.append_rows(values=["one", "two", "three"], value_input_option='USER_ENTERED')
# numRows = sheet.row_count  # Get the number of rows in the sheet