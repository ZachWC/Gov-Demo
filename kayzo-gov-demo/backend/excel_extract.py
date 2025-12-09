from openpyxl import load_workbook
from io import BytesIO
from typing import Optional


def extract_text_from_excel(file_content: bytes) -> Optional[str]:
    """
    Extract text from an Excel file (.xlsx or .xls).
    Returns None if extraction fails.
    """
    try:
        excel_file = BytesIO(file_content)
        workbook = load_workbook(excel_file, data_only=True)
        
        text_parts = []
        
        # Iterate through all sheets
        for sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            sheet_text = []
            
            # Add sheet name as header
            sheet_text.append(f"Sheet: {sheet_name}")
            sheet_text.append("=" * 50)
            
            # Iterate through all rows
            for row in sheet.iter_rows(values_only=True):
                row_values = []
                for cell_value in row:
                    if cell_value is not None:
                        # Convert cell value to string
                        cell_str = str(cell_value).strip()
                        if cell_str:
                            row_values.append(cell_str)
                
                # Only add non-empty rows
                if row_values:
                    sheet_text.append(" | ".join(row_values))
            
            # Only add sheets with content
            if len(sheet_text) > 2:  # More than just the header
                text_parts.append("\n".join(sheet_text))
        
        if not text_parts:
            return None
        
        extracted_text = "\n\n".join(text_parts)
        return extracted_text.strip() if extracted_text.strip() else None
        
    except Exception as e:
        # If Excel reading fails, return None
        return None

