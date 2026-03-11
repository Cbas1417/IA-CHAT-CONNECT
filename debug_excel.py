import pandas as pd
import os

file_path = "DB lecciones.xlsx"
output_file = "debug_results.txt"

with open(output_file, "w", encoding="utf-8") as f:
    if not os.path.exists(file_path):
        f.write(f"Error: {file_path} not found\n")
    else:
        try:
            xl = pd.ExcelFile(file_path)
            f.write(f"Sheets found: {xl.sheet_names}\n")
            
            for sheet in xl.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet)
                non_empty_rows = df.dropna(how='all')
                f.write(f"--- Sheet: {sheet} ---\n")
                f.write(f"Total rows: {len(df)}\n")
                f.write(f"Non-empty rows: {len(non_empty_rows)}\n")
                f.write(f"Columns: {df.columns.tolist()}\n")
                
                likely_cols = [c for c in df.columns if 'Título' in str(c) or 'Lección' in str(c)]
                if likely_cols:
                    f.write(f"Titles sample: {df[likely_cols[0]].head(25).tolist()}\n")
            
        except Exception as e:
            f.write(f"Error reading file: {e}\n")

print("Debug results written to debug_results.txt")
