"""
Voice Recording Page - Record and process maintenance notes
"""
from dash import html, dcc, callback, Input, Output, State, clientside_callback, no_update, dash, ALL, ctx
import dash_bootstrap_components as dbc
from services.transcription import transcription_service
from services.llm_parser import llm_parser
from services.audio_storage import audio_storage
from services.voice_summary import voice_summary_service
from data.pm_store import pm_store
from urllib.parse import urlparse, parse_qs
import base64
import json
from datetime import datetime
import config


def create_summary_display(pm_number):
    """Create UI display for AI-generated summary"""
    if not pm_number:
        return html.Div()
    
    pm = pm_store.get_record(pm_number)
    if not pm:
        return html.Div()
    
    recordings = pm.get("voice_recordings", [])
    voice_summary = pm.get("voice_summary")
    
    # If no recordings, show info message
    if not recordings:
        return dbc.Alert([
            html.I(className="fas fa-info-circle me-2"),
            "No recordings to summarize. Add voice notes above first."
        ], color="info", className="text-center")
    
    # If summary exists, display it
    if voice_summary:
        summary_text = voice_summary.get("summary_text", "")
        generated_at = voice_summary.get("generated_at", "")
        recording_count = voice_summary.get("recording_count", 0)
        
        # Format timestamp
        try:
            dt = datetime.fromisoformat(generated_at)
            formatted_time = dt.strftime("%b %d, %Y at %I:%M %p")
        except:
            formatted_time = generated_at
        
        return dbc.Card([
            dbc.CardHeader([
                html.I(className="fas fa-brain me-2"),
                html.Strong("AI Summary & Feedback"),
                html.Small(f" - Generated on {formatted_time}", className="text-muted ms-2")
            ]),
            dbc.CardBody([
                dcc.Markdown(
                    summary_text,
                    className="mb-3",
                    style={
                        "fontSize": "0.95rem",
                        "lineHeight": "1.7"
                    }
                ),
                html.Hr(),
                html.Div([
                    html.Small(f"Based on {recording_count} recording(s)", className="text-muted"),
                    dbc.Button([
                        html.I(className="fas fa-sync-alt me-2"),
                        "Regenerate Summary"
                    ],
                    id="generate-summary-btn",
                    color="secondary",
                    size="sm",
                    outline=True,
                    className="ms-3")
                ], className="d-flex align-items-center")
            ])
        ], className="shadow-sm")
    
    # If no summary, show generate button
    return dbc.Card([
        dbc.CardBody([
            html.P([
                html.I(className="fas fa-robot me-2"),
                f"Generate an AI-powered summary of all {len(recordings)} voice recording(s) for this PM."
            ], className="mb-3 text-center"),
            dbc.Button([
                html.I(className="fas fa-magic me-2"),
                "Generate Summary"
            ],
            id="generate-summary-btn",
            color="primary",
            size="lg",
            className="w-100")
        ])
    ], className="shadow-sm")


def create_feedback_display(pm_number):
    """Create UI for active feedback on summary completeness"""
    if not pm_number:
        return html.Div()
    
    pm = pm_store.get_record(pm_number)
    if not pm:
        return html.Div()
    
    voice_summary = pm.get("voice_summary")
    if not voice_summary:
        return html.Div()
    
    feedback = voice_summary.get("feedback")
    if not feedback:
        # No feedback yet, show placeholder
        return html.Div()
    
    # Check if complete
    if feedback.get("is_complete"):
        # Show completion badge
        return dbc.Alert([
            html.I(className="fas fa-check-circle me-2"),
            html.Strong("All critical PM fields documented!"),
            html.Span(" Your voice notes cover all required information.", className="ms-2")
        ], color="success", className="mt-3")
    
    # Show missing details prompt
    missing_details = feedback.get("missing_details", [])
    prompt_user = feedback.get("prompt_user", "Please add another voice note to complete the documentation.")
    
    return dbc.Card([
        dbc.CardHeader([
            html.I(className="fas fa-exclamation-circle me-2"),
            html.Strong("Additional Details Needed"),
        ], style={"backgroundColor": "#fff3cd", "borderColor": "#ffc107", "color": "#856404"}),
        dbc.CardBody([
            html.P(prompt_user, className="mb-3"),
            html.Div([
                html.Strong("Missing Information:", className="d-block mb-2"),
                html.Ul([
                    html.Li(detail, className="mb-1") for detail in missing_details
                ], className="mb-3")
            ]) if missing_details else html.Div(),
            html.Small([
                html.I(className="fas fa-lightbulb me-1"),
                "Record another voice note above to add these details."
            ], className="text-muted")
        ])
    ], className="shadow-sm mt-3", style={"borderLeft": "4px solid #ffc107"})


