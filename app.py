import streamlit as st
import tempfile
import os
from pathlib import Path
import time
from agno.media import Audio
import traceback
from typing import Optional, Dict, Any
import logging

from agno.agent import Agent
from agno.media import Audio
from agno.models.openai import OpenAIChat
from pydantic import BaseModel, Field
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# OpenAI API key will be set from sidebar input

class AccentResult(BaseModel):
    accent: str = Field(..., description="Identified accent category (e.g., British, American, African, etc.)")
    accuracy_score: int = Field(..., ge=1, le=10, description="Accuracy score of the accent identification (1-10)")
    summary: str = Field(..., description="Detailed observations from the audio analysis")

class SummaryResult(BaseModel):
    summary: str = Field(..., description="Concise summary of the accent analysis findings")

class AccentAnalysisWorkflow():
    def __init__(self, api_key: str):
        """Initialize workflow with OpenAI API key."""
        os.environ["OPENAI_API_KEY"] = api_key
        
        # Initialize all agents in __init__ to avoid ScriptRunContext issues
        self.analyze_accent_agent = Agent(
            description="Analyze voice samples to identify English accents using phonetic, intonation, and rhythm patterns with detailed accuracy scoring.",
            name="Accent Analysis Agent",
            model=OpenAIChat(
                id="gpt-4o-audio-preview",
                modalities=["text", "audio"],
                audio={"voice": "alloy", "format": "wav"},
            ),
            markdown=True,
            instructions="""You are an expert accent analyst specializing in identifying English accents from voice samples. Analyze the provided audio using these specific criteria:
                1. **Vowel Pronunciation**: Examine 'a' sounds in words like 'bath/dance' (long in British, short in American), and note regional vowel influences.
                2. **Consonant Analysis**: Check for rhotic patterns ('r' after vowels - absent in British, present in American) and unique consonant articulations.
                3. **Intonation Patterns**: Identify rising intonation in statements (common in African English) and pitch variations between British/American patterns.
                4. **Rhythm and Stress**: Analyze syllable stress patterns (e.g., 'advertisement' - first syllable British, second syllable American) and speech rhythm.

                Based on these features, identify the primary accent category (British, American, African, etc.) and specify sub-accents when possible (Southern American, Received Pronunciation, etc.).
                Provide an accuracy score (1-10) where 10 indicates perfect accent match and lower scores reflect accent blending or inconsistencies. Consider contextual factors like education, social background, and multilingual exposure.
                
                Additionally, provide a comprehensive summary of the audio content including:
                - What the speaker is talking about
                - Key topics or themes discussed
                - Overall tone and speaking style
                - Any notable characteristics of the speech delivery
                
                Deliver a detailed assessment with specific audio observations and clear justification for your accent identification and accuracy score, along with the content summary.""",
        )

        self.conclusion_agent = Agent(
            description="Conclude the accent analysis with a summary of findings and confidence score.",
            name="Accent Analysis Conclusion Agent",
            model=OpenAIChat(id="gpt-4.1"), 
            markdown=True,
            instructions="""You are an expert in summarizing accent analysis findings. Based on the detailed analysis provided, extract and summarize the key findings:
                    1. **Accent Category**: Clearly state the identified accent category and any sub-accent details.
                    2. **Confidence Score**: Provide a confidence score (1-10) based on the certainty of the accent identification.
                    4. **Summary**: Provide a brief, clear summary of the accent analysis results.
            
                    Focus on extracting the accent type and confidence level from the user's input analysis.""",  
            response_model=AccentResult,
            use_json_mode=True,         
        )   

        self.transcribe_agent = Agent(
            description="Transcribe audio samples to text for accent analysis.",
            name="Transcription Agent",
            model=OpenAIChat(
                id="gpt-4o-audio-preview",
                modalities=["text", "audio"],
                audio={"voice": "alloy", "format": "wav"},
            ),
            markdown=True,
            instructions="""You are an expert transcription agent specializing in converting audio samples into text. Your task is to accurately transcribe the provided audio sample into text format. Ensure that the transcription captures all spoken words clearly and accurately, maintaining the original meaning and context of the audio content.""",
        )

        self.summmary_agent = Agent(
            description="Summarize the transcribed text for accent analysis.",
            name="Summary Agent",
            model=OpenAIChat(id="gpt-4.1"),
            markdown=True,
            instructions="""You are an expert summarization agent. Your task is to summarize the provided transcribed text for accent analysis. Focus on extracting the key points and main ideas from the text, ensuring that the summary is concise and captures the essence of the original content.""",
            use_json_mode=True,
            response_model=SummaryResult,
        )

    def analyze_accent(self, input_text: str, audio: list[Audio]):
        # Process the audio and input text to analyze the accent
        response = self.analyze_accent_agent.run(input_text, audio=audio)
        return response.content
    
    def conclude_analysis(self, analysis_result: str):
        # Conclude the analysis with a summary and confidence score
        response = self.conclusion_agent.run(analysis_result)
        return response.content
    
    def transcribe_audio(self, audio: list[Audio]):
        # Transcribe the audio to text for further analysis
        response = self.transcribe_agent.run(audio=audio)
        return response.content
    
    def summarize_transcription(self, transcription: str):
        # Summarize the transcribed text for accent analysis
        response = self.summmary_agent.run(transcription)
        return response.content

    def run(self, input_text: str, audio: list[Audio]):
        # Simulate processing the audio and returning a response
        # In a real scenario, this would involve more complex logic and possibly external API calls
        print("Starting accent analysis workflow...")
        analysis_result = self.analyze_accent(input_text, audio)
        print("Analysis Result:", analysis_result)
        # Conclude the analysis and return the final result
        print("Concluding analysis...")
        conclusion = self.conclude_analysis(analysis_result)

        result = {
            "accent": conclusion.dict().get("accent"),
            "score": conclusion.dict().get("accuracy_score"),
            "summary": conclusion.dict().get("summary"),
        }
        return result

