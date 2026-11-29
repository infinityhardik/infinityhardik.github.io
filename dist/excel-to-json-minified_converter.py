import json
import os
import sys

try:
    import pandas as pd
except ImportError:
    print("❌ pandas is not installed for this Python.")
    print("👉 Run this in the VS Code terminal:")
    print("   python -m pip install pandas openpyxl xlrd")
    sys.exit(1)

# ============================================================
# 🛠️ SETTINGS (Only change values here)
# ============================================================

# 👉 Use FULL PATH instead of just file name
EXCEL_FILE = r"C:\Users\Narmada Sales\Desktop\ProductLedger.xls"

# 👉 Output path (where JSON will be saved)
OUTPUT_JSON = r"C:\Users\Narmada Sales\Desktop\products.json"

# 👉 Excel sheet name (must match exactly)
EXCEL_SHEET_NAME = "Sheet1"

# 👉 JSON main key (you can name this anything)
JSON_ROOT_KEY = "productDirectory"

# 👉 JSON format
# True  = compressed (small size)
# False = readable (formatted)
MINIFY_JSON = True


# ============================================================
# 📂 STEP 1: Check input file and output folder
# ============================================================

if not os.path.exists(EXCEL_FILE):
    print("❌ Excel file not found. Please check the path.")
    print(f"   Path used: {EXCEL_FILE}")
    sys.exit(1)

output_folder = os.path.dirname(OUTPUT_JSON)
if output_folder and not os.path.isdir(output_folder):
    print("❌ Output folder does not exist. Please create it first.")
    print(f"   Folder: {output_folder}")
    sys.exit(1)


# ============================================================
# 📖 STEP 2: Read Excel file
# ============================================================

# .xls  (old Excel)  → needs the "xlrd" library
# .xlsx (new Excel)  → needs the "openpyxl" library
try:
    df = pd.read_excel(EXCEL_FILE, sheet_name=EXCEL_SHEET_NAME)

except ImportError as error:
    print("❌ A required Excel library is missing.")
    print(f"   Details: {error}")
    print("👉 Run this in the VS Code terminal:")
    print("   python -m pip install openpyxl xlrd")
    sys.exit(1)

except ValueError as error:
    # Usually means the sheet name is wrong
    print(f"❌ Could not read sheet '{EXCEL_SHEET_NAME}'.")
    print(f"   Details: {error}")
    try:
        sheets = pd.ExcelFile(EXCEL_FILE).sheet_names
        print(f"📑 Sheets in this file: {sheets}")
    except Exception:
        pass
    sys.exit(1)

except PermissionError:
    print("❌ Cannot open the Excel file. Close it in Excel and try again.")
    sys.exit(1)


# ============================================================
# 🧹 STEP 3: Clean the data (VERY IMPORTANT)
# ============================================================

# 👉 Remove completely empty rows (like online tools do).
# Must run before empty cells are filled below, or no row would look empty.
df = df.dropna(how="all")

# 👉 Convert date columns into text (JSON does not support Excel date format)
for column in df.columns:
    if pd.api.types.is_datetime64_any_dtype(df[column]):
        # Empty dates stay empty (not the text "NaT")
        df[column] = df[column].astype(str).where(df[column].notna(), None)

# 👉 Replace empty Excel cells with empty string ""
# (instead of null, so JSON will show "" instead of null).
# astype(object) first: a number column can't hold "" otherwise.
df = df.astype(object).where(pd.notnull(df), "")


# ============================================================
# 🔄 STEP 4: Convert Excel → JSON structure
# ============================================================

# Convert each row into a JSON object
data = df.to_dict(orient="records")

# Add custom root key (final structure)
# Example:
# {
#   "productDirectory": [ ...data... ]
# }
final_data = {
    JSON_ROOT_KEY: data
}


# ============================================================
# 💾 STEP 5: Save JSON file
# ============================================================

# default=str → any leftover value JSON can't handle
# (e.g. a date inside a mixed column) is saved as text instead of crashing
with open(OUTPUT_JSON, "w", encoding="utf-8") as file:

    if MINIFY_JSON:
        # 👉 Compressed JSON (no spaces, smaller file)
        json.dump(final_data, file, separators=(",", ":"),
                  ensure_ascii=False, default=str)
    else:
        # 👉 Readable JSON (with indentation)
        json.dump(final_data, file, indent=4,
                  ensure_ascii=False, default=str)


# ============================================================
# ✅ DONE
# ============================================================

print("✅ Excel converted to JSON successfully!")
print(f"📁 File saved at: {OUTPUT_JSON}")
print(f"🧾 JSON root key: {JSON_ROOT_KEY}")
print(f"🔢 Rows exported: {len(data)}")

if MINIFY_JSON:
    print("📦 JSON is compressed (minified)")
else:
    print("📄 JSON is readable (formatted)")


# ============================================================
# 📌 PREREQUISITES (Do this only once)
# ============================================================

# 1. Install Python:
#    https://www.python.org/

# 2. Install required libraries INTO THE SAME PYTHON VS CODE USES:
#    python -m pip install pandas openpyxl xlrd
#
#    openpyxl → for .xlsx files
#    xlrd     → for .xls files (old Excel format)

# 3. In VS Code, check the bottom-right corner shows the same
#    Python version you installed the libraries into.
#    To change it: Ctrl+Shift+P → "Python: Select Interpreter"


# ============================================================
# 📌 HOW TO USE (Simple Steps)
# ============================================================

# 1. Put your Excel file anywhere on your computer

# 2. Copy full file path and update EXCEL_FILE
#    Example:
#    r"C:\Users\YourName\Desktop\data.xlsx"

# 3. Set EXCEL_SHEET_NAME (must match Excel exactly)

# 4. Set JSON_ROOT_KEY (your desired output structure)

# 5. Set OUTPUT_JSON path

# 6. Run the script:
#    python excel-to-json-minified_converter.py

# 7. JSON file will be created at the given location


# ============================================================
# 💡 IMPORTANT NOTES
# ============================================================

# ✔ Empty Excel cells → "" in JSON
# ✔ Dates → converted to readable text
# ✔ Fully empty rows → automatically removed

# ✔ Example Output:
# {
#   "productDirectory": [
#       {"Product": "Item1", "Price": 100},
#       {"Product": "Item2", "Price": ""}
#   ]
# }

# ✔ Use r"..." for Windows paths to avoid errors
# ✔ Sheet name is case-sensitive
# ✔ Output folder must already exist
# ✔ Close the Excel file before running the script
# ============================================================