def create_recordings_history(recordings, pm_number=None):
    """Create UI display for voice recordings history"""
    if not recordings:
        return dbc.Alert([
            html.I(className="fas fa-info-circle me-2"),
            "No voice recordings yet. Record your first note above!"
        ], color="info", className="text-center")
    
    recording_cards = []
    for idx, recording in enumerate(recordings):
        timestamp = recording.get("timestamp", "Unknown")
        transcription = recording.get("transcription", "No transcription available")
        file_size = recording.get("file_size_mb", 0)
        
        # Format timestamp
        try:
            dt = datetime.fromisoformat(timestamp)
            formatted_time = dt.strftime("%b %d, %Y at %I:%M %p")
        except:
            formatted_time = timestamp
        
        card = dbc.Card([
            dbc.CardBody([
                html.Div([
                    html.Div([
                        html.I(className="fas fa-microphone me-2 text-primary"),
                        html.Strong(f"Recording #{len(recordings) - idx}", className="text-primary")
                    ]),
                    html.Div([
                        html.I(className="fas fa-clock me-2 text-muted"),
                        html.Small(formatted_time, className="text-muted")
                    ])
                ], className="d-flex justify-content-between align-items-center mb-2"),
                
                html.Hr(className="my-2"),
                
                html.P(transcription, className="mb-2", style={"fontSize": "0.95rem", "lineHeight": "1.5"}),
                
                html.Div([
                    html.Div([
                        html.I(className="fas fa-file-audio me-1"),
                        html.Small(f"{file_size:.2f} MB", className="text-muted")
                    ]),
                    html.Div([
                        dbc.Button([
                            html.I(className="fas fa-trash-alt me-1"),
                            "Delete"
                        ], 
                        id={"type": "delete-recording-btn", "index": idx},
                        color="danger",
                        size="sm",
                        outline=True,
                        className="ms-2")
                    ])
                ], className="d-flex justify-content-between align-items-center")
            ])
        ], className="mb-3 shadow-sm")
        
        recording_cards.append(card)
    
    return html.Div(recording_cards)