class StreamlitAccentAnalyzer:
    """Production-ready Streamlit application for accent analysis."""
    
    def __init__(self):
        """Initialize the accent analyzer workflow."""
        self.workflow = None
        self.supported_formats = ['.wav']
        
    def initialize_workflow(self, api_key: str) -> bool:
        """Initialize the accent analysis workflow with error handling."""
        try:
            # Use session state to avoid re-initialization
            if 'workflow_initialized' not in st.session_state:
                st.session_state.workflow_initialized = False
                st.session_state.workflow = None
                
            if not st.session_state.workflow_initialized:
                if not api_key:
                    st.error("❌ OpenAI API key is required to initialize the workflow.")
                    return False
                    
                with st.spinner("Initializing accent analysis models..."):
                    st.session_state.workflow = AccentAnalysisWorkflow(api_key)
                    time.sleep(1)  # Simulate initialization time
                    st.session_state.workflow_initialized = True
                st.success("✅ Models initialized successfully!")
                
            self.workflow = st.session_state.workflow
            return True
        except Exception as e:
            st.error(f"❌ Failed to initialize models: {str(e)}")
            logger.error(f"Workflow initialization error: {traceback.format_exc()}")
            return False
    
    def validate_audio_file(self, uploaded_file) -> bool:
        """Validate the uploaded audio file."""
        if uploaded_file is None:
            return False
            
        file_extension = Path(uploaded_file.name).suffix.lower()
        if file_extension not in self.supported_formats:
            st.error(f"❌ Unsupported file format: {file_extension}")
            st.info(f"Supported formats: {', '.join(self.supported_formats)}")
            return False
            
        # Check file size (max 100MB)
        if uploaded_file.size > 100 * 1024 * 1024:
            st.error("❌ File size too large. Maximum size allowed is 100MB.")
            return False
            
        return True
    
    def process_audio_file(self, uploaded_file) -> Optional[bytes]:
        """Process the uploaded audio file and return audio data."""
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                tmp_file_path = tmp_file.name
            
            # Read audio data
            with open(tmp_file_path, "rb") as audio_file:
                audio_data = audio_file.read()
            
            # Clean up temporary file
            os.unlink(tmp_file_path)
            
            return audio_data
            
        except Exception as e:
            st.error(f"❌ Error processing audio file: {str(e)}")
            logger.error(f"Audio processing error: {traceback.format_exc()}")
            return None
    
    def analyze_accent(self, audio_data: bytes, file_format: str) -> Optional[Dict[str, Any]]:
        """Analyze accent from audio data with progress tracking."""
        try:
            # Create progress bar
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Step 1: Prepare audio
            status_text.text("🔄 Preparing audio for analysis...")
            progress_bar.progress(20)
            time.sleep(0.5)
            
            audio_format = 'wav'
            
            audio_obj = Audio(content=audio_data, format=audio_format)
            
            # Step 2: Running analysis
            status_text.text("🎤 Analyzing accent patterns...")
            progress_bar.progress(50)
            
            result = self.workflow.run(
                input_text="Analyze the provided audio sample for accent identification and provide detailed observations.",
                audio=[audio_obj]
            )
            
            # Step 3: Processing results
            status_text.text("📊 Processing analysis results...")
            progress_bar.progress(80)
            time.sleep(0.5)
            
            # Complete
            status_text.text("✅ Analysis completed successfully!")
            progress_bar.progress(100)
            time.sleep(0.5)
            
            # Clear progress indicators
            progress_bar.empty()
            status_text.empty()
            
            return result
            
        except Exception as e:
            st.error(f"❌ Error during accent analysis: {str(e)}")
            logger.error(f"Accent analysis error: {traceback.format_exc()}")
            return None
    
    def display_results(self, result: Dict[str, Any]):
        """Display analysis results in a beautiful format."""
        st.markdown('<div class="result-container">', unsafe_allow_html=True)
        
        # Header
        st.markdown("## 🎯 Accent Analysis Results")
        
        # Create three columns for metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric(
                label="🗣️ Detected Accent",
                value=result.get('accent', 'Unknown'),
                help="Primary accent category identified from the audio sample"
            )
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            score = result.get('score', 0)
            st.metric(
                label="📊 Accuracy Score",
                value=f"{score}/10",
                delta=f"{'High' if score >= 7 else 'Medium' if score >= 4 else 'Low'} Confidence",
                help="Confidence level of the accent identification (1-10 scale)"
            )
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col3:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            # Create a simple score visualization
            score_percentage = (score / 10) * 100
            st.metric(
                label="🎯 Confidence",
                value=f"{score_percentage:.0f}%",
                help="Percentage confidence in the accent identification"
            )
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Detailed summary
        st.markdown("### 📝 Detailed Analysis")
        summary = result.get('summary', 'No summary available')
        st.markdown(f"""
        <div style="background: rgba(255, 255, 255, 0.1); padding: 1.5rem; border-radius: 10px; margin-top: 1rem;">
            {summary}
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    def run(self):
        """Main application runner."""
        # Custom CSS for better styling
        st.markdown("""
        <style>
            .main-header {
                font-size: 3rem;
                font-weight: bold;
                text-align: center;
                margin-bottom: 2rem;
                background: linear-gradient(45deg, #FF6B6B, #4ECDC4);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
            }
            
            .step-container {
                background: #f0f2f6;
                padding: 1rem;
                border-radius: 10px;
                margin: 1rem 0;
                border-left: 4px solid #4ECDC4;
            }
            
            .result-container {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 2rem;
                border-radius: 15px;
                color: white;
                margin: 2rem 0;
            }
            
            .metric-card {
                background: rgba(255, 255, 255, 0.1);
                padding: 1rem;
                border-radius: 10px;
                text-align: center;
                margin: 0.5rem;
            }
            
            .error-container {
                background: #ffebee;
                padding: 1rem;
                border-radius: 10px;
                border-left: 4px solid #f44336;
                color: #d32f2f;
            }
            
            .upload-section {
                background: #e8f5e8;
                padding: 2rem;
                border-radius: 15px;
                border: 2px dashed #4caf50;
                text-align: center;
                margin: 2rem 0;
            }
        </style>
        """, unsafe_allow_html=True)
        
        # Header
        st.markdown('<h1 class="main-header">🎤 Accent Analysis Tool</h1>', unsafe_allow_html=True)
        
        # Introduction
        st.markdown("""
        <div style="text-align: center; margin-bottom: 2rem; font-size: 1.2rem; color: #666;">
            Upload an audio file to analyze the English accent. Our AI-powered tool identifies accent patterns 
            and provides detailed insights about pronunciation, intonation, and regional characteristics.
        </div>
        """, unsafe_allow_html=True)
        
        # Sidebar with information
        with st.sidebar:
            st.markdown("## � Configuration")
            
            # OpenAI API Key input
            api_key = st.text_input(
                "OpenAI API Key",
                type="password",
                placeholder="Enter your OpenAI API key",
                help="Your OpenAI API key is required to use the accent analysis features. The key is kept secure and not stored."
            )
            
            if api_key:
                st.success("✅ API key provided")
            else:
                st.warning("⚠️ API key required to proceed")
            
            st.markdown("---")
            
            st.markdown("## �📋 How it works")
            st.markdown("""
            1. **Enter** your OpenAI API key
            2. **Upload** audio file
            3. **Wait** for AI analysis
            4. **Review** accent identification
            5. **Understand** detailed insights
            """)
            
            st.markdown("## 🎵 Supported Formats")
            st.markdown("• WAV")
            
            st.markdown("## 🎯 Analysis Features")
            st.markdown("""
            • **Vowel Pronunciation** patterns
            • **Consonant Analysis** (rhotic/non-rhotic)
            • **Intonation Patterns** identification
            • **Rhythm & Stress** evaluation
            • **Accuracy Scoring** (1-10 scale)
            """)
            
            st.markdown("## ⚠️ Tips for Best Results")
            st.markdown("""
            • Use clear, high-quality audio
            • Ensure minimal background noise
            • Include natural speech patterns
            • File size under 100MB
            """)
        
        # Check if API key is provided before proceeding
        if not api_key:
            st.markdown('<div class="upload-section">', unsafe_allow_html=True)
            st.markdown("### 🔑 API Key Required")
            st.markdown("""
            <div style="text-align: center; padding: 2rem;">
                <h4>Please enter your OpenAI API key in the sidebar to get started</h4>
                <p>Your API key is required to access the AI-powered accent analysis features.</p>
                <p><strong>Security:</strong> Your API key is handled securely and is not stored by this application.</p>
            </div>
            """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
            st.stop()
        
        # Initialize workflow
        if not self.initialize_workflow(api_key):
            st.stop()
        
        # File upload section
        st.markdown('<div class="upload-section">', unsafe_allow_html=True)
        st.markdown("### 📁 Upload Audio File")
        
        uploaded_file = st.file_uploader(
            "Choose an audio file for accent analysis",
            type=['wav'],
            help="Upload an audio file containing English speech for accent analysis"
        )
        st.markdown('</div>', unsafe_allow_html=True)
        
        audio_data = None
        source_info = {}
        
        if uploaded_file is not None:
            # Display file information
            col1, col2, col3 = st.columns(3)
            with col1:
                st.info(f"📄 **File:** {uploaded_file.name}")
            with col2:
                st.info(f"📦 **Size:** {uploaded_file.size / 1024 / 1024:.2f} MB")
            with col3:
                st.info(f"🎵 **Type:** {Path(uploaded_file.name).suffix.upper()}")
            
            # Validate file
            if self.validate_audio_file(uploaded_file):
                audio_data = self.process_audio_file(uploaded_file)
                source_info = {
                    'source_type': 'file',
                    'filename': uploaded_file.name,
                    'size': uploaded_file.size
                }
        
        # Analysis section
        if audio_data is not None:
            if st.button("🚀 Analyze Accent", type="primary", use_container_width=True):
                # Process and analyze
                st.markdown('<div class="step-container">', unsafe_allow_html=True)
                st.markdown("### 🔄 Processing Steps")
                
                # Analyze accent
                file_format = Path(source_info['filename']).suffix
                
                result = self.analyze_accent(audio_data, file_format)
                
                st.markdown('</div>', unsafe_allow_html=True)
                
                if result:
                    # Display results
                    self.display_results(result)
                    
                    # Enhanced download results option
                    st.markdown("### 💾 Export Results")
                    
                    # Prepare source information for report
                    source_text = f"""
Source: Uploaded File
Filename: {source_info['filename']}
Size: {source_info['size'] / 1024 / 1024:.2f} MB
"""
                    
                    results_text = f"""
Accent Analysis Results
======================
{source_text}
Analysis Date: {time.strftime('%Y-%m-%d %H:%M:%S')}

Detected Accent: {result.get('accent', 'Unknown')}
Accuracy Score: {result.get('score', 0)}/10
Confidence: {(result.get('score', 0) / 10) * 100:.0f}%

Detailed Analysis:
{result.get('summary', 'No summary available')}
                    """
                    
                    st.download_button(
                        label="📄 Download Analysis Report",
                        data=results_text,
                        file_name=f"accent_analysis_{int(time.time())}.txt",
                        mime="text/plain"
                    )
                else:
                    st.markdown('<div class="error-container">', unsafe_allow_html=True)
                    st.markdown("### ❌ Analysis Failed")
                    st.markdown("Please try again with a different audio source or check the input format.")
                    st.markdown('</div>', unsafe_allow_html=True)

def main():
    """Main function to run the Streamlit app."""
    # Page configuration - must be the first Streamlit command
    st.set_page_config(
        page_title="Accent Analysis Tool",
        page_icon="🎤",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    try:
        app = StreamlitAccentAnalyzer()
        app.run()
    except Exception as e:
        st.error(f"❌ Application error: {str(e)}")
        logger.error(f"Main application error: {traceback.format_exc()}")
        
        # Show debug information in development
        if os.getenv("DEBUG", "false").lower() == "true":
            st.markdown("### Debug Information")
            st.code(traceback.format_exc())

if __name__ == "__main__":
    main()
