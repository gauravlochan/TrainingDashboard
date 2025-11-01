import streamlit as st
import pandas as pd
import io
import hashlib

# Page config
st.set_page_config(
    page_title="Training Status Dashboard",
    page_icon="📊",
    layout="wide"
)

# Authentication function
def check_password():
    """Returns `True` if the user had the correct password."""

    def password_entered():
        """Checks whether a password entered by the user is correct."""
        # Hash the entered password
        entered_password = st.session_state["password"]
        entered_hash = hashlib.sha256(entered_password.encode()).hexdigest()

        # Get stored password from secrets
        try:
            stored_password = st.secrets["password"]
            stored_hash = hashlib.sha256(stored_password.encode()).hexdigest()

            if entered_hash == stored_hash:
                st.session_state["password_correct"] = True
                del st.session_state["password"]  # Don't store password
            else:
                st.session_state["password_correct"] = False
        except Exception as e:
            # Fallback for local development without secrets
            if entered_password == "admin123":  # Default password for local testing
                st.session_state["password_correct"] = True
                del st.session_state["password"]
                st.warning("Using default password. Please set up secrets for production!")
            else:
                st.session_state["password_correct"] = False

    # Return True if password is validated
    if st.session_state.get("password_correct", False):
        return True

    # Show login form
    st.title("🔒 Login Required")
    st.markdown("Please enter the password to access the Training Status Dashboard")

    st.text_input(
        "Password",
        type="password",
        on_change=password_entered,
        key="password"
    )

    if "password_correct" in st.session_state and not st.session_state["password_correct"]:
        st.error("😕 Password incorrect")

    st.info("**For local testing:** Default password is `admin123`\n\n**For production:** Configure password in Streamlit secrets")

    return False

# Check authentication before showing the app
if not check_password():
    st.stop()  # Don't continue if not authenticated

# Add logout button in sidebar
with st.sidebar:
    st.markdown("---")
    if st.button("🚪 Logout"):
        st.session_state["password_correct"] = False
        st.rerun()

# Title
st.title("📊 Team Training Status Dashboard")
st.markdown("Track team training completion status across multiple Smart Manufacturing Learning Series courses")
st.markdown("---")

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

def process_training_data(specialists_file, training_files):
    """Process uploaded files and generate training status report"""

    # Read the Specialists List
    df_specialists_raw = pd.read_excel(specialists_file, header=None, engine='openpyxl')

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

    # Process each training file
    for training_file in training_files:
        # Extract training name from filename
        training_name = training_file.name.replace(' Smart Manufacturing Learning Series.xlsx', '')
        training_name = training_name.replace('.xlsx', '')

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
            df_output[training_name] = 'Not Found'
            continue

        # Read the data sheet
        df_training = pd.read_excel(training_file, sheet_name=data_sheet, header=None, engine='openpyxl')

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

    return df_output

# Initialize session state
if 'df_processed' not in st.session_state:
    st.session_state.df_processed = None

# File upload section
with st.expander("📁 Upload Training Data", expanded=st.session_state.df_processed is None):
    st.write("Upload your Specialists List and Training Excel files to generate the dashboard")

    col1, col2 = st.columns(2)

    with col1:
        specialists_file = st.file_uploader(
            "Specialists List (Excel)",
            type=['xlsx'],
            help="Upload the Excel file containing your specialists list"
        )

    with col2:
        training_files = st.file_uploader(
            "Training Files (Excel)",
            type=['xlsx'],
            accept_multiple_files=True,
            help="Upload all Smart Manufacturing Learning Series Excel files"
        )

    if specialists_file and training_files:
        if st.button("🔄 Process Files", type="primary"):
            with st.spinner("Processing files..."):
                try:
                    df = process_training_data(specialists_file, training_files)
                    st.session_state.df_processed = df
                    st.success(f"✅ Successfully processed {len(training_files)} training files and {len(df)} specialists!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error processing files: {str(e)}")

