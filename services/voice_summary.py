"""
Voice Summary Service - Generate AI summaries of voice recordings using Databricks Sonnet 4.5
"""
from openai import OpenAI
from typing import Dict, Optional
from datetime import datetime
import threading
import config
from data.pm_store import pm_store


# Global streaming state storage
_streaming_state = {}
_streaming_lock = threading.Lock()


class VoiceSummaryService:
    """Service for generating AI summaries of voice recordings per PM"""
    
    def __init__(self):
        self.token = config.DATABRICKS_TOKEN
        self.base_url = config.DATABRICKS_BASE_URL
        self.model_name = config.DATABRICKS_MODEL_NAME
        
        # Check if configured
        if not self.token or not self.base_url:
            print("Databricks not configured. Voice summary service will be unavailable.")
            self.enabled = False
        else:
            self.enabled = True
            print(f"VoiceSummaryService initialized:")
            print(f"  - base_url: {self.base_url}")
            print(f"  - model: {self.model_name}")
    
    def get_streaming_state(self, pm_number: str) -> Optional[Dict]:
        """Get the current streaming state for a PM"""
        with _streaming_lock:
            return _streaming_state.get(pm_number)
    
    def clear_streaming_state(self, pm_number: str):
        """Clear the streaming state for a PM"""
        with _streaming_lock:
            if pm_number in _streaming_state:
                del _streaming_state[pm_number]
    
    def generate_summary(self, pm_number: str, use_streaming: bool = True) -> Optional[Dict]:
        """
        Generate AI summary of all voice recordings for a PM
        
        Args:
            pm_number: PM number to generate summary for
            use_streaming: Whether to use streaming (default: True)
        
        Returns:
            Dictionary with summary data or None if error
        """
        if not self.enabled:
            print("Voice summary service not enabled. Check Databricks configuration.")
            return None
        
        # Fetch PM record
        pm = pm_store.get_record(pm_number)
        if not pm:
            print(f"PM {pm_number} not found")
            return None
        
        # Get voice recordings
        recordings = pm.get("voice_recordings", [])
        if not recordings:
            print(f"No voice recordings found for PM {pm_number}")
            return None
        
        # Format prompt with PM details and recordings
        prompt = self._create_prompt(pm, recordings)
        
        try:
            print(f"Calling Databricks API for PM {pm_number}...")
            print(f"  - Token: {'Set' if self.token else 'NOT SET'}")
            print(f"  - Base URL: {self.base_url}")
            print(f"  - Model: {self.model_name}")
            print(f"  - Recordings: {len(recordings)}")
            print(f"  - Streaming: {use_streaming}")
            
            if use_streaming:
                # Initialize streaming state
                with _streaming_lock:
                    _streaming_state[pm_number] = {
                        "status": "generating",
                        "partial_text": "",
                        "progress": 0
                    }
                
                # Call with streaming and update state in real-time
                summary_text = self._call_databricks_endpoint_streaming(prompt, pm_number)
            else:
                # Call without streaming
                summary_text = self._call_databricks_endpoint(prompt, stream=False)
            
            print(f"API call successful! Summary length: {len(summary_text)}")
            
            # Create summary object
            summary = {
                "summary_text": summary_text,
                "generated_at": datetime.now().isoformat(),
                "recording_count": len(recordings),
                "model": self.model_name
            }
            
            # Store summary in PM record
            print(f"💾 [GENERATE] Storing summary in PM record...")
            pm_store.update_record(pm_number, {"voice_summary": summary})
            print(f"✅ [GENERATE] Summary stored in PM record")
            
            # Verify streaming state status
            if use_streaming:
                with _streaming_lock:
                    if pm_number in _streaming_state:
                        current_status = _streaming_state[pm_number]["status"]
                        print(f"📊 [GENERATE] Current streaming status: {current_status}")
                        if current_status != "complete":
                            print(f"⚠️ [GENERATE] Status not 'complete', forcing update...")
                            _streaming_state[pm_number]["status"] = "complete"
            
            print(f"✅ [GENERATE] Generated summary for PM {pm_number} ({len(recordings)} recordings)")
            return summary
            
        except Exception as e:
            print(f"❌ Error generating summary: {e}")
            print(f"   Error type: {type(e).__name__}")
            
            # Update streaming state to error
            if use_streaming:
                with _streaming_lock:
                    if pm_number in _streaming_state:
                        _streaming_state[pm_number]["status"] = "error"
                        _streaming_state[pm_number]["error"] = str(e)
            
            import traceback
            traceback.print_exc()
            return None
    
    def _create_prompt(self, pm: Dict, recordings: list) -> str:
        """Create prompt with PM details and voice recordings"""
        
        # Extract PM details
        pm_number = pm.get("pm_number", "Unknown")
        asset_id = pm.get("asset_id", "Unknown")
        asset_name = pm.get("asset_name", "Unknown")
        description = pm.get("description", "Unknown")
        priority = pm.get("priority", "Unknown")
        status = pm.get("status", "Unknown")
        
        # Parse location from asset_name
        if " - " in asset_name:
            location = asset_name.split(" - ")[0]
        else:
            location = "Unknown"
        
        # Format recordings with timestamps
        formatted_recordings = []
        for idx, recording in enumerate(recordings, 1):
            timestamp = recording.get("timestamp", "Unknown time")
            transcription = recording.get("transcription", "No transcription")
            
            # Format timestamp
            try:
                dt = datetime.fromisoformat(timestamp)
                formatted_time = dt.strftime("%b %d, %Y at %I:%M %p")
            except:
                formatted_time = timestamp
            
            formatted_recordings.append(f"{idx}. [{formatted_time}]: {transcription}")
        
        recordings_text = "\n".join(formatted_recordings)
        
        # Create comprehensive prompt with both summary and feedback
        prompt = f"""Role:
You are a maintenance work order assistant summarizing Preventive Maintenance (PM) execution for review and continuous improvement.

PM Context:
- PM Number: {pm_number}
- Asset: {asset_id} - {asset_name}
- PM Description: {description}
- Location: {location}
- Status: {status}
- Priority: {priority}

Technician Voice Notes ({len(recordings)} total):
{recordings_text}

Instructions:
Based on technician notes, voice input, and PM context:

1. Produce a clear, concise SUMMARY of:
   - What work was performed
   - Where it was performed
   - Key observations
   - Actions taken
   - Any follow-up required

2. Produce a FEEDBACK section that:
   - Flags inconsistencies or missing information
   - Asks only the minimum follow-up questions required to close the PM
   - Uses clear, operator-friendly language

Keep content short, factual, and operational.
Do not speculate or invent data.
If information is missing, explicitly call it out.

Output Format:

---
## SUMMARY

**PM Task Status:** Pass | Conditional | Fail
[State Pass, Conditional, or Fail. If not determinable from voice notes, state "Not specified in voice notes"]

**Location / Asset:**
[Confirm location and asset match PM details. Flag any mismatches.]

**Work Performed:**
[Brief description of work completed. Use past tense.]

**Key Observations:**
[Measurements, readings, visual findings, equipment condition. Include specific values if mentioned. If none provided, state "No observations documented"]

**Actions Taken:**
[Repairs, adjustments, lubrication, parts replaced. Be specific. If none documented, state "Not documented"]

**Follow-Up Required:**
[Any follow-up work orders, monitoring, or future actions needed. If none, state "None"]

**Time Variance:**
[Note if work took longer/shorter than expected. If not mentioned, omit this line]

---
## FEEDBACK

**Documentation Status:** Complete | Additional Details Needed

**Clarifications Required:**
[If complete, state "None - All critical PM information documented"]
[If incomplete, provide bulleted, specific, actionable questions that materially impact PM quality, safety, or reliability. Keep questions minimal and focused.]

Examples:
- Was the PM Task Result a Pass, Conditional, or Fail?
- What were the bearing temperature or vibration readings?
- What type/grade of lubricant was applied?

Focus on what was observed and what was done. Avoid long narratives. Ask follow-ups only when they materially impact PM quality, safety, or reliability.

Response:"""
        
        return prompt
    
    def _call_databricks_endpoint_streaming(self, prompt: str, pm_number: str) -> str:
        """
        Call Databricks API with streaming and update state in real-time
        
        Args:
            prompt: The prompt to send
            pm_number: PM number for state tracking
        
        Returns:
            Complete response text
        """
        client = OpenAI(
            api_key=self.token,
            base_url=self.base_url
        )
        
        print("🌊 Starting streaming response from Databricks...")
        full_response = ""
        
        try:
            stream_response = client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are an AI assistant helping pipeline maintenance technicians summarize voice recordings for maintenance work orders."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=self.model_name,
                max_tokens=1000,
                temperature=0.3,
                stream=True
            )
            
            print("📡 [STREAMING] Stream response object created, starting iteration...")
            chunk_count = 0
            
            # Process the stream and update state
            for chunk in stream_response:
                chunk_count += 1
                if chunk.choices[0].delta.content is not None:
                    chunk_text = chunk.choices[0].delta.content
                    full_response += chunk_text
                    
                    # Update streaming state
                    with _streaming_lock:
                        if pm_number in _streaming_state:
                            _streaming_state[pm_number]["partial_text"] = full_response
                            _streaming_state[pm_number]["status"] = "generating"
                    
                    print(chunk_text, end="", flush=True)
                
                # Check for finish reason
                if chunk.choices[0].finish_reason is not None:
                    print(f"\n🏁 [STREAMING] Stream finished with reason: {chunk.choices[0].finish_reason}")
                    break
            
            print(f"\n✅ [STREAMING] Streaming complete! Chunks processed: {chunk_count}, Response length: {len(full_response)}")
            
        except Exception as e:
            print(f"\n❌ [STREAMING] Error during streaming: {e}")
            import traceback
            traceback.print_exc()
        finally:
            # Always update state to complete, even if there was an error
            with _streaming_lock:
                if pm_number in _streaming_state:
                    _streaming_state[pm_number]["partial_text"] = full_response
                    _streaming_state[pm_number]["status"] = "complete"
                    print(f"✅ [STREAMING] Status FORCED to 'complete' for PM {pm_number} (response length: {len(full_response)})")
        
        return full_response
    
    def _call_databricks_endpoint(self, prompt: str, stream: bool = True) -> str:
        """
        Call Databricks Sonnet 4.5 using OpenAI client library
        
        Args:
            prompt: The prompt to send to the model
            stream: Whether to stream the response (default: True)
        
        Returns:
            Complete response text
        """
        client = OpenAI(
            api_key=self.token,
            base_url=self.base_url
        )
        
        if stream:
            # Stream the response
            print("🌊 Streaming response from Databricks...")
            full_response = ""
            
            stream_response = client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are an AI assistant helping pipeline maintenance technicians summarize voice recordings for maintenance work orders."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=self.model_name,
                max_tokens=1000,
                temperature=0.3,
                stream=True
            )
            
            # Process the stream
            for chunk in stream_response:
                if chunk.choices[0].delta.content is not None:
                    chunk_text = chunk.choices[0].delta.content
                    full_response += chunk_text
                    print(chunk_text, end="", flush=True)
            
            print("\n✅ Streaming complete!")
            return full_response
        else:
            # Non-streaming response
            chat_completion = client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are an AI assistant helping pipeline maintenance technicians summarize voice recordings for maintenance work orders."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=self.model_name,
                max_tokens=1000,
                temperature=0.3
            )
            
            return chat_completion.choices[0].message.content
    
    def analyze_summary_completeness(self, pm_number: str, summary_text: str) -> Optional[Dict]:
        """
        Analyze the generated summary for completeness using a second LLM call
        
        Args:
            pm_number: PM number to analyze
            summary_text: The generated summary/recommendations text
        
        Returns:
            Dictionary with feedback analysis or None if error
        """
        print(f"\n{'='*80}")
        print(f"🔍 [ANALYZE-FEEDBACK] analyze_summary_completeness called")
        print(f"   PM Number: {pm_number}")
        print(f"   Summary length: {len(summary_text)} characters")
        print(f"   Enabled: {self.enabled}")
        print(f"{'='*80}\n")
        
        if not self.enabled:
            print("❌ [ANALYZE-FEEDBACK] Voice summary service not enabled. Feedback analysis unavailable.")
            return None
        
        # Fetch PM record
        print(f"[ANALYZE-FEEDBACK] Fetching PM record from store...")
        pm = pm_store.get_record(pm_number)
        if not pm:
            print(f"❌ [ANALYZE-FEEDBACK] PM {pm_number} not found")
            return None
        
        print(f"✅ [ANALYZE-FEEDBACK] PM record retrieved: {pm.get('pm_number')}")
        
        # Extract PM details
        pm_description = pm.get("description", "Unknown")
        asset_name = pm.get("asset_name", "Unknown")
        
        # Create combined prompt (not used in new implementation)
        prompt = f"""DEPRECATED - Use generate_combined_summary_and_feedback instead"""
        
        try:
            print(f"🌐 [ANALYZE-FEEDBACK] Calling Databricks API...")
            print(f"   Base URL: {self.base_url}")
            print(f"   Model: {self.model_name}")
            print(f"   Token: {'Set' if self.token else 'NOT SET'}")
            
            # Call Databricks endpoint without streaming for JSON response
            client = OpenAI(
                api_key=self.token,
                base_url=self.base_url
            )
            
            print(f"📤 [ANALYZE-FEEDBACK] Sending request to OpenAI client...")
            
            chat_completion = client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are an AI assistant that analyzes maintenance documentation for completeness. Always respond with valid JSON only."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=self.model_name,
                max_tokens=500,
                temperature=0.1  # Low temperature for consistent JSON output
            )
            
            print(f"📥 [ANALYZE-FEEDBACK] Response received from API")
            
            response_text = chat_completion.choices[0].message.content
            print(f"📄 [ANALYZE-FEEDBACK] Response text: {response_text[:300]}...")
            
            # Parse JSON response
            import json
            print(f"🔍 [ANALYZE-FEEDBACK] Parsing JSON response...")
            feedback = json.loads(response_text)
            
            print(f"✅ [ANALYZE-FEEDBACK] Feedback analysis complete for PM {pm_number}")
            print(f"   - is_complete: {feedback.get('is_complete')}")
            print(f"   - pm_task_result.found: {feedback.get('pm_task_result', {}).get('found')}")
            print(f"   - pm_coverage_status.found: {feedback.get('pm_coverage_status', {}).get('found')}")
            print(f"   - missing_details count: {len(feedback.get('missing_details', []))}")
            print(f"   - prompt_user: {feedback.get('prompt_user', '')[:100]}...")
            
            return feedback
            
        except json.JSONDecodeError as e:
            print(f"❌ [ANALYZE-FEEDBACK] Error parsing feedback JSON: {e}")
            print(f"   Response was: {response_text}")
            return None
        except Exception as e:
            print(f"❌ [ANALYZE-FEEDBACK] Error analyzing completeness: {e}")
            print(f"   Exception type: {type(e).__name__}")
            import traceback
            traceback.print_exc()
            return None


# Global instance
voice_summary_service = VoiceSummaryService()

