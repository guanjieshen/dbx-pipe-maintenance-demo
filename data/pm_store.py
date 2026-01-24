"""
In-memory PM (Preventive Maintenance) record storage
"""
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import threading

class PMStore:
    """Thread-safe in-memory storage for PM records"""
    
    def __init__(self):
        self._records: Dict[str, Dict] = {}
        self._lock = threading.Lock()
        self._counter = 1
        self._seed_data()
    
    def _seed_data(self):
        """Populate with sample PM records for demo"""
        today = datetime.now()
        
        sample_records = [
            {
                "pm_number": "PM-100000",
                "source": "Maximo",
                "asset_id": "PUMP-LEW-201A",
                "asset_name": "Lewiston Station - Main Line Pump P-201A",
                "description": "Quarterly bearing lubrication and inspection",
                "pm_subtype": "Bearing Inspection & Lubrication",
                "priority": "Medium",
                "status": "Open",
                "due_date": today.strftime("%Y-%m-%d"),
                "assigned_to": "Guanjie Shen",
                "created_by": "Operations Supervisor",
                "created_date": (today - timedelta(days=2)).strftime("%Y-%m-%d"),
                "estimated_hours": 2.0,
                "parts_required": ["Chevron CR1/CR12 Grease", "Inspection equipment"],
                "notes": "Part of daily route. Coordinate with Lewiston operations.",
                "run_hours": 8450,
                "job_plan_reference": "JP-PUMP-001",
                "safety_review_completed": False,
                "lockout_tagout_required": True,
                "hot_work_permit_required": False,
                "visual_inspection": {
                    "leaks_noted": None,
                    "noise_abnormal": None,
                    "vibration_abnormal": None,
                    "housekeeping_status": None
                },
                "measurements": {},
                "damage_codes": [],
                "follow_up_required": False,
                "follow_up_cm_number": None,
                "recommendations": "",
                "completed_by": None,
                "completion_date": None,
                "voice_recordings": [],  # Array of voice recording objects
                "voice_summary": None  # AI-generated summary object
            },
            {
                "pm_number": "PM-100001",
                "source": "Maximo",
                "asset_id": "VALVE-LEW-89",
                "asset_name": "Lewiston Station - Main Isolation Valve MIV-89",
                "description": "Monthly valve inspection and cycle test",
                "pm_subtype": "Valve Inspection",
                "priority": "Medium",
                "status": "Open",
                "due_date": today.strftime("%Y-%m-%d"),
                "assigned_to": "Guanjie Shen",
                "created_by": "Operations Supervisor",
                "created_date": (today - timedelta(days=5)).strftime("%Y-%m-%d"),
                "estimated_hours": 1.5,
                "parts_required": ["Valve inspection checklist", "Torque wrench"],
                "notes": "Same location as pump PM. Check actuator operation.",
                "run_hours": None,
                "job_plan_reference": "JP-VALVE-002",
                "safety_review_completed": False,
                "lockout_tagout_required": False,
                "hot_work_permit_required": False,
                "visual_inspection": {
                    "leaks_noted": None,
                    "noise_abnormal": None,
                    "vibration_abnormal": None,
                    "housekeeping_status": None
                },
                "measurements": {},
                "damage_codes": [],
                "follow_up_required": False,
                "follow_up_cm_number": None,
                "recommendations": "",
                "completed_by": None,
                "completion_date": None,
                "voice_recordings": [],  # Array of voice recording objects
                "voice_summary": None  # AI-generated summary object
            },
            {
                "pm_number": "PM-100002",
                "source": "Maximo",
                "asset_id": "METER-LEW-12",
                "asset_name": "Lewiston Station - Flow Meter FM-12",
                "description": "Quarterly flow meter calibration verification",
                "pm_subtype": "Calibration & Testing",
                "priority": "Medium",
                "status": "Open",
                "due_date": today.strftime("%Y-%m-%d"),
                "assigned_to": "Guanjie Shen",
                "created_by": "Operations Supervisor",
                "created_date": (today - timedelta(days=10)).strftime("%Y-%m-%d"),
                "estimated_hours": 1.0,
                "parts_required": ["Calibration equipment", "Test fluids"],
                "notes": "Part of Lewiston daily route. Quick calibration check.",
                "run_hours": None,
                "job_plan_reference": "JP-METER-003",
                "safety_review_completed": False,
                "lockout_tagout_required": False,
                "hot_work_permit_required": False,
                "visual_inspection": {
                    "leaks_noted": None,
                    "noise_abnormal": None,
                    "vibration_abnormal": None,
                    "housekeeping_status": None
                },
                "measurements": {},
                "damage_codes": [],
                "follow_up_required": False,
                "follow_up_cm_number": None,
                "recommendations": "",
                "completed_by": None,
                "completion_date": None,
                "voice_recordings": [],  # Array of voice recording objects
                "voice_summary": None  # AI-generated summary object
            },
            {
                "pm_number": "PM-100003",
                "asset_id": "LINE5-STRAITS-01",
                "asset_name": "Line 5 Straits of Mackinac Crossing",
                "description": "Underwater pipeline inspection and integrity assessment",
                "priority": "Critical",
                "status": "Open",
                "due_date": (today + timedelta(days=7)).strftime("%Y-%m-%d"),
                "created_by": "Robert Chen",
                "created_date": (today - timedelta(days=1)).strftime("%Y-%m-%d"),
                "estimated_hours": 16.0,
                "parts_required": ["ROV equipment", "Inspection sensors"],
                "notes": "Critical infrastructure - environmentally sensitive area"
            },
            {
                "pm_number": "PM-100004",
                "asset_id": "METER-FL-1203",
                "asset_name": "Flow Meter Station #12",
                "description": "Monthly flow meter accuracy verification",
                "priority": "Low",
                "status": "Open",
                "due_date": (today + timedelta(days=45)).strftime("%Y-%m-%d"),
                "created_by": "David Wilson",
                "created_date": today.strftime("%Y-%m-%d"),
                "estimated_hours": 3.0,
                "parts_required": ["Calibration fluid"],
                "notes": "Standard monthly check"
            },
            {
                "pm_number": "PM-100005",
                "asset_id": "VALVE-ISO-8912",
                "asset_name": "Main Isolation Valve - Station 89",
                "description": "Emergency shutdown valve functionality test",
                "priority": "Critical",
                "status": "In Progress",
                "due_date": (today + timedelta(days=2)).strftime("%Y-%m-%d"),
                "created_by": "Lisa Anderson",
                "created_date": (today - timedelta(days=7)).strftime("%Y-%m-%d"),
                "estimated_hours": 10.0,
                "parts_required": ["Hydraulic fluid", "Actuator seals"],
                "notes": "Full system shutdown required. Coordinated with operations."
            },
            {
                "pm_number": "PM-100006",
                "asset_id": "PIPE-CRD-7822",
                "asset_name": "Crude Oil Pipeline - Segment 79",
                "description": "Bi-annual pipeline integrity assessment",
                "priority": "High",
                "status": "Open",
                "due_date": (today + timedelta(days=60)).strftime("%Y-%m-%d"),
                "created_by": "Robert Brown",
                "created_date": (today - timedelta(days=3)).strftime("%Y-%m-%d"),
                "estimated_hours": 16.0,
                "parts_required": ["Smart pig", "Retrieval equipment"],
                "notes": "Requires inline inspection tool and data analysis"
            },
            {
                "pm_number": "PM-100007",
                "asset_id": "COMP-GS-5601",
                "asset_name": "Gas Compressor Station #56",
                "description": "Compressor vibration analysis and alignment",
                "priority": "Medium",
                "status": "Completed",
                "due_date": (today - timedelta(days=5)).strftime("%Y-%m-%d"),
                "created_by": "Jennifer Lee",
                "created_date": (today - timedelta(days=15)).strftime("%Y-%m-%d"),
                "estimated_hours": 12.0,
                "parts_required": ["Alignment tools", "Vibration sensors"],
                "notes": "Minor alignment adjustment made. Within tolerance."
            },
            {
                "pm_number": "PM-100008",
                "asset_id": "TANK-ST-4401",
                "asset_name": "Storage Tank #44",
                "description": "Annual tank floor and coating inspection",
                "priority": "Medium",
                "status": "Open",
                "due_date": (today + timedelta(days=90)).strftime("%Y-%m-%d"),
                "created_by": "Michael Garcia",
                "created_date": today.strftime("%Y-%m-%d"),
                "estimated_hours": 20.0,
                "parts_required": ["Inspection camera", "Coating repair materials"],
                "notes": "Tank must be drained and cleaned prior to inspection"
            },
            {
                "pm_number": "PM-100009",
                "asset_id": "PIPE-NGL-4525",
                "asset_name": "Natural Gas Liquids Pipeline - Segment 47",
                "description": "Leak detection system sensor calibration",
                "priority": "High",
                "status": "In Progress",
                "due_date": (today + timedelta(days=10)).strftime("%Y-%m-%d"),
                "created_by": "Amanda White",
                "created_date": (today - timedelta(days=4)).strftime("%Y-%m-%d"),
                "estimated_hours": 7.0,
                "parts_required": ["Test gases", "Sensor cleaning supplies"],
                "notes": "Critical safety system - must maintain operational status"
            },
            {
                "pm_number": "PM-100010",
                "asset_id": "PUMP-BT-3402",
                "asset_name": "Booster Pump Station #35",
                "description": "Motor electrical testing and thermography",
                "priority": "Low",
                "status": "Open",
                "due_date": (today + timedelta(days=75)).strftime("%Y-%m-%d"),
                "created_by": "Daniel Martinez",
                "created_date": (today - timedelta(days=1)).strftime("%Y-%m-%d"),
                "estimated_hours": 5.0,
                "parts_required": ["Megohmmeter", "Thermal camera"],
                "notes": "Schedule during low demand period"
            },
            {
                "pm_number": "PM-100011",
                "asset_id": "SCADA-HMI-01",
                "asset_name": "SCADA Control System - Main HMI",
                "description": "Quarterly SCADA system backup and update",
                "priority": "Critical",
                "status": "Open",
                "due_date": (today + timedelta(days=5)).strftime("%Y-%m-%d"),
                "created_by": "Karen Thompson",
                "created_date": today.strftime("%Y-%m-%d"),
                "estimated_hours": 4.0,
                "parts_required": ["Backup media", "Software licenses"],
                "notes": "Coordinate with IT for cybersecurity updates"
            }
        ]
        
        for record in sample_records:
            self._records[record["pm_number"]] = record
        
        self._counter = 100012  # Next PM will be PM-100012
    
    def get_all_records(self) -> List[Dict]:
        """Get all PM records"""
        with self._lock:
            return list(self._records.values())
    
    def get_record(self, pm_number: str) -> Optional[Dict]:
        """Get a specific PM record by PM number"""
        with self._lock:
            return self._records.get(pm_number)
    
    def add_record(self, record: Dict) -> str:
        """Add a new PM record. Returns the PM number."""
        with self._lock:
            # Generate PM number if not provided
            if "pm_number" not in record or not record["pm_number"]:
                record["pm_number"] = f"PM-{self._counter}"
                self._counter += 1
            
            # Set creation date if not provided
            if "created_date" not in record:
                record["created_date"] = datetime.now().strftime("%Y-%m-%d")
            
            # Set default status if not provided
            if "status" not in record:
                record["status"] = "Open"
            
            # Set default assigned_to if not provided
            if "assigned_to" not in record:
                record["assigned_to"] = None
            
            # Set default source if not provided
            if "source" not in record:
                record["source"] = "Maximo"
            
            # Set default voice recordings array if not provided
            if "voice_recordings" not in record:
                record["voice_recordings"] = []
            
            # Set default voice summary if not provided
            if "voice_summary" not in record:
                record["voice_summary"] = None
            
            # Set default workflow fields if not provided
            if "pm_subtype" not in record:
                record["pm_subtype"] = "General Preventive Maintenance"
            if "run_hours" not in record:
                record["run_hours"] = None
            if "job_plan_reference" not in record:
                record["job_plan_reference"] = None
            if "safety_review_completed" not in record:
                record["safety_review_completed"] = False
            if "lockout_tagout_required" not in record:
                record["lockout_tagout_required"] = False
            if "hot_work_permit_required" not in record:
                record["hot_work_permit_required"] = False
            if "visual_inspection" not in record:
                record["visual_inspection"] = {
                    "leaks_noted": None,
                    "noise_abnormal": None,
                    "vibration_abnormal": None,
                    "housekeeping_status": None
                }
            if "measurements" not in record:
                record["measurements"] = {}
            if "damage_codes" not in record:
                record["damage_codes"] = []
            if "follow_up_required" not in record:
                record["follow_up_required"] = False
            if "follow_up_cm_number" not in record:
                record["follow_up_cm_number"] = None
            if "recommendations" not in record:
                record["recommendations"] = ""
            if "completed_by" not in record:
                record["completed_by"] = None
            if "completion_date" not in record:
                record["completion_date"] = None
            
            pm_number = record["pm_number"]
            self._records[pm_number] = record
            return pm_number
    
    def update_record(self, pm_number: str, updates: Dict) -> bool:
        """Update an existing PM record. Returns True if successful."""
        with self._lock:
            if pm_number not in self._records:
                return False
            self._records[pm_number].update(updates)
            return True
    
    def delete_record(self, pm_number: str) -> bool:
        """Delete a PM record. Returns True if successful."""
        with self._lock:
            if pm_number in self._records:
                del self._records[pm_number]
                return True
            return False
    
    def get_statistics(self) -> Dict:
        """Get statistics about PM records"""
        with self._lock:
            total = len(self._records)
            by_status = {"Open": 0, "In Progress": 0, "Completed": 0}
            by_priority = {"Low": 0, "Medium": 0, "High": 0, "Critical": 0}
            
            today = datetime.now().date()
            overdue = 0
            unique_states = set()
            
            for record in self._records.values():
                status = record.get("status", "Open")
                priority = record.get("priority", "Medium")
                due_date_str = record.get("due_date", "")
                
                if status in by_status:
                    by_status[status] += 1
                
                if priority in by_priority:
                    by_priority[priority] += 1
                
                # Check if overdue
                if due_date_str and status != "Completed":
                    try:
                        due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
                        if due_date < today:
                            overdue += 1
                    except ValueError:
                        pass
            
            # Calculate unique states from geographic data
            from data.pipeline_geography import PM_GEOGRAPHIC_DATA
            pm_numbers = set(self._records.keys())
            for geo_data in PM_GEOGRAPHIC_DATA:
                if geo_data["pm_number"] in pm_numbers:
                    unique_states.add(geo_data["state"])
            
            return {
                "total": total,
                "by_status": by_status,
                "by_priority": by_priority,
                "overdue": overdue,
                "unique_states": len(unique_states)
            }


# Global instance
pm_store = PMStore()

