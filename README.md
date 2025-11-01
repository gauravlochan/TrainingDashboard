# Training Status Dashboard

A Streamlit web application to track team training completion status across multiple Smart Manufacturing Learning Series courses.

## Features

- **🔒 Password Protection**: Secure authentication required before access
- **📁 File Upload Interface**: Upload your Excel files directly through the web interface
- **📊 Interactive Dashboard**: View training completion status for all specialists
- **🔍 Smart Filtering**: Filter by region, specialist name, and completion status
- **🎨 Visual Indicators**: Color-coded status (Completed, In Progress, Not Found)
- **📈 Analytics**: Statistics and charts for training completion rates
- **🌍 Regional Breakdown**: See completion rates by region
- **📥 Export**: Download consolidated Excel reports
- **🔐 Privacy-First**: All data processed in-memory only, nothing saved to disk

## Local Development

1. Clone this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. **(Optional) Set up password protection**:
   - Create a `.streamlit` folder in the project root
   - Create a file `.streamlit/secrets.toml`
   - Add your password: `password = "YourSecurePassword"`
   - See `secrets.toml.example` for reference
   - If you skip this, the default password is `admin123` for testing

4. Run the Streamlit app:
```bash
streamlit run app.py
```

5. Upload your files through the web interface:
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

3. **Configure Password Protection** (IMPORTANT for security):
   - Once deployed, click on your app settings (⚙️)
   - Go to "Secrets" in the left sidebar
   - Add the following:
     ```toml
     password = "YourSecurePasswordHere"
     ```
   - Click "Save"
   - **Share this password only with authorized team members**

4. **Use the app**:
   - Once deployed, visit your app URL
   - Login with your password
   - Upload your Specialists List and Training files
   - The dashboard will process and display the results
   - Share the URL and password with your team (separately for security!)

## Files Structure

- `app.py` - Main Streamlit web application with file upload interface
- `process_training_data.py` - Standalone script for local processing (optional)
- `requirements.txt` - Python dependencies
- `.gitignore` - Excludes Excel files from git

## Data Files Format

The app expects:
- **Specialists List**: Excel file with regions in column A and specialist names in column B
- **Training Files**: Smart Manufacturing Learning Series Excel files with completion status in column V

## Security & Privacy

### Password Protection
- The app requires password authentication before access
- Password is stored securely using Streamlit secrets (never in code)
- Passwords are hashed using SHA-256 before comparison
- Default password for local testing: `admin123` (change for production!)

### Data Handling
- **Excel files are NOT stored** in the repository or on disk
- **In-memory processing only**: Files are processed in RAM and never written to disk
- **Session-based**: Data is stored in the user's session state only
- **Not shared**: Each user's data is isolated from other users
- **Temporary**: All data is cleared when the browser session ends
- **No database**: No persistent storage of any kind

### Best Practices
1. **Use a strong password** and share it securely with your team
2. **Don't share the password publicly** or in emails - use secure channels
3. **Change the password** if you suspect it's been compromised
4. **Keep the Streamlit Cloud URL private** - only share with authorized users
5. For highly sensitive data, consider **self-hosting** on your company's infrastructure

### What Gets Committed to Git
- ✅ Application code (app.py)
- ✅ Requirements and documentation
- ✅ Secrets template (secrets.toml.example)
- ❌ Excel files (excluded via .gitignore)
- ❌ Actual passwords (excluded via .gitignore)
- ❌ Processed data (never saved to disk)