def layout():
    """Voice recording page layout"""
    return html.Div([
        # Hidden URL location component to capture query parameters
        dcc.Location(id="voice-url", refresh=False),
        
        # Hidden store for selected PM
        dcc.Store(id="selected-pm-store", data=None),
        
        # Header
        dbc.Row([
            dbc.Col([
                html.H2([
                    html.I(className="fas fa-microphone me-3"),
                    "Voice PM Documentation"
                ], className="page-title mb-2"),
                html.P(
                    "Record your maintenance notes for the selected PM",
                    className="text-muted mb-4"
                )
            ])
        ]),
        
        # Selected PM Info Card
        dbc.Row([
            dbc.Col([
                html.Div(id="selected-pm-info")
            ])
        ], className="mb-3"),
        
        # Demo Mode Banner
        dbc.Row([
            dbc.Col([
                dbc.Alert([
                    html.I(className="fas fa-info-circle me-2"),
                    html.Strong("Demo Mode: "),
                    "Using simulated AI responses. Configure endpoints in config to use real models."
                ], color="info", className="demo-banner") if config.DEMO_MODE else html.Div()
            ])
        ]),
        
        # Recording Interface
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        # Recording Status
                        html.Div([
                            html.Div(
                                id="recording-status",
                                children=[
                                    html.I(className="fas fa-circle text-muted me-2"),
                                    html.Span("Ready to Record", className="text-muted")
                                ],
                                className="mb-4 text-center"
                            ),
                            
                            # Audio Recorder Buttons
                            html.Div([
                                dbc.ButtonGroup([
                                    dbc.Button(
                                        [html.I(className="fas fa-microphone me-2"), "Start Recording"],
                                        id="start-record-btn",
                                        color="primary",
                                        size="lg",
                                        style={
                                            "backgroundColor": config.ENBRIDGE_YELLOW,
                                            "borderColor": config.ENBRIDGE_YELLOW,
                                            "color": config.ENBRIDGE_BLACK
                                        }
                                    ),
                                    dbc.Button(
                                        [html.I(className="fas fa-stop me-2"), "Stop Recording"],
                                        id="stop-record-btn",
                                        color="danger",
                                        size="lg",
                                        disabled=True
                                    )
                                ], className="mb-3")
                            ], className="text-center mb-4")
                            
                        ], className="recording-interface")
                    ])
                ], className="shadow-sm")
            ], width=12, lg=6, className="mx-auto")
        ]),
        
        # Processing Status
        dbc.Row([
            dbc.Col([
                html.Div(id="processing-status", className="text-center mt-4")
            ])
        ]),
        
        # Voice Recordings History
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.Hr(className="my-4"),
                    html.H4([
                        html.I(className="fas fa-history me-2"),
                        "Voice Recording History"
                    ], className="mb-3"),
                    html.Div(id="recordings-history")
                ])
            ], width=12, lg=10, className="mx-auto")
        ], className="mt-4"),
        
        # Combined AI Summary & Feedback Section (Single LLM Call)
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.Hr(className="my-4"),
                    html.H4([
                        html.I(className="fas fa-brain me-2"),
                        "AI Summary & Feedback"
                    ], className="mb-3"),
                    html.Div(id="summary-display"),
                    html.Div(id="summary-status", className="mt-3")
                ])
            ], width=12, lg=10, className="mx-auto")
        ], className="mt-4"),
        
        # Hidden elements for state management
        dcc.Interval(id="streaming-poll", interval=500, disabled=True),  # Poll every 500ms
        dcc.Store(id="recording-state", data={"is_recording": False}),
        dcc.Store(id="audio-data-store"),
        dcc.Store(id="audio-upload"),  # Store for audio data from JS
        dcc.Store(id="transcription-store"),
        dcc.Location(id="redirect-to-review", refresh=True)
        
    ], className="container-fluid py-4")


