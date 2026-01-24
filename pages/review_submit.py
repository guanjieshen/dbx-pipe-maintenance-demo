"""
Review and Submit Page - Review and edit AI-parsed PM record
"""
from dash import html, dcc, callback, Input, Output, State
import dash_bootstrap_components as dbc
from data.pm_store import pm_store
from datetime import datetime


# Global store for temporary PM data (in a real app, use session storage)
_temp_pm_data = {}


def set_temp_pm_data(data):
    """Set temporary PM data for review"""
    global _temp_pm_data
    _temp_pm_data = data


def get_temp_pm_data():
    """Get temporary PM data"""
    global _temp_pm_data
    return _temp_pm_data


def layout():
    """Review and submit page layout"""
    # Get temporary PM data from voice recording page
    pm_data = get_temp_pm_data()
    
    if not pm_data or 'pm_record' not in pm_data:
        # No data to review - redirect to voice recording
        return html.Div([
            dbc.Container([
                dbc.Row([
                    dbc.Col([
                        dbc.Alert([
                            html.I(className="fas fa-exclamation-circle me-2"),
                            html.Strong("No PM data to review. "),
                            "Please create a PM using voice recording first."
                        ], color="warning"),
                        dbc.Button(
                            [html.I(className="fas fa-microphone me-2"), "Go to Voice Recording"],
                            href="/voice",
                            color="primary"
                        )
                    ], className="text-center py-5")
                ])
            ])
        ], className="container-fluid py-4")
    
    pm_record = pm_data.get('pm_record', {})
    transcription = pm_data.get('transcription', '')
    
    return html.Div([
        # Header
        dbc.Row([
            dbc.Col([
                html.H2([
                    html.I(className="fas fa-edit me-3"),
                    "Review & Submit PM"
                ], className="page-title mb-2"),
                html.P(
                    "Review the AI-generated PM details, make any necessary edits, and submit",
                    className="text-muted mb-4"
                )
            ])
        ]),
        
        # Original Transcription
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.I(className="fas fa-quote-left me-2"),
                        html.Strong("Original Voice Note")
                    ]),
                    dbc.CardBody([
                        html.P(transcription, className="mb-0", style={"whiteSpace": "pre-wrap"})
                    ])
                ], className="mb-4 shadow-sm")
            ])
        ]),
        
        # Editable PM Form
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.I(className="fas fa-clipboard-check me-2"),
                        html.Strong("PM Record Details"),
                        html.Span(" - Edit as needed", className="text-muted small ms-2")
                    ]),
                    dbc.CardBody([
                        dbc.Form([
                            # Asset Information
                            html.H5([
                                html.I(className="fas fa-industry me-2"),
                                "Asset Information"
                            ], className="mb-3 text-primary"),
                            
                            dbc.Row([
                                dbc.Col([
                                    dbc.Label("Asset ID", className="fw-bold"),
                                    dbc.Input(
                                        id="asset-id-input",
                                        type="text",
                                        value=pm_record.get('asset_id', ''),
                                        placeholder="e.g., PIPE-NGL-4523"
                                    )
                                ], width=6),
                                dbc.Col([
                                    dbc.Label("Asset Name", className="fw-bold"),
                                    dbc.Input(
                                        id="asset-name-input",
                                        type="text",
                                        value=pm_record.get('asset_name', ''),
                                        placeholder="Full asset name"
                                    )
                                ], width=6)
                            ], className="mb-3"),
                            
                            # Description
                            html.H5([
                                html.I(className="fas fa-align-left me-2"),
                                "Maintenance Details"
                            ], className="mb-3 mt-4 text-primary"),
                            
                            dbc.Row([
                                dbc.Col([
                                    dbc.Label("Description", className="fw-bold"),
                                    dbc.Textarea(
                                        id="description-input",
                                        value=pm_record.get('description', ''),
                                        placeholder="Brief description of maintenance work",
                                        style={"height": "100px"}
                                    )
                                ])
                            ], className="mb-3"),
                            
                            dbc.Row([
                                dbc.Col([
                                    dbc.Label("Priority", className="fw-bold"),
                                    dbc.Select(
                                        id="priority-input",
                                        options=[
                                            {"label": "Low", "value": "Low"},
                                            {"label": "Medium", "value": "Medium"},
                                            {"label": "High", "value": "High"},
                                            {"label": "Critical", "value": "Critical"}
                                        ],
                                        value=pm_record.get('priority', 'Medium')
                                    )
                                ], width=6),
                                dbc.Col([
                                    dbc.Label("Status", className="fw-bold"),
                                    dbc.Select(
                                        id="status-input",
                                        options=[
                                            {"label": "Open", "value": "Open"},
                                            {"label": "In Progress", "value": "In Progress"},
                                            {"label": "Completed", "value": "Completed"}
                                        ],
                                        value=pm_record.get('status', 'Open')
                                    )
                                ], width=6)
                            ], className="mb-3"),
                            
                            # Scheduling
                            html.H5([
                                html.I(className="fas fa-calendar-alt me-2"),
                                "Scheduling"
                            ], className="mb-3 mt-4 text-primary"),
                            
                            dbc.Row([
                                dbc.Col([
                                    dbc.Label("Due Date", className="fw-bold"),
                                    dbc.Input(
                                        id="due-date-input",
                                        type="date",
                                        value=pm_record.get('due_date', '')
                                    )
                                ], width=6),
                                dbc.Col([
                                    dbc.Label("Estimated Hours", className="fw-bold"),
                                    dbc.Input(
                                        id="estimated-hours-input",
                                        type="number",
                                        value=pm_record.get('estimated_hours', 0),
                                        min=0,
                                        step=0.5
                                    )
                                ], width=6)
                            ], className="mb-3"),
                            
                            dbc.Row([
                                dbc.Col([
                                    dbc.Label("Created By", className="fw-bold"),
                                    dbc.Input(
                                        id="created-by-input",
                                        type="text",
                                        value=pm_record.get('created_by', 'Voice Input'),
                                        placeholder="Your name"
                                    )
                                ], width=6)
                            ], className="mb-3"),
                            
                            # Parts and Notes
                            html.H5([
                                html.I(className="fas fa-tools me-2"),
                                "Resources & Notes"
                            ], className="mb-3 mt-4 text-primary"),
                            
                            dbc.Row([
                                dbc.Col([
                                    dbc.Label("Parts Required", className="fw-bold"),
                                    dbc.Textarea(
                                        id="parts-input",
                                        value="\n".join(pm_record.get('parts_required', [])),
                                        placeholder="One part per line",
                                        style={"height": "80px"}
                                    ),
                                    dbc.FormText("Enter each part on a new line")
                                ])
                            ], className="mb-3"),
                            
                            dbc.Row([
                                dbc.Col([
                                    dbc.Label("Additional Notes", className="fw-bold"),
                                    dbc.Textarea(
                                        id="notes-input",
                                        value=pm_record.get('notes', ''),
                                        placeholder="Any additional notes or instructions",
                                        style={"height": "100px"}
                                    )
                                ])
                            ], className="mb-3"),
                        ])
                    ])
                ], className="shadow-sm mb-4")
            ])
        ]),
        
        # Action Buttons
        dbc.Row([
            dbc.Col([
                dbc.Button(
                    [html.I(className="fas fa-arrow-left me-2"), "Back"],
                    href="/voice",
                    color="secondary",
                    outline=True,
                    size="lg",
                    className="me-2"
                ),
                dbc.Button(
                    [html.I(className="fas fa-check me-2"), "Submit PM"],
                    id="submit-pm-button",
                    color="primary",
                    size="lg"
                )
            ], className="text-center mb-4")
        ]),
        
        # Submission Status
        html.Div(id="submission-status"),
        
        # Modal for success confirmation
        dbc.Modal([
            dbc.ModalHeader(dbc.ModalTitle([
                html.I(className="fas fa-check-circle text-success me-2"),
                "PM Created Successfully!"
            ])),
            dbc.ModalBody([
                html.P("Your Preventive Maintenance record has been created.", className="mb-3"),
                html.Div(id="created-pm-number", className="text-center"),
                html.P("What would you like to do next?", className="mt-3 mb-0")
            ]),
            dbc.ModalFooter([
                dbc.Button(
                    [html.I(className="fas fa-list me-2"), "View All PMs"],
                    href="/",
                    color="primary"
                ),
                dbc.Button(
                    [html.I(className="fas fa-microphone me-2"), "Create Another"],
                    href="/voice",
                    color="secondary",
                    outline=True
                )
            ])
        ], id="success-modal", is_open=False, centered=True),
        
    ], className="container-fluid py-4")


