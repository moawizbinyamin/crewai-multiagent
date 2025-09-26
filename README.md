# CrewAI Project with Gemini API

A simple CrewAI-based project that demonstrates multi-agent collaboration using Google's Gemini API for content creation and research tasks.

## 🚀 Features

- **Multi-Agent Workflow**: Research → Writing → Editing pipeline
- **Gemini API Integration**: Uses Google's Gemini Pro model for AI capabilities
- **Modular Design**: Separate files for agents, tasks, and configuration
- **Environment Management**: Secure API key handling with .env files
- **Comprehensive Error Handling**: Robust error handling with retry logic and user-friendly messages
- **Input Validation**: Data sanitization and validation for all user inputs
- **Configurable Parameters**: All hardcoded values replaced with environment variables
- **Logging System**: Detailed logging for debugging and monitoring
- **Testing Framework**: Unit tests for core functionality and error handling
- **File Management**: Safe file operations with error handling and sanitization

## 📋 Prerequisites

- Python 3.8 or higher
- Google Gemini API key
- Git (optional)

## 🛠️ Installation

### 1. Clone or Download the Project
```bash
git clone <your-repo-url>
cd crewAi
```

### 2. Create Virtual Environment
```bash
python -m venv crewai_env
```

### 3. Activate Virtual Environment

**Windows:**
```bash
crewai_env\Scripts\activate
```

**macOS/Linux:**
```bash
source crewai_env/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Set Up Environment Variables

Create a `.env` file in the project root (copy from `env_example.txt`):
```env
# Required
GEMINI_API_KEY=your_gemini_api_key_here

# Optional: Gemini Model Configuration
GEMINI_MODEL=gemini-pro
GEMINI_TEMPERATURE=0.7
GEMINI_MAX_TOKENS=2048

# Optional: CrewAI Configuration
CREW_VERBOSE=true
CREW_MEMORY=true
CREW_MAX_RPM=10
CREW_MAX_EXECUTION_TIME=300

# Optional: Output Configuration
SAVE_OUTPUT_TO_FILE=true
OUTPUT_DIRECTORY=outputs
INCLUDE_TIMESTAMP=true
```

**To get a Gemini API key:**
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Create a new API key
4. Copy the key and paste it in your `.env` file

## 🎯 Usage

### Run the Main Application
```bash
python main.py
```

The application will:
1. Prompt you to enter a research topic (with validation and error handling)
2. Create a crew of AI agents (Researcher, Writer, Editor)
3. Execute a sequential workflow to research, write, and edit content
4. Save the final result to a text file with timestamp
5. Provide detailed logging and error messages

### Run Tests
```bash
python test_crewai.py
```

This will run comprehensive tests covering:
- Input validation
- Error handling
- File management
- Configuration management
- Integration tests

### Example Workflow
```
Enter a topic to research and write about: Artificial Intelligence in Healthcare

🚀 Starting CrewAI workflow for topic: 'Artificial Intelligence in Healthcare'
==================================================
📋 Creating tasks...
👥 Setting up the crew...
⚡ Starting the workflow...
This may take a few minutes...

[Agent interactions and processing...]

✅ Workflow completed successfully!
💾 Result saved to: output_artificial_intelligence_in_healthcare.txt
```

## 📁 Project Structure

```
crewAi/
├── main.py              # Main application entry point
├── config.py            # Configuration and environment setup
├── agents.py            # AI agent definitions
├── tasks.py             # Task definitions for the workflow
├── utils.py             # Utility functions (validation, error handling, file management)
├── test_crewai.py       # Testing framework
├── requirements.txt     # Python dependencies
├── README.md           # This file
├── env_example.txt     # Environment variables template
├── .env                # Environment variables (create this)
├── crewai.log          # Application logs (created at runtime)
├── outputs/            # Output directory (created at runtime)
└── crewai_env/         # Virtual environment directory
```

## 🤖 Agents Overview

### 1. Research Analyst
- **Role**: Senior Research Analyst
- **Goal**: Conduct thorough research on given topics
- **Skills**: Information gathering, data synthesis, insight generation

### 2. Content Writer
- **Role**: Content Writer
- **Goal**: Create engaging, well-structured content
- **Skills**: Narrative creation, content structuring, audience engagement

### 3. Editor
- **Role**: Editor
- **Goal**: Review and refine content for quality and clarity
- **Skills**: Proofreading, fact-checking, style optimization

## ⚙️ Configuration

### Crew Configuration
The crew is configured with the following settings (configurable via environment variables):
- **Verbose**: True (shows detailed agent interactions)
- **Memory**: True (agents remember previous interactions)
- **Max RPM**: 10 (rate limiting)
- **Max Execution Time**: 300 seconds

### Gemini Model Settings
- **Model**: gemini-pro (configurable)
- **Temperature**: 0.7 (balanced creativity and consistency)
- **Max Tokens**: 2048

### Error Handling & Validation
- **Input Validation**: All user inputs are validated and sanitized
- **API Error Handling**: Comprehensive error handling with retry logic
- **File Operations**: Safe file operations with error handling
- **Logging**: Detailed logging to `crewai.log` file

## 🔧 Customization

### Adding New Agents
1. Define the agent in `agents.py`
2. Create corresponding tasks in `tasks.py`
3. Update the crew in `main.py`

### Modifying Workflow
Edit the task sequence in `main.py` to change the workflow order or add new steps.

### Changing AI Model
Update the `get_gemini_llm()` function in `agents.py` to use different Gemini models or parameters.

## 🐛 Troubleshooting

### Common Issues

1. **API Key Error**
   ```
   ValueError: GEMINI_API_KEY not found in environment variables
   ```
   **Solution**: Ensure your `.env` file exists and contains a valid API key.

2. **Import Errors**
   ```
   ModuleNotFoundError: No module named 'langchain_google_genai'
   ```
   **Solution**: Install the missing dependency:
   ```bash
   pip install langchain-google-genai
   ```

3. **Rate Limiting**
   ```
   Rate limit exceeded
   ```
   **Solution**: Reduce the `CREW_MAX_RPM` value in your `.env` file or wait before retrying.

4. **Input Validation Errors**
   ```
   ValidationError: Topic must be at least 3 characters long
   ```
   **Solution**: Provide a valid topic with at least 3 characters.

5. **File Permission Errors**
   ```
   PermissionError: [Errno 13] Permission denied
   ```
   **Solution**: Check file permissions and ensure the output directory is writable.

6. **Network/Connection Errors**
   ```
   ConnectionError: Failed to establish connection
   ```
   **Solution**: Check your internet connection and API key validity.

### Getting Help

- Check the [CrewAI Documentation](https://docs.crewai.com/)
- Review [Google AI Studio Documentation](https://ai.google.dev/docs)
- Ensure all dependencies are properly installed
- Check the `crewai.log` file for detailed error information
- Run the test suite to verify your setup: `python test_crewai.py`

## 📝 License

This project is for educational and demonstration purposes. Please ensure you comply with Google's API terms of service when using the Gemini API.

## 🤝 Contributing

Feel free to fork this project and submit pull requests for improvements or additional features.

## 📞 Support

If you encounter any issues or have questions, please create an issue in the project repository.