# Callback to display selected PM details, initial recordings, and summary
@callback(
    [Output("selected-pm-info", "children"),
     Output("selected-pm-store", "data"),
     Output("recordings-history", "children"),
     Output("summary-display", "children")],
    [Input("voice-url", "search")]
)
def display_selected_pm(search):
    """Display details of the selected PM from URL query parameter"""
    if not search:
        return html.Div(), None, html.Div(), html.Div()
    
    # Parse query parameters
    parsed = parse_qs(search.lstrip('?'))
    pm_number = parsed.get('pm', [None])[0]
    
    if not pm_number:
        return dbc.Alert([
            html.I(className="fas fa-exclamation-triangle me-2"),
            "No PM selected. Please select a PM from the list page."
        ], color="warning"), None, html.Div(), html.Div()
    
    # Fetch PM details
    pm = pm_store.get_record(pm_number)
    
    if not pm:
        return dbc.Alert([
            html.I(className="fas fa-exclamation-triangle me-2"),
            f"PM {pm_number} not found."
        ], color="warning"), None, html.Div(), html.Div()
    
    # Parse location and equipment from asset_name
    asset_name = pm.get('asset_name', '')
    if ' - ' in asset_name:
        location, equipment = asset_name.split(' - ', 1)
    else:
        location = "Unknown"
        equipment = asset_name
    
    # Create priority badge
    priority_colors = {
        "Critical": "danger",
        "High": "warning",
        "Medium": "primary",
        "Low": "info"
    }
    priority_color = priority_colors.get(pm.get('priority', 'Medium'), 'secondary')
    
    # Create status badge
    status_colors = {
        "Open": "info",
        "In Progress": "warning",
        "Completed": "success"
    }
    status_color = status_colors.get(pm.get('status', 'Open'), 'secondary')
    
    # Create detailed PM card
    pm_card = dbc.Card([
        dbc.CardHeader([
            html.Div([
                html.Div([
                    html.I(className="fas fa-clipboard-check me-2"),
                    html.Strong("Recording for PM:")
                ]),
                html.Div([
                    dbc.Badge(pm.get('priority', 'Medium'), color=priority_color, className="me-2"),
                    dbc.Badge(pm.get('status', 'Open'), color=status_color)
                ])
            ], className="d-flex justify-content-between align-items-center")
        ]),
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.H4(pm_number, className="text-primary mb-3")
                ])
            ]),
            
            dbc.Row([
                dbc.Col([
                    html.Div([
                        html.I(className="fas fa-map-marker-alt me-2 text-muted"),
                        html.Strong("Location: "),
                        html.Span(location)
                    ], className="mb-2")
                ], width=12, md=6),
                
                dbc.Col([
                    html.Div([
                        html.I(className="fas fa-cogs me-2 text-muted"),
                        html.Strong("Asset: "),
                        html.Span(f"{pm.get('asset_id', 'N/A')} - {equipment}")
                    ], className="mb-2")
                ], width=12, md=6)
            ]),
            
            dbc.Row([
                dbc.Col([
                    html.Div([
                        html.I(className="fas fa-tasks me-2 text-muted"),
                        html.Strong("Description: "),
                        html.Span(pm.get('description', 'N/A'))
                    ], className="mb-2")
                ], width=12)
            ]),
            
            dbc.Row([
                dbc.Col([
                    html.Div([
                        html.I(className="fas fa-wrench me-2 text-muted"),
                        html.Strong("PM Subtype: "),
                        html.Span(pm.get('pm_subtype', 'N/A'))
                    ], className="mb-2")
                ], width=12, md=6),
                
                dbc.Col([
                    html.Div([
                        html.I(className="fas fa-user me-2 text-muted"),
                        html.Strong("Assigned To: "),
                        html.Span(pm.get('assigned_to', 'Unassigned'))
                    ], className="mb-2")
                ], width=12, md=6)
            ]),
            
            html.Hr(className="my-3"),
            
            dbc.Row([
                dbc.Col([
                    html.Div([
                        html.I(className="fas fa-calendar-alt me-2 text-muted"),
                        html.Small(f"Due: {pm.get('due_date', 'N/A')}", className="text-muted")
                    ])
                ], width=12, md=4),
                
                dbc.Col([
                    html.Div([
                        html.I(className="fas fa-clock me-2 text-muted"),
                        html.Small(f"Est. Hours: {pm.get('estimated_hours', 'N/A')}", className="text-muted")
                    ])
                ], width=12, md=4),
                
                dbc.Col([
                    html.Div([
                        html.I(className="fas fa-database me-2 text-muted"),
                        html.Small(f"Source: {pm.get('source', 'N/A')}", className="text-muted")
                    ])
                ], width=12, md=4)
            ])
        ])
    ], className="shadow-sm", color="light", outline=True)
    
    # Get recordings history
    recordings = pm.get("voice_recordings", [])
    recordings_display = create_recordings_history(recordings, pm_number)
    
    # Get summary display
    summary_display = create_summary_display(pm_number)
    
    return pm_card, pm_number, recordings_display, summary_display


