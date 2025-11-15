# LangChain Movie Recommender & Quiz App

This project contains AI-powered applications built with LangChain and AWS Bedrock:
- **Movie Recommender**: Get personalized movie recommendations using AWS Bedrock
- **Christmas Quiz**: Interactive quiz app with multiple categories including Data Alliance knowledge base

## Prerequisites

- Python 3.9 or higher
- AWS Account with Bedrock access
- AWS credentials (Access Key ID, Secret Access Key, Session Token)

## Setup Instructions

### 1. Create Virtual Environment

Create and activate a virtual environment:

```bash
# Create virtual environment
python3 -m venv .venv

# Activate virtual environment
# On macOS/Linux:
source .venv/bin/activate

# On Windows:
.venv\Scripts\activate
```

### 2. Install Dependencies

Install all required packages from `requirements.txt`:

```bash
pip install -r requirements.txt
```

This will install:
- `langchain-aws` - LangChain integration with AWS Bedrock
- `boto3` - AWS SDK for Python
- `streamlit` - Web app framework
- `python-pptx` - PowerPoint file reading
- `Pillow` - Image processing

### 3. Configure AWS Credentials

Create or edit `config.py` in the project root with your AWS credentials:

```python
AWS_ACCESS_KEY_ID="your-access-key-id-here"
AWS_SECRET_ACCESS_KEY="your-secret-access-key-here"
AWS_SESSION_TOKEN="your-session-token-here"
```

**Important Notes:**
- ⚠️ **Never commit `config.py` to version control** - it's already in `.gitignore`
- 🔒 Keep your credentials secure and private
- 📝 Replace the placeholder values with your actual AWS credentials
- 🔄 If using temporary credentials, update the session token when it expires

**How to get AWS credentials:**
1. Log in to AWS Console
2. Go to IAM → Users → Your User → Security Credentials
3. Create Access Key or use existing credentials
4. For session tokens (if using temporary credentials), use AWS CLI:
   ```bash
   aws sts get-session-token
   ```

### 4. Verify Setup

Test that everything is installed correctly:

```bash
python -c "import streamlit; import langchain_aws; print('Setup successful!')"
```

## Running the Applications

### Movie Recommender

Run the movie recommender app:

```bash
streamlit run movie_recommender.py
```

The app will open in your browser at `http://localhost:8501`

**Features:**
- Select movie genres
- Get AI-generated recommendations
- Click movies to see detailed reviews

### Christmas Quiz App

Run the quiz app:

```bash
streamlit run christmas_quiz.py
```

**Features:**
- Multiple quiz categories (Christmas, Sports, Movies, Data Alliance, etc.)
- Difficulty levels (Easy, Medium, Hard)
- Image-based questions (upload images for AI-generated questions)
- Data Alliance category uses PowerPoint slides as knowledge base

**Data Alliance Category:**
- Automatically loads all PowerPoint files from `Data Alliance AHM/` directory
- Generates questions based on content from all meetings
- Questions can span multiple meetings and topics

## Project Structure

```
Langchain_MovieRecommender/
├── .venv/                    # Virtual environment (gitignored)
├── .gitignore               # Git ignore file
├── config.py                # AWS credentials (gitignored)
├── requirements.txt         # Python dependencies
├── README.md               # This file
├── movie_recommender.py     # Movie recommendation app
├── christmas_quiz.py        # Quiz app
└── Data Alliance AHM/       # PowerPoint files (gitignored)
    ├── Jan 2025 - Data Org - Knowledge Sharing and Q&A.pptx
    ├── Feb 2025 - Data Org - Knowledge Sharing and Q&A.pptx
    └── ... (other monthly presentations)
```

## Troubleshooting

### Common Issues

**1. ModuleNotFoundError**
```bash
# Make sure virtual environment is activated
source .venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

**2. AWS Credentials Error**
- Verify `config.py` exists and contains valid credentials
- Check that AWS credentials have Bedrock access permissions
- Ensure session token hasn't expired (if using temporary credentials)

**3. Streamlit Port Already in Use**
```bash
# Kill existing Streamlit process
pkill -f streamlit

# Or run on a different port
streamlit run christmas_quiz.py --server.port 8502
```

**4. PowerPoint Files Not Loading**
- Ensure `Data Alliance AHM/` directory exists
- Check that `.pptx` files are in the directory
- Verify `python-pptx` is installed: `pip install python-pptx`

**5. Bedrock Model Not Available**
- Check that the model ID is available in your AWS region (`eu-west-1`)
- Verify your AWS account has access to Bedrock
- Try a different model ID if needed

## AWS Bedrock Configuration

The apps use AWS Bedrock with Claude models:
- **Model**: `anthropic.claude-3-sonnet-20240229-v1:0`
- **Region**: `eu-west-1`
- **Vision Model** (for image questions): `anthropic.claude-3-5-sonnet-20240620-v1:0`

To change the model or region, edit the `initialize_llm()` function in the respective Python files.

## Security Best Practices

1. ✅ **Never commit credentials** - `config.py` is in `.gitignore`
2. ✅ **Use environment variables** for production (optional)
3. ✅ **Rotate credentials** regularly
4. ✅ **Use IAM roles** when running on AWS infrastructure
5. ✅ **Limit Bedrock permissions** to only what's needed

## Additional Resources

- [LangChain AWS Documentation](https://python.langchain.com/docs/integrations/platforms/aws)
- [AWS Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [Streamlit Documentation](https://docs.streamlit.io/)

## License

This project is for personal/educational use.

