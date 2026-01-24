"""
LLM-based PM record parser with configurable Databricks endpoint
"""
import json
import random
from typing import Dict, Optional
from datetime import datetime, timedelta
import config

# Import Databricks SDK only if not in demo mode
if not config.DEMO_MODE and config.DATABRICKS_TOKEN:
    try:
        from databricks.sdk import WorkspaceClient
        from databricks.sdk.service.serving import ChatMessage, ChatMessageRole
    except ImportError:
        print("Databricks SDK not available. Falling back to demo mode.")


class LLMParserService:
    """Service for parsing transcribed text into structured PM records using LLM"""
    
    def __init__(self):
        self.demo_mode = config.DEMO_MODE
        self.endpoint = config.LLM_ENDPOINT
        self.model_name = config.LLM_MODEL_NAME
        
        # Initialize Databricks client if not in demo mode
        if not self.demo_mode and config.DATABRICKS_HOST and config.DATABRICKS_TOKEN:
            try:
                self.client = WorkspaceClient(
                    host=config.DATABRICKS_HOST,
                    token=config.DATABRICKS_TOKEN
                )
            except:
                print("Failed to initialize Databricks client. Using demo mode.")
                self.demo_mode = True
        else:
            self.client = None
    
    def parse_transcription(self, transcription: str) -> Dict:
        """
        Parse transcribed text into structured PM record
        
        Args:
            transcription: Transcribed maintenance note
        
        Returns:
            Structured PM record dictionary
        """
        if self.demo_mode or not self.client:
            return self._parse_with_mock(transcription)
        
        try:
            return self._parse_with_databricks(transcription)
        except Exception as e:
            print(f"LLM parsing error: {e}. Falling back to mock parser.")
            return self._parse_with_mock(transcription)
    
    def _parse_with_databricks(self, transcription: str) -> Dict:
        """Parse using Databricks Foundation Model"""
        prompt = self._create_parsing_prompt(transcription)
        
        # Call Databricks Model Serving endpoint
        response = self.client.serving_endpoints.query(
            name=self.endpoint.replace("/serving-endpoints/", ""),
            messages=[
                ChatMessage(role=ChatMessageRole.SYSTEM, content=self._get_system_prompt()),
                ChatMessage(role=ChatMessageRole.USER, content=prompt)
            ],
            temperature=0.1,
            max_tokens=1000
        )
        
        # Extract and parse JSON from response
        content = response.choices[0].message.content
        return self._extract_json_from_response(content)
    
    def _parse_with_mock(self, transcription: str) -> Dict:
        """Parse using simple rule-based extraction for demo"""
        # Extract key information using keywords
        text_lower = transcription.lower()
        
        # Determine priority
        if "critical" in text_lower or "emergency" in text_lower:
            priority = "Critical"
        elif "high" in text_lower or "urgent" in text_lower:
            priority = "High"
        elif "low" in text_lower:
            priority = "Low"
        else:
            priority = "Medium"
        
        # Extract asset information
        asset_id = self._extract_asset_id(transcription)
        asset_name = self._extract_asset_name(transcription)
        
        # Extract PM subtype from context
        pm_subtype = self._extract_pm_subtype(transcription)
        
        # Extract time estimates
        estimated_hours = self._extract_hours(transcription)
        
        # Extract due date
        due_days = self._extract_due_days(transcription)
        due_date = (datetime.now() + timedelta(days=due_days)).strftime("%Y-%m-%d")
        
        # Extract parts
        parts_required = self._extract_parts(transcription)
        
        # Extract run hours if mentioned
        run_hours = self._extract_run_hours(transcription)
        
        # Extract safety and inspection details
        visual_inspection = self._extract_inspection_findings(transcription)
        measurements = self._extract_measurements(transcription)
        damage_codes = self._extract_damage_codes(transcription)
        
        # Determine if follow-up is needed
        follow_up_required = any(keyword in text_lower for keyword in 
                                 ["recommend", "monitor", "schedule", "vibration analysis", "follow up", "next cycle", "next shutdown"])
        
        # Extract recommendations
        recommendations = self._extract_recommendations(transcription)
        
        # Create description (first sentence or up to 100 chars)
        description = transcription.split('.')[0][:100]
        if len(transcription.split('.')[0]) > 100:
            description += "..."
        
        return {
            "asset_id": asset_id,
            "asset_name": asset_name,
            "description": description,
            "pm_subtype": pm_subtype,
            "priority": priority,
            "estimated_hours": estimated_hours,
            "due_date": due_date,
            "parts_required": parts_required,
            "notes": transcription,
            "status": "In Progress",  # Changed from "Open" since they're actively documenting
            "created_by": "Voice Input",
            "created_date": datetime.now().strftime("%Y-%m-%d"),
            
            # Workflow-specific fields
            "run_hours": run_hours,
            "job_plan_reference": f"JP-{asset_id.split('-')[0]}-001" if '-' in asset_id else "JP-GENERAL-001",
            "safety_review_completed": True,  # Assume completed if documenting
            "lockout_tagout_required": "pump" in text_lower or "valve" in text_lower or "isolated" in text_lower,
            "hot_work_permit_required": "weld" in text_lower or "hot work" in text_lower,
            
            "visual_inspection": visual_inspection,
            "measurements": measurements,
            "damage_codes": damage_codes,
            
            "follow_up_required": follow_up_required,
            "follow_up_cm_number": None,
            "recommendations": recommendations,
            
            "completed_by": "Voice Input" if "complete" in text_lower or "back in service" in text_lower else None,
            "completion_date": datetime.now().strftime("%Y-%m-%d") if "complete" in text_lower or "back in service" in text_lower else None,
        }
    
    def _extract_asset_id(self, text: str) -> str:
        """Extract asset ID from text"""
        # Look for patterns like PIPE-XXX-#### or PUMP-XX-####
        import re
        patterns = [
            r'(PIPE-[A-Z]+-\d+)',
            r'(PUMP-[A-Z]+-\d+)',
            r'(VALVE-[A-Z]+-\d+)',
            r'(COMP-[A-Z]+-\d+)',
            r'(METER-[A-Z]+-\d+)',
            r'(TANK-[A-Z]+-\d+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).upper()
        
        # Default fallback
        asset_types = ["PIPE", "PUMP", "VALVE", "COMP", "METER", "TANK"]
        asset_codes = ["NGL", "CRD", "BT", "ISO", "GS", "FL", "ST"]
        return f"{random.choice(asset_types)}-{random.choice(asset_codes)}-{random.randint(1000, 9999)}"
    
    def _extract_asset_name(self, text: str) -> str:
        """Extract or generate asset name"""
        text_lower = text.lower()
        
        # Check for specific asset types mentioned
        if "pipeline" in text_lower:
            if "natural gas" in text_lower or "ngl" in text_lower:
                segment = random.randint(40, 60)
                return f"Natural Gas Liquids Pipeline - Segment {segment}"
            elif "crude" in text_lower:
                segment = random.randint(70, 90)
                return f"Crude Oil Pipeline - Segment {segment}"
            else:
                segment = random.randint(10, 100)
                return f"Pipeline - Segment {segment}"
        elif "pump" in text_lower or "station" in text_lower:
            station = random.randint(30, 70)
            return f"Booster Pump Station #{station}"
        elif "valve" in text_lower:
            station = random.randint(80, 95)
            return f"Isolation Valve - Station {station}"
        elif "compressor" in text_lower:
            station = random.randint(50, 65)
            return f"Gas Compressor Station #{station}"
        elif "meter" in text_lower or "flow" in text_lower:
            station = random.randint(10, 25)
            return f"Flow Meter Station #{station}"
        else:
            return "Pipeline Asset - TBD"
    
    def _extract_hours(self, text: str) -> float:
        """Extract estimated hours from text"""
        import re
        # Look for patterns like "6 hours", "4 hrs", "10 h"
        patterns = [
            r'(\d+)\s*hours?',
            r'(\d+)\s*hrs?',
            r'(\d+)\s*h\b'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                return float(match.group(1))
        
        # Default based on priority keywords
        if "critical" in text.lower() or "emergency" in text.lower():
            return 10.0
        elif "routine" in text.lower():
            return 4.0
        else:
            return 6.0
    
    def _extract_due_days(self, text: str) -> int:
        """Extract due date in days from text"""
        import re
        text_lower = text.lower()
        
        # Look for explicit day mentions
        patterns = [
            r'(\d+)\s*days?',
            r'within\s+(\d+)',
            r'next\s+(\d+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text_lower)
            if match:
                return int(match.group(1))
        
        # Default based on priority
        if "critical" in text_lower or "emergency" in text_lower:
            return 2
        elif "high" in text_lower:
            return 7
        elif "low" in text_lower:
            return 30
        else:
            return 14
    
    def _extract_parts(self, text: str) -> list:
        """Extract parts/equipment needed from text"""
        text_lower = text.lower()
        parts = []
        
        # Common parts keywords
        parts_keywords = {
            "valve": "Valve repair kit",
            "seal": "Replacement seals",
            "bearing": "Bearing assembly",
            "grease": "Lubrication grease",
            "chevron cr": "Chevron CR1/CR12 Grease",
            "lubricant": "Industrial lubricant",
            "hydraulic": "Hydraulic fluid",
            "pressure test": "Pressure testing equipment",
            "calibration": "Calibration equipment",
            "alignment": "Alignment tools",
            "laser": "Laser alignment tools",
            "inspection": "Inspection equipment",
            "filter": "Air filters",
            "anode": "Anode replacement",
            "electrode": "Reference electrodes",
            "test lead": "Test leads",
        }
        
        for keyword, part in parts_keywords.items():
            if keyword in text_lower and part not in parts:
                parts.append(part)
        
        # Return default if none found
        if not parts:
            parts = ["Standard maintenance supplies"]
        
        return parts
    
    def _extract_pm_subtype(self, text: str) -> str:
        """Extract PM subtype from text"""
        text_lower = text.lower()
        
        # Common PM subtypes from actual field workflow
        subtypes = {
            "alignment": "Alignment Check",
            "vibration": "Vibration Analysis",
            "filter": "Air Filter Inspection",
            "bearing": "Bearing Inspection & Lubrication",
            "lubrication": "Bearing Inspection & Lubrication",
            "seal": "Seal Inspection",
            "cleaning": "Equipment Cleaning",
            "wash": "Compressor Water Wash",
            "calibration": "Calibration & Testing",
            "inspection": "Visual Inspection",
            "screen": "Screen & Duct Inspection",
            "cathodic": "Cathodic Protection",
            "rectifier": "Rectifier Inspection",
        }
        
        for keyword, subtype in subtypes.items():
            if keyword in text_lower:
                return subtype
        
        return "General Preventive Maintenance"
    
    def _extract_run_hours(self, text: str) -> Optional[int]:
        """Extract accumulated run hours from text"""
        import re
        patterns = [
            r'(\d+)\s*run\s*hours?',
            r'(\d+)\s*hours?\s*runtime',
            r'runtime\s+(\d+)',
            r'run\s*hours?\s+(?:are|is)\s+(\d+)',
            r'at\s+(\d+)\s+hours',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                return int(match.group(1))
        
        return None
    
    def _extract_inspection_findings(self, text: str) -> Dict:
        """Extract visual inspection findings"""
        text_lower = text.lower()
        
        # Check for leaks
        leaks_noted = False
        if "no leak" in text_lower or "seal area looks dry" in text_lower or "dry" in text_lower:
            leaks_noted = False
        elif "leak" in text_lower:
            leaks_noted = True
        else:
            leaks_noted = None
        
        # Check for abnormal noise
        noise_abnormal = False
        if "no unusual noise" in text_lower or "noise normal" in text_lower:
            noise_abnormal = False
        elif "noise" in text_lower and ("abnormal" in text_lower or "unusual" in text_lower or "loud" in text_lower):
            noise_abnormal = True
        else:
            noise_abnormal = None
        
        # Check for vibration issues
        vibration_abnormal = False
        if "no vibration" in text_lower or "no unusual vibration" in text_lower:
            vibration_abnormal = False
        elif "vibration" in text_lower and ("high" in text_lower or "abnormal" in text_lower or "elevated" in text_lower or "slight" in text_lower):
            vibration_abnormal = True
        else:
            vibration_abnormal = None
        
        # Check housekeeping status
        housekeeping_status = None
        if "housekeeping" in text_lower:
            if "good" in text_lower or "clean" in text_lower:
                housekeeping_status = "Good"
            elif "acceptable" in text_lower or "okay" in text_lower:
                housekeeping_status = "Acceptable"
            else:
                housekeeping_status = "Needs attention"
        
        return {
            "leaks_noted": leaks_noted,
            "noise_abnormal": noise_abnormal,
            "vibration_abnormal": vibration_abnormal,
            "housekeeping_status": housekeeping_status
        }
    
    def _extract_measurements(self, text: str) -> Dict:
        """Extract measurements from text"""
        import re
        measurements = {}
        text_lower = text.lower()
        
        # Look for common measurement patterns
        # Vibration: "vibration 2.5 mm/s" or "2.5mm/s vibration"
        vib_match = re.search(r'(\d+\.?\d*)\s*mm[\/\\]s', text_lower)
        if vib_match:
            measurements["vibration_mm_s"] = float(vib_match.group(1))
        
        # Misalignment: "0.8 mils"
        mis_match = re.search(r'(\d+\.?\d*)\s*mils?', text_lower)
        if mis_match:
            measurements["misalignment_mils"] = float(mis_match.group(1))
        
        # Temperature: "45°C" or "45 degrees" or "45 degrees Celsius"
        temp_match = re.search(r'(\d+)\s*(?:°c|degrees?\s*c|degrees?\s*celsius)', text_lower)
        if temp_match:
            measurements["temperature_c"] = float(temp_match.group(1))
        
        # Pressure: "150 psi" or "4.2 inches"
        pressure_match = re.search(r'(\d+\.?\d*)\s*psi', text_lower)
        if pressure_match:
            measurements["pressure_psi"] = float(pressure_match.group(1))
        
        # Differential pressure: "4.2 inches water column"
        diff_pressure_match = re.search(r'(\d+\.?\d*)\s*inches?\s*(?:water|w\.?c\.?)', text_lower)
        if diff_pressure_match:
            measurements["differential_pressure_inches"] = float(diff_pressure_match.group(1))
        
        return measurements
    
    def _extract_damage_codes(self, text: str) -> list:
        """Extract damage codes/unplanned findings"""
        text_lower = text.lower()
        damage_codes = []
        
        # Common damage indicators
        damage_keywords = {
            "leak": "LEAK",
            "crack": "CRACK",
            "corrosion": "CORR",
            "wear": "WEAR",
            "vibration": "VIBR",
            "noise": "NOISE",
            "misalignment": "MISAL",
            "overheating": "OHEAT",
            "dust loading": "DUST",
            "debris": "DEBRIS",
            "deterioration": "DETER",
        }
        
        for keyword, code in damage_keywords.items():
            if keyword in text_lower and code not in damage_codes:
                # Only add if it's indicating a problem
                if any(problem_word in text_lower for problem_word in ["found", "noted", "detected", "observed", "elevated", "moderate", "high"]):
                    damage_codes.append(code)
        
        return damage_codes
    
    def _extract_recommendations(self, text: str) -> str:
        """Extract recommendations from text"""
        text_lower = text.lower()
        
        # Look for recommendation keywords
        rec_keywords = ["recommend", "suggest", "should", "need to", "consider", "schedule"]
        
        sentences = text.split('.')
        recommendations = []
        
        for sentence in sentences:
            if any(keyword in sentence.lower() for keyword in rec_keywords):
                # Clean up and add the recommendation
                rec = sentence.strip()
                if rec and len(rec) > 10:  # Filter out very short fragments
                    recommendations.append(rec)
        
        return '. '.join(recommendations) if recommendations else ""
    
    def _get_system_prompt(self) -> str:
        """Get system prompt for LLM"""
        return """You are an expert maintenance coordinator for pipeline infrastructure.
Your task is to parse maintenance voice notes into structured PM (Preventive Maintenance) records.

Extract the following information:
- asset_id: Equipment identifier (e.g., PIPE-NGL-4523)
- asset_name: Full equipment name
- description: Brief maintenance description
- priority: Low, Medium, High, or Critical
- estimated_hours: Time required for maintenance
- due_date: When maintenance should be completed (YYYY-MM-DD format)
- parts_required: List of parts/equipment needed
- notes: Additional notes or full transcription

Return ONLY valid JSON with these fields. No additional text."""
    
    def _create_parsing_prompt(self, transcription: str) -> str:
        """Create parsing prompt for LLM"""
        return f"""Parse the following maintenance voice note into a structured PM record:

"{transcription}"

Return a JSON object with: asset_id, asset_name, description, priority, estimated_hours, due_date, parts_required (array), and notes."""
    
    def _extract_json_from_response(self, response: str) -> Dict:
        """Extract JSON object from LLM response"""
        try:
            # Try to find JSON in response
            start = response.find('{')
            end = response.rfind('}') + 1
            if start >= 0 and end > start:
                json_str = response[start:end]
                return json.loads(json_str)
            else:
                # Try parsing entire response
                return json.loads(response)
        except json.JSONDecodeError:
            print(f"Failed to parse JSON from response: {response}")
            raise


# Global instance
llm_parser = LLMParserService()