# Clientside callbacks for recording control
clientside_callback(
    """
    function(n_clicks) {
        if (!n_clicks) return [false, true, window.dash_clientside.no_update];
        window.startAudioRecording();
        return [true, false, [
            {'namespace': 'dash_html_components', 'type': 'I', 'props': {'className': 'fas fa-circle text-danger me-2', 'style': {'animation': 'pulse 1.5s infinite'}}},
            {'namespace': 'dash_html_components', 'type': 'Span', 'props': {'children': 'Recording...', 'className': 'text-danger'}}
        ]];
    }
    """,
    [Output("start-record-btn", "disabled"),
     Output("stop-record-btn", "disabled"),
     Output("recording-status", "children")],
    [Input("start-record-btn", "n_clicks")]
)

clientside_callback(
    """
    function(n_clicks) {
        if (!n_clicks) return [false, true, window.dash_clientside.no_update];
        window.stopAudioRecording();
        return [false, true, [
            {'namespace': 'dash_html_components', 'type': 'I', 'props': {'className': 'fas fa-circle text-warning me-2'}},
            {'namespace': 'dash_html_components', 'type': 'Span', 'props': {'children': 'Processing...', 'className': 'text-warning'}}
        ]];
    }
    """,
    [Output("start-record-btn", "disabled", allow_duplicate=True),
     Output("stop-record-btn", "disabled", allow_duplicate=True),
     Output("recording-status", "children", allow_duplicate=True)],
    [Input("stop-record-btn", "n_clicks")],
    prevent_initial_call=True
)


@callback(
    [Output("processing-status", "children"),
     Output("transcription-store", "data"),
     Output("recording-status", "children", allow_duplicate=True),
     Output("recordings-history", "children", allow_duplicate=True),
     Output("summary-display", "children", allow_duplicate=True)],
    [Input("audio-upload", "data")],
    [State("selected-pm-store", "data")],
    prevent_initial_call=True
)
def process_recorded_audio(audio_data, pm_number):
    """Process recorded audio: save as MP3, transcribe, and parse"""
    print(f"process_recorded_audio called with audio_data: {type(audio_data)}, pm_number: {pm_number}, length: {len(str(audio_data)) if audio_data else 0}")
    
    if not audio_data:
        print("No audio data received")
        return html.Div(), None, [
            html.I(className="fas fa-circle text-muted me-2"),
            html.Span("Ready to Record", className="text-muted")
        ], dash.no_update, dash.no_update
    
    try:
        print("Starting audio processing...")
        # Update status to processing
        processing_status = html.Div([
            dbc.Spinner(color="primary", size="lg"),
            html.P("Processing your recording...", className="mt-3 text-muted")
        ], className="text-center py-4")
        
        # 1. Decode base64 audio data
        # The audio_data format is typically: "data:audio/webm;base64,<base64_string>"
        if "," in audio_data:
            audio_base64 = audio_data.split(",")[1]
        else:
            audio_base64 = audio_data
        
        audio_bytes = base64.b64decode(audio_base64)
        
        # 2. Save to persistent storage as MP3
        # Note: AudioRecorder typically records as webm, we save as-is
        # In production, you might want to convert to MP3 using ffmpeg
        filepath = audio_storage.save_recording(audio_bytes, audio_format="webm")
        
        # Get file metadata
        file_info = audio_storage.get_file_info(filepath)
        recording_timestamp = datetime.now().isoformat()
        
        # 3. Transcribe the audio
        transcription_result = transcription_service.transcribe_audio(
            audio_bytes, 
            audio_format="webm",
            filepath=filepath
        )
        
        if not transcription_result or not transcription_result.get("text"):
            raise Exception("Transcription failed or returned empty")
        
        transcription = transcription_result["text"]
        full_response = transcription_result.get("full_response")
        
        # 4. Create voice recording object
        voice_recording = {
            "timestamp": recording_timestamp,
            "transcription": transcription,
            "audio_file_path": filepath,
            "file_size_mb": file_info.get("size_mb", 0),
            "duration_seconds": None  # Would need audio analysis
        }
        
        # 5. Add recording to PM if PM number is provided
        if pm_number:
            pm = pm_store.get_record(pm_number)
            if pm:
                # Get existing recordings or initialize empty list
                recordings = pm.get("voice_recordings", [])
                # Add new recording to the beginning (most recent first)
                recordings.insert(0, voice_recording)
                # Update PM with new recordings list
                pm_store.update_record(pm_number, {"voice_recordings": recordings})
                print(f"Added recording to PM {pm_number}. Total recordings: {len(recordings)}")
        
        # 6. Parse transcription with LLM to extract PM fields (for potential PM updates)
        pm_record = llm_parser.parse_transcription(transcription)
        
        # Store the data for review page
        data = {
            "transcription": transcription,
            "pm_record": pm_record,
            "audio_file": filepath,
            "file_size_mb": file_info.get("size_mb", 0),
            "azure_response": full_response
        }
        
        # 6. Show transcription result
        success = html.Div([
            dbc.Alert([
                html.I(className="fas fa-check-circle me-2"),
                html.Strong("Recording Complete")
            ], color="success", className="mb-3"),
            
            dbc.Card([
                dbc.CardHeader([
                    html.I(className="fas fa-quote-left me-2"),
                    html.Strong("Transcription")
                ]),
                dbc.CardBody([
                    html.P(transcription, className="mb-0", style={"fontSize": "1.1rem", "lineHeight": "1.6"})
                ])
            ], className="mb-3")
        ])
        
        # Reset recording status
        ready_status = [
            html.I(className="fas fa-check-circle text-success me-2"),
            html.Span("Recording Complete - Ready for Next", className="text-success")
        ]
        
        # Get updated recordings list and summary display
        recordings_display = no_update
        summary_display = no_update
        if pm_number:
            pm = pm_store.get_record(pm_number)
            if pm:
                recordings_display = create_recordings_history(pm.get("voice_recordings", []), pm_number)
                summary_display = create_summary_display(pm_number)
        
        return success, data, ready_status, recordings_display, summary_display
    
    except Exception as e:
        print(f"Error processing audio: {e}")
        error = html.Div([
            dbc.Alert([
                html.I(className="fas fa-exclamation-triangle me-2"),
                html.Strong("Error: "),
                f"Failed to process recording: {str(e)}"
            ], color="danger"),
            dbc.Button(
                "Try Again",
                color="secondary",
                href="/voice-record",
                className="mt-3"
            )
        ])
        
        error_status = [
            html.I(className="fas fa-exclamation-circle text-danger me-2"),
            html.Span("Error - Ready to Retry", className="text-danger")
        ]
        
        return error, None, error_status, no_update, no_update


