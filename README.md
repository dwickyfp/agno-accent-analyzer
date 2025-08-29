# 🎤 Accent Analysis Tool

An AI-powered web application built with Streamlit that analyzes English accents from audio samples using advanced machine learning models. The tool provides detailed accent identification, confidence scoring, and comprehensive linguistic analysis.

## 🌟 Features

### Core Functionality

- **Real-time Accent Analysis**: Upload audio files and get instant accent identification
- **Multi-Agent AI System**: Utilizes specialized AI agents for different analysis tasks
- **Detailed Linguistic Analysis**: Comprehensive examination of vowel pronunciation, consonant patterns, intonation, and rhythm
- **Confidence Scoring**: 1-10 scale accuracy scoring with detailed justification
- **Audio Transcription**: Automatic speech-to-text conversion with high accuracy
- **Content Summarization**: Intelligent summarization of spoken content

### Supported Accents

- **British English** (including Received Pronunciation, regional variations)
- **American English** (including Southern, Northern, Western variations)
- **African English** (various regional patterns)
- **Other English variants** with contextual analysis

### Analysis Criteria

1. **Vowel Pronunciation Analysis**

   - 'a' sounds in words like 'bath/dance'
   - Regional vowel influences and patterns
   - Diphthong variations

2. **Consonant Pattern Recognition**

   - Rhotic vs non-rhotic patterns ('r' after vowels)
   - Unique consonant articulations
   - Regional consonant variations

3. **Intonation Pattern Detection**

   - Rising intonation in statements
   - Pitch variation analysis
   - Stress and emphasis patterns

4. **Rhythm and Stress Analysis**
   - Syllable stress patterns
   - Speech rhythm characteristics
   - Timing and pacing analysis

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- OpenAI API key
- Streamlit
- Required Python packages (see requirements.txt)

### Installation

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd agno-accent-analyzer
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables (optional)**

   ```bash
   export OPENAI_API_KEY="your-api-key-here"
   ```

4. **Run the application**

   ```bash
   streamlit run app.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:8501`

## 🎯 How to Use

### Step 1: API Configuration

1. Launch the application
2. Enter your OpenAI API key in the sidebar
3. Wait for model initialization confirmation

### Step 2: Audio Upload

1. Click "Choose an audio file" in the upload section
2. Select a WAV audio file containing English speech
3. Verify file information (name, size, format)

### Step 3: Analysis

1. Click "🚀 Analyze Accent" button
2. Wait for the analysis process to complete
3. View detailed results with confidence scores

### Step 4: Results

- **Detected Accent**: Primary accent category identified
- **Accuracy Score**: Confidence level (1-10 scale)
- **Detailed Analysis**: Comprehensive linguistic observations
- **Export Options**: Download analysis report as text file

## 🏗️ Architecture

### Multi-Agent System

The application uses a sophisticated multi-agent architecture:

```
┌─────────────────────┐    ┌─────────────────────┐
│  Accent Analysis    │    │  Transcription      │
│      Agent          │    │      Agent          │
│                     │    │                     │
│ • Phonetic Analysis │    │ • Speech-to-Text    │
│ • Intonation Study  │    │ • Content Capture   │
│ • Rhythm Patterns   │    │ • Audio Processing  │
└─────────────────────┘    └─────────────────────┘
           │                          │
           └──────────┬───────────────┘
                      │
        ┌─────────────▼─────────────┐
        │    Conclusion Agent       │
        │                           │
        │ • Result Synthesis        │
        │ • Confidence Scoring      │
        │ • Final Assessment        │
        └─────────────┬─────────────┘
                      │
        ┌─────────────▼─────────────┐
        │    Summary Agent          │
        │                           │
        │ • Content Summarization   │
        │ • Key Point Extraction    │
        │ • Report Generation       │
        └───────────────────────────┘
```

### Agent Responsibilities

1. **Accent Analysis Agent**

   - Primary accent identification
   - Detailed phonetic analysis
   - Pattern recognition and classification

2. **Transcription Agent**

   - Audio-to-text conversion
   - Content capture and processing
   - Speech pattern preservation

3. **Conclusion Agent**

   - Result synthesis and validation
   - Confidence score calculation
   - Final accent determination

4. **Summary Agent**
   - Content summarization
   - Key insight extraction
   - Report generation

## 📁 File Structure

```
agno-accent-analyzer/
│
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── README.md             # Project documentation
│
├── models/               # AI model configurations
│   ├── accent_analysis.py
│   ├── transcription.py
│   └── summarization.py
│
├── utils/                # Utility functions
│   ├── audio_processing.py
│   ├── file_validation.py
│   └── result_formatting.py
│
└── tests/                # Test files
    ├── test_agents.py
    ├── test_audio.py
    └── test_workflow.py
```

## 🔧 Technical Specifications

### Audio Requirements