# Display dashboard if data is processed
if st.session_state.df_processed is not None:
    df = st.session_state.df_processed

    # Sidebar filters
    st.sidebar.header("🔍 Filters")

    # Region filter
    regions = ['All'] + sorted(df['Region'].unique().tolist())
    selected_region = st.sidebar.selectbox("Select Region", regions)

    # Get training columns
    training_columns = [col for col in df.columns if col not in ['Region', 'Specialist']]

    # Apply filters
    filtered_df = df.copy()
    if selected_region != 'All':
        filtered_df = filtered_df[filtered_df['Region'] == selected_region]

    # Search box
    search = st.sidebar.text_input("🔎 Search Specialist Name")
    if search:
        filtered_df = filtered_df[filtered_df['Specialist'].str.contains(search, case=False, na=False)]

    # Show completion filter
    completion_filter = st.sidebar.selectbox(
        "Show specialists with",
        ["All", "All Completed", "Any In Progress", "Any Not Found"]
    )

    if completion_filter == "All Completed":
        mask = filtered_df[training_columns].apply(lambda row: all(row == 'Completed'), axis=1)
        filtered_df = filtered_df[mask]
    elif completion_filter == "Any In Progress":
        mask = filtered_df[training_columns].apply(lambda row: any(row == 'In Progress'), axis=1)
        filtered_df = filtered_df[mask]
    elif completion_filter == "Any Not Found":
        mask = filtered_df[training_columns].apply(lambda row: any(row == 'Not Found'), axis=1)
        filtered_df = filtered_df[mask]

    # Add reset button
    if st.sidebar.button("🔄 Upload New Files"):
        st.session_state.df_processed = None
        st.rerun()

    # Stats at the top
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Specialists", len(df))

    with col2:
        all_completed = df[training_columns].apply(lambda row: all(row == 'Completed'), axis=1).sum()
        st.metric("All Trainings Completed", all_completed)

    with col3:
        any_in_progress = df[training_columns].apply(lambda row: any(row == 'In Progress'), axis=1).sum()
        st.metric("Any Training In Progress", any_in_progress)

    with col4:
        st.metric("Total Trainings", len(training_columns))

    st.markdown("---")

    # Display filtered data
    st.subheader(f"Training Status ({len(filtered_df)} specialists)")

    # Style the dataframe
    def color_status(val):
        if val == 'Completed':
            return 'background-color: #d4edda; color: #155724'
        elif val == 'In Progress':
            return 'background-color: #fff3cd; color: #856404'
        elif val == 'Not Found' or val == 'Not Started':
            return 'background-color: #f8d7da; color: #721c24'
        return ''

    # Apply styling only to training columns
    styled_df = filtered_df.style.applymap(color_status, subset=training_columns)

    st.dataframe(styled_df, use_container_width=True, height=600)

    # Download button
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Training Status')

    st.download_button(
        label="📥 Download Full Report as Excel",
        data=output.getvalue(),
        file_name="Specialists_Training_Status.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    st.markdown("---")

    # Training completion statistics
    st.subheader("📈 Training Completion Statistics")

    # Calculate completion stats per training
    stats_data = []
    for training in training_columns:
        completed = (df[training] == 'Completed').sum()
        in_progress = (df[training] == 'In Progress').sum()
        not_found = (df[training] == 'Not Found').sum()
        total = len(df)
        completion_rate = (completed / total) * 100

        stats_data.append({
            'Training': training,
            'Completed': completed,
            'In Progress': in_progress,
            'Not Found': not_found,
            'Completion Rate': f"{completion_rate:.1f}%"
        })

    stats_df = pd.DataFrame(stats_data)
    st.dataframe(stats_df, use_container_width=True)

    # Bar chart for completion rates
    st.bar_chart(data=stats_df.set_index('Training')['Completed'])

    # Region breakdown
    st.markdown("---")
    st.subheader("🌍 Regional Breakdown")

    region_stats = []
    for region in df['Region'].unique():
        region_df = df[df['Region'] == region]
        total = len(region_df)
        all_completed = region_df[training_columns].apply(lambda row: all(row == 'Completed'), axis=1).sum()

        region_stats.append({
            'Region': region,
            'Specialists': total,
            'All Trainings Completed': all_completed,
            'Completion Rate': f"{(all_completed/total)*100:.1f}%" if total > 0 else "0%"
        })

    region_df_display = pd.DataFrame(region_stats)
    st.dataframe(region_df_display, use_container_width=True)

else:
    # Show instructions when no data is loaded
    st.info("👆 Please upload your files using the section above to get started")

    st.markdown("""
    ### How to use this dashboard:

    1. **Upload Specialists List**: Upload the Excel file containing your team members organized by region
    2. **Upload Training Files**: Upload all Smart Manufacturing Learning Series Excel files
    3. **Click Process Files**: The dashboard will automatically match specialists with their training status
    4. **Explore**: Use filters to view different regions, search for specific people, and analyze completion rates
    5. **Export**: Download the consolidated report as an Excel file

    The dashboard will show:
    - Completion status for each specialist across all trainings
    - Statistics and visualizations of training completion rates
    - Regional breakdown of training progress
    """)

# Footer
st.markdown("---")
st.caption("Training Status Dashboard - Rexel Processing")