@callback(
    [Output("processing-status", "children", allow_duplicate=True),
     Output("transcription-store", "data", allow_duplicate=True)],
    [Input("simulate-button", "n_clicks")],
    prevent_initial_call=True
)
def simulate_voice_input(n_clicks):
    """Simulate voice input for demo purposes"""
    if n_clicks is None:
        return html.Div(), None
    
    # Show loading spinner
    loading = html.Div([
        dbc.Spinner(color="primary", size="lg"),
        html.P("Processing voice input...", className="mt-3 text-muted")
    ], className="text-center py-4")
    
    # Get mock transcription
    transcription = transcription_service.transcribe_audio(b"", "wav")
    
    if transcription:
        # Parse transcription to PM record
        pm_record = llm_parser.parse_transcription(transcription)
        
        # Store the data
        data = {
            "transcription": transcription,
            "pm_record": pm_record
        }
        
        # Show success message with preview
        success = html.Div([
            dbc.Alert([
                html.I(className="fas fa-check-circle me-2"),
                html.Strong("Success! "),
                "Voice input processed successfully."
            ], color="success", className="mb-3"),
            
            dbc.Card([
                dbc.CardHeader([
                    html.I(className="fas fa-quote-left me-2"),
                    html.Strong("Transcription")
                ]),
                dbc.CardBody([
                    html.P(transcription, className="mb-0")
                ])
            ], className="mb-3"),
            
            dbc.Card([
                dbc.CardHeader([
                    html.I(className="fas fa-robot me-2"),
                    html.Strong("AI Extracted Information")
                ]),
                dbc.CardBody([
                    html.Div([
                        html.Strong("Asset: "),
                        html.Span(f"{pm_record.get('asset_id', 'N/A')} - {pm_record.get('asset_name', 'N/A')}")
                    ], className="mb-2"),
                    html.Div([
                        html.Strong("Priority: "),
                        dbc.Badge(pm_record.get('priority', 'Medium'), 
                                color="warning" if pm_record.get('priority') == 'High' else "primary")
                    ], className="mb-2"),
                    html.Div([
                        html.Strong("Estimated Hours: "),
                        html.Span(f"{pm_record.get('estimated_hours', 0)} hours")
                    ], className="mb-2")
                ])
            ], className="mb-3"),
            
            dbc.Button(
                [html.I(className="fas fa-arrow-right me-2"), "Review & Submit PM"],
                href="/review",
                color="primary",
                size="lg",
                className="w-100"
            )
        ])
        
        return success, data
    else:
        error = dbc.Alert([
            html.I(className="fas fa-exclamation-triangle me-2"),
            html.Strong("Error: "),
            "Failed to process voice input. Please try again."
        ], color="danger")
        
        return error, None