- **Format**: WAV (recommended)
- **Maximum Size**: 100MB
- **Quality**: Clear speech with minimal background noise
- **Duration**: 10 seconds to 10 minutes (optimal: 30 seconds - 2 minutes)
- **Sample Rate**: 16kHz or higher recommended

### AI Models

- **Primary Model**: GPT-4o Audio Preview
- **Modalities**: Text and Audio processing
- **Voice Synthesis**: Alloy voice for audio generation
- **Response Format**: Structured JSON with detailed analysis

### Performance Metrics

- **Analysis Time**: 30-60 seconds per audio file
- **Accuracy Range**: 1-10 scale with detailed justification
- **Supported Languages**: English (multiple accent variations)
- **Concurrent Users**: Optimized for single-user deployment

## 📊 Analysis Output

### Structured Results

The application provides comprehensive analysis output:

```json
{
  "accent": "British (Received Pronunciation)",
  "accuracy_score": 8,
  "confidence_percentage": 80,
  "summary": "Detailed linguistic analysis with specific observations...",
  "phonetic_features": {
    "vowel_patterns": "Non-rhotic with elongated 'a' sounds",
    "consonant_analysis": "Clear consonant articulation",
    "intonation": "Falling intonation in statements",
    "rhythm": "Stress-timed rhythm pattern"
  },
  "content_summary": "Overview of spoken content and topics discussed"
}
```

### Visualization Features

- **Confidence Meter**: Visual representation of accuracy score
- **Accent Classification**: Clear categorization with sub-types
- **Feature Breakdown**: Detailed analysis of linguistic components
- **Export Options**: Downloadable reports in multiple formats

## 🔒 Security & Privacy

### Data Handling

- **API Key Security**: Keys are handled securely and not stored
- **Audio Processing**: Temporary file handling with automatic cleanup
- **No Data Persistence**: Audio files and results are not permanently stored
- **Privacy First**: All processing occurs in real-time without data retention

### Best Practices

- Use environment variables for API keys in production
- Implement rate limiting for API calls
- Regular security audits and updates
- Secure file upload validation

## 🚀 Deployment Options

### Local Development

```bash
streamlit run app.py --server.port 8501
```

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.address", "0.0.0.0"]
```

### Cloud Deployment

- **Streamlit Cloud**: Direct deployment from GitHub
- **Heroku**: Web app deployment with buildpacks
- **AWS/GCP**: Container-based deployment
- **Azure**: App Service deployment

## 🛠️ Troubleshooting

### Common Issues

1. **API Key Errors**

   ```
   Issue: "❌ OpenAI API key is required"
   Solution: Ensure valid OpenAI API key is entered in sidebar
   ```

2. **Audio Format Issues**

   ```
   Issue: "❌ Unsupported file format"
   Solution: Convert audio to WAV format using audio editing software
   ```

3. **File Size Limitations**

   ```
   Issue: "❌ File size too large"
   Solution: Compress audio file or reduce duration to under 100MB
   ```

4. **Analysis Failures**
   ```
   Issue: Analysis fails to complete
   Solution: Check internet connection and API key validity
   ```

### Performance Optimization

- Use high-quality audio with minimal background noise
- Ensure stable internet connection for API calls
- Optimize audio file size while maintaining quality
- Clear browser cache if experiencing loading issues

## 🤝 Contributing

### Development Setup

1. Fork the repository
2. Create a feature branch
3. Install development dependencies
4. Run tests before submitting
5. Submit pull request with detailed description

### Code Standards

- Follow PEP 8 Python style guidelines
- Include comprehensive docstrings
- Write unit tests for new features
- Maintain backward compatibility

### Testing

```bash
python -m pytest tests/ -v
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenAI for GPT-4o Audio Preview model
- Streamlit team for the web framework
- Agno framework for AI agent orchestration
- Contributors and testers

## 📞 Support

For support and questions:

- Create an issue in the GitHub repository
- Check the troubleshooting section
- Review the documentation

## 🔮 Future Enhancements

### Planned Features

- [ ] Support for additional audio formats (MP3, FLAC, OGG)
- [ ] Real-time accent analysis from microphone input
- [ ] Batch processing for multiple audio files
- [ ] Advanced visualization with spectrograms
- [ ] Integration with speech synthesis for accent comparison
- [ ] Mobile-responsive design improvements
- [ ] Multi-language accent analysis support
- [ ] Historical analysis tracking and comparison
- [ ] API endpoint for programmatic access
- [ ] Enhanced security with OAuth integration

### Performance Improvements

- [ ] Caching mechanism for faster repeated analysis
- [ ] Optimized audio preprocessing pipeline
- [ ] Reduced API call latency
- [ ] Enhanced error handling and recovery
- [ ] Improved user experience with progressive loading

---

**Version**: 1.0.0  
**Last Updated**: June 25, 2025  
**Compatibility**: Python 3.8+, Streamlit 1.0+