@callback(
    [Output("success-modal", "is_open"),
     Output("created-pm-number", "children"),
     Output("submission-status", "children")],
    [Input("submit-pm-button", "n_clicks")],
    [State("asset-id-input", "value"),
     State("asset-name-input", "value"),
     State("description-input", "value"),
     State("priority-input", "value"),
     State("status-input", "value"),
     State("due-date-input", "value"),
     State("estimated-hours-input", "value"),
     State("created-by-input", "value"),
     State("parts-input", "value"),
     State("notes-input", "value")],
    prevent_initial_call=True
)
def submit_pm(n_clicks, asset_id, asset_name, description, priority, status, 
              due_date, estimated_hours, created_by, parts_text, notes):
    """Submit the PM record to the store"""
    if not n_clicks:
        return False, "", html.Div()
    
    # Validate required fields
    if not asset_id or not description:
        error_alert = dbc.Alert([
            html.I(className="fas fa-exclamation-triangle me-2"),
            html.Strong("Validation Error: "),
            "Asset ID and Description are required fields."
        ], color="danger", duration=4000, className="mt-3")
        return False, "", error_alert
    
    # Parse parts from textarea
    parts_required = [p.strip() for p in parts_text.split('\n') if p.strip()]
    
    # Create PM record
    pm_record = {
        "asset_id": asset_id,
        "asset_name": asset_name,
        "description": description,
        "priority": priority,
        "status": status,
        "due_date": due_date,
        "estimated_hours": float(estimated_hours) if estimated_hours else 0.0,
        "created_by": created_by,
        "created_date": datetime.now().strftime("%Y-%m-%d"),
        "parts_required": parts_required,
        "notes": notes
    }
    
    # Add to store
    pm_number = pm_store.add_record(pm_record)
    
    # Create success display
    pm_display = dbc.Card([
        dbc.CardBody([
            html.H3(pm_number, className="text-primary text-center mb-0")
        ])
    ], className="mb-3")
    
    return True, pm_display, html.Div()