# Callback to generate AI summary (start streaming in background)
@callback(
    [Output("summary-display", "children", allow_duplicate=True),
     Output("summary-status", "children"),
     Output("streaming-poll", "disabled")],
    Input("generate-summary-btn", "n_clicks"),
    State("selected-pm-store", "data"),
    prevent_initial_call=True
)
def generate_voice_summary(n_clicks, pm_number):
    """Generate AI summary of voice recordings with streaming"""
    if not n_clicks or not pm_number:
        return no_update, html.Div(), True
    
    # Show initial loading card with streaming indicator
    loading_card = dbc.Card([
        dbc.CardBody([
            html.Div([
                dbc.Spinner(size="sm", color="primary"),
                html.Span(" Generating summary...", className="ms-2 text-muted")
            ], className="d-flex align-items-center justify-content-center mb-3"),
            html.Div(id="streaming-text", children=[
                html.P("Waiting for response from Databricks Sonnet 4.5...", 
                       className="text-muted text-center mb-0",
                       style={"fontStyle": "italic"})
            ])
        ])
    ], className="shadow-sm")
    
    try:
        # Start generation in background thread
        import threading
        
        def run_generation():
            voice_summary_service.generate_summary(pm_number, use_streaming=True)
        
        thread = threading.Thread(target=run_generation, daemon=True)
        thread.start()
        
        # Enable polling to check for updates
        return loading_card, html.Div(), False
    
    except Exception as e:
        error_msg = dbc.Alert([
            html.I(className="fas fa-exclamation-triangle me-2"),
            f"Error starting summary generation: {str(e)}"
        ], color="danger", dismissable=True)
        return no_update, error_msg, True


