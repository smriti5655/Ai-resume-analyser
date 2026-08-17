# ResumeIQ - AI Resume Analyzer

An AI-powered resume analysis tool that reviews resumes, provides detailed feedback, and sends comprehensive reports via email.

## Features

- **PDF Resume Upload**: Upload resumes in PDF format with automatic text extraction
- **Role-Based Evaluation**: Select from predefined job roles or specify custom roles for targeted analysis
- **AI-Powered Analysis**: Uses OpenAI GPT to analyze resumes and provide:
  - Resume score (out of 100)
  - Key strengths
  - Missing skills or sections
  - Improvement suggestions
  - ATS-friendly feedback
- **Email Reports**: Automatically sends detailed analysis reports via Gmail
- **Modern UI**: Beautiful, responsive interface with loading states and progress indicators

## Tech Stack

- **Backend**: Flask (Python)
- **AI**: OpenAI GPT-3.5-turbo
- **PDF Processing**: PyPDF2
- **Email**: SMTP (Gmail)
- **Frontend**: HTML, CSS (TailwindCSS), JavaScript
- **File Upload**: FormData API

## Prerequisites

- Python 3.8 or higher
- OpenAI API Key
- Gmail account with App Password
- pip (Python package manager)

## Setup Instructions

### 1. Clone or Download the Project

Navigate to the project directory:
```bash
cd "c:/Users/smrit/Desktop/smriti/project 1"
```

### 2. Create Virtual Environment (Recommended)

```bash
python -m venv venv
```

Activate the virtual environment:

**Windows:**
```bash
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

1. Copy the example environment file:
```bash
copy .env.example .env
```

2. Edit the `.env` file and add your credentials:
```
OPENAI_API_KEY=your_openai_api_key_here
GMAIL_APP_PASSWORD=your_gmail_app_password_here
SENDER_EMAIL=your_gmail_address_here
```

### 5. Get Your API Keys

#### OpenAI API Key:
1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key and add it to `.env`

#### Gmail App Password:
1. Go to your Google Account settings
2. Enable 2-Step Verification if not already enabled
3. Go to Security → App Passwords
4. Generate a new app password for "Mail"
5. Copy the 16-character password and add it to `.env`

## Running the Application

Start the Flask server:
```bash
python app.py
```

The application will be available at: `http://localhost:5000`

## Usage

1. **Upload Resume**: Drag and drop or click to upload a PDF resume
2. **Select Role**: Choose a job role from the dropdown (optional)
   - Backend Developer
   - Frontend Developer
   - HR / Human Resources
   - Other (specify custom role)
3. **Enter Email**: Provide your email address to receive the detailed report
4. **Analyze**: Click "Analyze My Resume" to start the analysis
5. **View Results**: See your score and detailed analysis instantly
6. **Check Email**: Receive a comprehensive report in your inbox

## Project Structure

```
project 1/
├── app.py                 # Flask backend with API endpoints
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── .env                  # Your actual environment variables (not in git)
├── templates/
│   └── index.html        # Frontend UI
└── README.md             # This file
```

## API Endpoints

### POST /api/v1/resume/analyze
Analyze an uploaded PDF resume and return structured JSON.

**Request:** `multipart/form-data`
- `resume` (file, required): PDF file
- `job_role` (string, optional): Target role
- `custom_role` (string, optional): Used when `job_role` is `Other`
- `email` (string, optional): Email for report delivery

**Response:**
```json
{
  "success": true,
  "role": "Backend Developer",
  "score": 85,
  "breakdown": {
    "content_quality": 82,
    "role_fit": 88,
    "ats_compatibility": 80,
    "structure": 90
  },
  "summary": "Brief overview...",
  "strengths": ["..."],
  "weaknesses": ["..."],
  "missing_skills": ["..."],
  "missing_sections": ["..."],
  "suggestions": ["..."],
  "ats_feedback": ["..."],
  "recommendation": "Final recommendation...",
  "analysis": "Full formatted report text",
  "meta": { "analyzer": "openai", "model": "gpt-4o-mini" },
  "email_sent": false,
  "message": "Analysis complete."
}
```

### POST /api/v1/resume/analyze/text
Analyze plain resume text (for API integrations).

**Request:** `application/json`
```json
{
  "resume_text": "Jane Doe\nExperience...",
  "job_role": "Backend Developer",
  "custom_role": "",
  "email": "user@example.com"
}
```

### POST /api/analyze
Legacy endpoint (same behavior as v1 PDF analyze).

### GET /api/health
Health check endpoint.

## Features in Detail

### Resume Analysis
The AI evaluates resumes based on:
- Content quality and completeness
- Relevance to selected job role
- Structure and formatting
- Keyword optimization
- ATS compatibility
- Industry best practices

### Email Reports
Generated reports include:
- Overall resume score
- Role-specific feedback
- Strengths and weaknesses
- Actionable improvement tips
- Final recommendations

### User Experience
- Drag-and-drop file upload
- Real-time loading indicators
- Animated score display
- Responsive design for all devices
- Downloadable text reports

## Troubleshooting

### PDF Upload Issues
- Ensure the file is a valid PDF
- Check file size (should be < 10MB)
- Verify the PDF contains extractable text

### Email Not Sending
- Verify Gmail App Password is correct
- Check if 2-Step Verification is enabled
- Ensure SMTP ports are not blocked
- Check spam folder

### API Errors
- Verify OpenAI API key is valid
- Check API quota/billing status
- Ensure internet connection is stable
- If OpenAI fails (missing key, quota, or network), the app automatically uses a built-in local analyzer so uploads still work

## Security Notes

- Never commit `.env` file to version control
- Use environment variables for sensitive data
- Gmail App Passwords are more secure than regular passwords
- Resume data is processed and not stored permanently

## Target Users

- Students preparing for job applications
- Job seekers looking to improve their resumes
- Freshers entering the job market
- Developers preparing for technical interviews
- HR professionals evaluating resume standards

## Future Enhancements

- Support for multiple file formats (DOCX, TXT)
- Resume comparison with job descriptions
- Integration with LinkedIn
- Historical resume tracking
- Multi-language support
- Resume templates and suggestions

## License

This project is open source and available for educational purposes.

## Support

For issues or questions, please check the troubleshooting section or review the code comments.

---

**Built with ❤️ using Flask, OpenAI, and modern web technologies**
