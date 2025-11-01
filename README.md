# Training Status Dashboard

A Streamlit web application to track team training completion status across multiple Smart Manufacturing Learning Series courses.

## Features

- **File Upload Interface**: Upload your Excel files directly through the web interface
- **Interactive Dashboard**: View training completion status for all specialists
- **Smart Filtering**: Filter by region, specialist name, and completion status
- **Visual Indicators**: Color-coded status (Completed, In Progress, Not Found)
- **Analytics**: Statistics and charts for training completion rates
- **Regional Breakdown**: See completion rates by region
- **Export**: Download consolidated Excel reports

## Local Development

1. Clone this repository
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the Streamlit app:
```bash
streamlit run app.py
```

4. Upload your files through the web interface:
   - Specialists List Excel file
   - All Smart Manufacturing Learning Series Excel files

## Deployment to Streamlit Community Cloud

### Prerequisites
- A GitHub account
- Your Excel files ready to upload

### Steps

1. **Push this code to GitHub**:
   ```bash
   # If you haven't already initialized git
   git init
   git add .
   git commit -m "Initial commit"

   # Create a new repository on GitHub, then:
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   git branch -M main
   git push -u origin main
   ```

2. **Deploy to Streamlit Community Cloud**:
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Click "New app"
   - Select your GitHub repository
   - Set the main file path to `app.py`
   - Click "Deploy"

3. **Use the app**:
   - Once deployed, visit your app URL
   - Upload your Specialists List and Training files
   - The dashboard will process and display the results
   - Share the URL with your team!

## Files Structure

- `app.py` - Main Streamlit web application with file upload interface
- `process_training_data.py` - Standalone script for local processing (optional)
- `requirements.txt` - Python dependencies
- `.gitignore` - Excludes Excel files from git

## Data Files Format

The app expects:
- **Specialists List**: Excel file with regions in column A and specialist names in column B
- **Training Files**: Smart Manufacturing Learning Series Excel files with completion status in column V

## Privacy Note

Excel files are NOT stored in the repository. Users upload files through the web interface, and data is processed in memory only.
