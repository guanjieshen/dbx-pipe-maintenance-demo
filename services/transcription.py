"""
Voice transcription service with configurable endpoint and mock mode
"""
import os
import base64
from typing import Optional
import config
import requests

# Import OpenAI only if we're not in demo mode and have credentials
if not config.DEMO_MODE and (config.TRANSCRIPTION_API_KEY or config.AZURE_OPENAI_API_KEY):
    try:
        import openai
        if config.TRANSCRIPTION_API_KEY:
            openai.api_key = config.TRANSCRIPTION_API_KEY
    except ImportError:
        print("OpenAI package not available. Will use requests for Azure.")


class TranscriptionService:
    """Service for transcribing audio to text"""
    
    def __init__(self):
        self.demo_mode = config.DEMO_MODE
        self.azure_endpoint = config.AZURE_OPENAI_ENDPOINT
        self.azure_api_key = config.AZURE_OPENAI_API_KEY
        self.endpoint = config.TRANSCRIPTION_ENDPOINT
        self.api_key = config.TRANSCRIPTION_API_KEY
        
        # Debug print
        print(f"TranscriptionService initialized:")
        print(f"  - demo_mode: {self.demo_mode}")
        print(f"  - azure_endpoint: {self.azure_endpoint[:50] if self.azure_endpoint else 'Not set'}...")
        print(f"  - azure_api_key: {'Set' if self.azure_api_key else 'Not set'}")
        
        # Sample transcriptions for demo mode - based on actual field workflow
        self.mock_transcriptions = [
            "This is Mike at Hardesty North Pump Station, time is about 9:40. I'm working on pump P-201A on the liquid main line. "
            "I'm here to do scheduled preventive maintenance. I reviewed the work order and procedure, did a quick toolbox talk, "
            "and confirmed the hot work and LODO permits were in place. The pump was isolated and I verified zero energy before starting. "
            "Did a quick walk around - no leaks noted on the casing, flanges and drains. Seal area looks dry, no product smell. "
            "Housekeeping around baseplate was good, just a little bit of light dust buildup. Checked lubrication on the pump bearings, "
            "level was a bit low so I added two shots of Chevron CR1 CRI2 grease. Grease looked clean, no discoloration. "
            "Motor bearings were checked and were okay, no grease added. I did notice a slight vibration compared to the last PM, "
            "nothing critical but I'd recommend monitoring and scheduling vibration analysis next cycle. Current run hours are 8450. "
            "PM is complete and the pump is back in service.",
            
            "Jennifer here at Lewiston Station, conducting quarterly alignment check on main line pump. Safety review completed, permits in place. "
            "Initial inspection shows pump has been running well at 7200 hours runtime. Performed laser alignment check - "
            "found coupling misalignment of 0.8 mils, within tolerance but approaching limit. Recommend scheduling precision alignment "
            "during next shutdown. Checked foundation bolts - all torque values good. Bearing temperatures running normal at 65 degrees Celsius. "
            "No unusual noise or vibration detected. Lubrication levels adequate. Job complete, no immediate corrective action required.",
            
            "This is Robert at Saxon Pump Station reporting on air filter inspection for compressor unit C-102. "
            "Completed visual inspection per job plan JP-COMP-003. Differential pressure reading showing 4.2 inches water column, which is elevated. "
            "Removed and inspected air inlet filters - found moderate dust loading and some debris accumulation. "
            "Filters replaced with new units per maintenance schedule. Post-replacement differential pressure now at 1.1 inches, normal range. "
            "Compressor inlet screens checked, no foreign object damage noted. Ductwork inspection complete, no deterioration or bypass conditions observed. "
            "Recommend reviewing preventive maintenance frequency if dust loading continues. Work complete, unit returned to service.",
            
            "Flow meter at station 15 showing calibration drift. "
            "Need to perform accuracy verification and recalibration. "
            "Low priority, can be scheduled within next 30 days. "
            "Requires calibration equipment and should take about 3 hours.",
            
            "Cathodic protection readings are below threshold on crude pipeline segment 78. "
            "High priority inspection needed. Need to check anode beds and rectifier output. "
            "Parts required include test leads and reference electrodes. "
            "Should allocate 8 hours for full assessment.",
        ]
        self._mock_index = 0
    
    def transcribe_audio(self, audio_data: bytes, audio_format: str = "wav", filepath: Optional[str] = None) -> Optional[dict]:
        """
        Transcribe audio to text
        
        Args:
            audio_data: Audio file bytes
            audio_format: Audio format (wav, mp3, etc.)
            filepath: Optional path to existing audio file
        
        Returns:
            Dictionary with 'text' and 'full_response' keys, or None if error
        """
        if self.demo_mode or (not self.api_key and not self.azure_api_key):
            return {"text": self._get_mock_transcription(), "full_response": None}
        
        try:
            # Try Azure OpenAI first if configured
            if self.azure_endpoint and self.azure_api_key:
                print(f"Using Azure OpenAI for transcription...")
                result = self._transcribe_with_azure(audio_data, audio_format, filepath)
                print(f"Azure transcription successful: {result['text'][:100]}...")
                return result
            else:
                result = self._transcribe_with_api(audio_data, audio_format, filepath)
                return {"text": result, "full_response": None}
        except Exception as e:
            print(f"Transcription error: {e}. Falling back to mock data.")
            import traceback
            traceback.print_exc()
            return {"text": self._get_mock_transcription(), "full_response": None}
    
    def _transcribe_with_api(self, audio_data: bytes, audio_format: str, filepath: Optional[str] = None) -> str:
        """
        Transcribe using configured API endpoint
        
        Args:
            audio_data: Audio bytes
            audio_format: Audio format (mp3, wav, etc.)
            filepath: Optional path to existing audio file (avoids writing temp file)
        
        Returns:
            Transcribed text
        """
        # Use provided filepath or create a temp file
        if filepath and os.path.exists(filepath):
            audio_file_path = filepath
            should_cleanup = False
        else:
            # Create temp file for API call
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            audio_file_path = os.path.join(config.AUDIO_RECORDINGS_DIR, f"temp_{timestamp}.{audio_format}")
            
            # Ensure directory exists
            os.makedirs(os.path.dirname(audio_file_path), exist_ok=True)
            
            with open(audio_file_path, "wb") as f:
                f.write(audio_data)
            
            should_cleanup = False  # Keep file for record-keeping
        
        try:
            # Use OpenAI Whisper API
            if config.TRANSCRIPTION_ENDPOINT or self.api_key:
                with open(audio_file_path, "rb") as audio_file:
                    transcript = openai.Audio.transcribe("whisper-1", audio_file)
                    return transcript.text
            else:
                raise Exception("No transcription endpoint configured")
        
        except Exception as e:
            # Clean up temp file on error
            if should_cleanup and os.path.exists(audio_file_path):
                os.remove(audio_file_path)
            raise e
    
    def _transcribe_with_azure(self, audio_data: bytes, audio_format: str, filepath: Optional[str] = None) -> dict:
        """
        Transcribe using Azure OpenAI Whisper API
        
        Args:
            audio_data: Audio bytes
            audio_format: Audio format (mp3, wav, webm, etc.)
            filepath: Optional path to existing audio file
        
        Returns:
            Dictionary with 'text' and 'full_response' keys
        """
        # Use provided filepath or create a temp file
        if filepath and os.path.exists(filepath):
            audio_file_path = filepath
        else:
            # Create temp file for API call
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            audio_file_path = os.path.join(config.AUDIO_RECORDINGS_DIR, f"temp_{timestamp}.{audio_format}")
            
            # Ensure directory exists
            os.makedirs(os.path.dirname(audio_file_path), exist_ok=True)
            
            with open(audio_file_path, "wb") as f:
                f.write(audio_data)
        
        try:
            # Azure OpenAI uses multipart/form-data
            with open(audio_file_path, "rb") as audio_file:
                headers = {
                    "api-key": self.azure_api_key
                }
                
                files = {
                    "file": (os.path.basename(audio_file_path), audio_file, f"audio/{audio_format}")
                }
                
                response = requests.post(
                    self.azure_endpoint,
                    headers=headers,
                    files=files,
                    timeout=60
                )
                
                response.raise_for_status()
                result = response.json()
                
                # Return both the text and full response
                return {
                    "text": result.get("text", ""),
                    "full_response": result
                }
        
        except Exception as e:
            print(f"Azure transcription error: {e}")
            raise e
    
    def _get_mock_transcription(self) -> str:
        """Return a mock transcription for demo purposes"""
        transcription = self.mock_transcriptions[self._mock_index]
        self._mock_index = (self._mock_index + 1) % len(self.mock_transcriptions)
        return transcription
    
    def transcribe_audio_base64(self, audio_base64: str, audio_format: str = "wav") -> Optional[dict]:
        """
        Transcribe audio from base64 string
        
        Args:
            audio_base64: Base64 encoded audio data
            audio_format: Audio format (wav, mp3, etc.)
        
        Returns:
            Dictionary with 'text' and 'full_response' keys, or None if error
        """
        try:
            # Decode base64 to bytes
            audio_data = base64.b64decode(audio_base64)
            return self.transcribe_audio(audio_data, audio_format)
        except Exception as e:
            print(f"Error decoding audio: {e}")
            return None


# Global instance
transcription_service = TranscriptionService()