# Callback to poll for streaming updates
@callback(
    [Output("summary-display", "children", allow_duplicate=True),
     Output("summary-status", "children", allow_duplicate=True),
     Output("streaming-poll", "disabled", allow_duplicate=True)],
    Input("streaming-poll", "n_intervals"),
    State("selected-pm-store", "data"),
    prevent_initial_call=True
)
def update_streaming_summary(n_intervals, pm_number):
    """Poll for streaming summary updates"""
    print(f"🔄 [POLL] update_streaming_summary called - interval: {n_intervals}, PM: {pm_number}")
    
    if not pm_number:
        print(f"❌ [POLL] No PM number provided")
        return no_update, no_update, True
    
    # Get streaming state
    state = voice_summary_service.get_streaming_state(pm_number)
    
    if not state:
        # No streaming in progress
        print(f"⚠️ [POLL] No streaming state found for PM {pm_number}")
        return no_update, no_update, True
    
    status = state.get("status")
    partial_text = state.get("partial_text", "")
    print(f"📊 [POLL] Status: {status}, Partial text length: {len(partial_text)}")
    
    if status == "generating":
        # Still generating - show partial text with markdown formatting
        print(f"⏳ [POLL] Still generating summary...")
        streaming_card = dbc.Card([
            dbc.CardBody([
                html.Div([
                    dbc.Spinner(size="sm", color="primary"),
                    html.Span(" Generating summary...", className="ms-2 text-muted")
                ], className="d-flex align-items-center justify-content-center mb-3"),
                html.Div([
                    dcc.Markdown(
                        partial_text or "_Waiting for response from Databricks..._",
                        className="mb-0",
                        style={"fontSize": "0.95rem", "lineHeight": "1.7"}
                    )
                ], style={"minHeight": "60px"})
            ])
        ], className="shadow-sm")
        
        return streaming_card, html.Div(), False  # Keep summary polling
    
    elif status == "complete":
        # Complete - show final summary (no automatic feedback generation)
        print(f"✅ [POLL] Summary complete! Clearing streaming state...")
        voice_summary_service.clear_streaming_state(pm_number)
        summary_display = create_summary_display(pm_number)
        success_msg = dbc.Alert([
            html.I(className="fas fa-check-circle me-2"),
            "Summary generated successfully!"
        ], color="success", dismissable=True)
        
        print(f"🏁 [POLL] Summary complete, returning display")
        return summary_display, success_msg, True  # Stop polling
    
    elif status == "error":
        # Error - show error message
        error = state.get("error", "Unknown error")
        voice_summary_service.clear_streaming_state(pm_number)
        error_msg = dbc.Alert([
            html.I(className="fas fa-exclamation-triangle me-2"),
            f"Error: {error}"
        ], color="danger", dismissable=True)
        return no_update, error_msg, True  # Stop polling
    
    return no_update, no_update, True


# Callback to delete a voice recording
@callback(
    [Output("recordings-history", "children", allow_duplicate=True),
     Output("summary-display", "children", allow_duplicate=True)],
    Input({"type": "delete-recording-btn", "index": ALL}, "n_clicks"),
    State("selected-pm-store", "data"),
    prevent_initial_call=True
)
def delete_recording(n_clicks_list, pm_number):
    """Delete a voice recording from the PM"""
    # Check if any delete button was clicked
    if not any(n_clicks_list) or not pm_number:
        return no_update, no_update
    
    # Find which button was clicked
    if not ctx.triggered:
        return no_update, no_update
    
    # Parse the triggered button to get the index
    triggered_id = ctx.triggered[0]['prop_id']
    if triggered_id == '.':
        return no_update, no_update
    
    # Extract the index from the triggered button
    import json as json_module
    button_id = json_module.loads(triggered_id.split('.')[0])
    recording_index = button_id['index']
    
    # Get the PM record
    pm = pm_store.get_record(pm_number)
    if not pm:
        return no_update, no_update
    
    # Get current recordings
    recordings = pm.get("voice_recordings", [])
    
    # Check if index is valid
    if 0 <= recording_index < len(recordings):
        # Remove the recording at the specified index
        deleted_recording = recordings.pop(recording_index)
        
        # Optionally delete the audio file from disk
        audio_file_path = deleted_recording.get("audio_file_path")
        if audio_file_path:
            try:
                import os
                if os.path.exists(audio_file_path):
                    os.remove(audio_file_path)
                    print(f"Deleted audio file: {audio_file_path}")
            except Exception as e:
                print(f"Error deleting audio file: {e}")
        
        # Update PM record with new recordings list
        pm_store.update_record(pm_number, {"voice_recordings": recordings})
        print(f"Deleted recording #{recording_index} from PM {pm_number}. Remaining: {len(recordings)}")
    
    # Return updated recordings history and summary display
    return create_recordings_history(recordings, pm_number), create_summary_display(pm_number)


# Additional callback would be needed for actual audio recording using JavaScript
# This would involve capturing audio from the browser's microphone API
# and sending it to the backend for processing

