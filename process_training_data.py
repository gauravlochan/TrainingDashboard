import pandas as pd
import os
from pathlib import Path

# Read the Specialists List
specialists_file = 'excels/Specialists List 2025-08-11.xlsx'
df_specialists_raw = pd.read_excel(specialists_file, header=None)

# Extract specialist names (column 1, skip NaN and header rows)
specialists = []
regions = []
current_region = None

for idx, row in df_specialists_raw.iterrows():
    if idx < 2:  # Skip first 2 rows (header and blank)
        continue

    region_col = row[0]
    name_col = row[1]

    # If column 0 has a value, it's a region name
    if pd.notna(region_col) and region_col != 'Sepcialists':
        current_region = region_col

    # If column 1 has a name, add it
    if pd.notna(name_col):
        specialists.append(name_col)
        regions.append(current_region)

# Create the output dataframe
df_output = pd.DataFrame({
    'Region': regions,
    'Specialist': specialists
})

print(f"Found {len(specialists)} specialists:")
print(df_output)
print("\n" + "="*80 + "\n")

# Get all Smart Manufacturing Learning Series files (skip temp files)
excel_dir = Path('excels')
training_files = [
    f for f in excel_dir.glob('*Smart Manufacturing Learning Series.xlsx')
    if not f.name.startswith('~$')  # Skip temporary Excel lock files
]

print(f"Found {len(training_files)} training files:")
for f in training_files:
    print(f"  - {f.name}")
print("\n" + "="*80 + "\n")

# Function to normalize names for matching
def normalize_name(name):
    """Convert name to lowercase, remove extra spaces"""
    return str(name).lower().strip()

def reverse_name(name):
    """Convert 'Last, First' to 'First Last' or vice versa"""
    if ',' in name:
        parts = name.split(',')
        return f"{parts[1].strip()} {parts[0].strip()}"
    else:
        parts = name.split()
        if len(parts) >= 2:
            return f"{parts[-1]}, {' '.join(parts[:-1])}"
    return name

# Process each training file
for training_file in training_files:
    # Extract training name from filename
    training_name = training_file.stem.replace(' Smart Manufacturing Learning Series', '')
    print(f"Processing: {training_name}")

    # Read the Excel file
    xl = pd.ExcelFile(training_file, engine='openpyxl')

    # Find the sheet with actual data (has many rows and columns)
    data_sheet = None
    for sheet_name in xl.sheet_names:
        df_temp = pd.read_excel(training_file, sheet_name=sheet_name, header=None, engine='openpyxl')
        if df_temp.shape[0] > 5 and df_temp.shape[1] > 21:
            data_sheet = sheet_name
            break

    if data_sheet is None:
        print(f"  WARNING: Could not find data sheet in {training_file.name}")
        df_output[training_name] = 'Not Found'
        continue

    # Read the data sheet
    df_training = pd.read_excel(training_file, sheet_name=data_sheet, header=None, engine='openpyxl')

    # Column 0 has names in "Last, First" format
    # Column 21 (V) has completion status
    # Row 2 is the header

    # Create a dictionary of name -> status
    status_dict = {}
    for idx in range(3, len(df_training)):  # Start from row 3 (skip headers)
        if idx < len(df_training):
            name = df_training.iloc[idx, 0]  # Column A (index 0)
            status = df_training.iloc[idx, 21] if df_training.shape[1] > 21 else None  # Column V (index 21)

            if pd.notna(name):
                # Store both formats for easier matching
                status_dict[normalize_name(name)] = status
                reversed_name = reverse_name(str(name))
                status_dict[normalize_name(reversed_name)] = status

    print(f"  Found {len(status_dict)//2} people in training data")

    # Match each specialist to their status
    specialist_statuses = []
    for specialist in specialists:
        norm_specialist = normalize_name(specialist)
        reversed_specialist = normalize_name(reverse_name(specialist))

        # Try to find the specialist in the status dict
        status = status_dict.get(norm_specialist) or status_dict.get(reversed_specialist)

        if status is None or pd.isna(status):
            status = 'Not Found'

        specialist_statuses.append(status)

    # Add column to output
    df_output[training_name] = specialist_statuses

    # Show some stats
    completed = sum(1 for s in specialist_statuses if s == 'Completed')
    in_progress = sum(1 for s in specialist_statuses if s == 'In Progress')
    not_found = sum(1 for s in specialist_statuses if s == 'Not Found')

    print(f"  Specialists - Completed: {completed}, In Progress: {in_progress}, Not Found: {not_found}")
    print()

# Save the output
output_file = 'excels/Specialists_Training_Status.xlsx'
df_output.to_excel(output_file, index=False)

print("="*80)
print(f"\nOutput saved to: {output_file}")
print("\nPreview of results:")
print(df_output.to_string())
