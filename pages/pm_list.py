"""
PM List Page - Maximo PM record simulation
"""
from dash import html, dcc, dash_table, callback, Input, Output, State
import dash_bootstrap_components as dbc
from data.pm_store import pm_store
import pandas as pd


def get_status_badge(status):
    """Create a colored badge for PM status"""
    color_map = {
        "Open": "primary",
        "In Progress": "warning",
        "Completed": "success"
    }
    return dbc.Badge(status, color=color_map.get(status, "secondary"), className="status-badge")


def get_priority_badge(priority):
    """Create a colored badge for priority"""
    color_map = {
        "Low": "info",
        "Medium": "primary",
        "High": "warning",
        "Critical": "danger"
    }
    return dbc.Badge(priority, color=color_map.get(priority, "secondary"), className="priority-badge")


def create_pm_card(pm):
    """Create a card for a single PM record"""
    # Parse location and equipment from asset_name
    asset_name = pm['asset_name']
    if ' - ' in asset_name:
        location, equipment = asset_name.split(' - ', 1)
    else:
        location = "Unknown"
        equipment = asset_name
    
    return dbc.Card([
        dbc.CardBody([
            html.Div([
                html.Div([
                    html.H5(pm['pm_number'], className="card-title mb-1"),
                    html.Div([
                        html.I(className="fas fa-database me-1", style={"fontSize": "0.75rem"}),
                        html.Span(pm.get('source', 'Maximo'), className="text-muted", style={"fontSize": "0.75rem"})
                    ])
                ]),
                html.Div([
                    get_priority_badge(pm['priority']),
                    html.Span(" ", style={"margin": "0 5px"}),
                    get_status_badge(pm['status'])
                ], className="d-flex align-items-center")
            ], className="d-flex justify-content-between align-items-start mb-3"),
            
            html.Div([
                html.I(className="fas fa-map-marker-alt me-2", style={"color": "#6c757d"}),
                html.Strong("Location: "), 
                html.Span(location)
            ], className="mb-2"),
            
            html.Div([
                html.I(className="fas fa-cogs me-2", style={"color": "#6c757d"}),
                html.Strong("Asset: "), 
                html.Span(f"{pm['asset_id']} - {equipment}")
            ], className="mb-2"),
            
            html.Div([
                html.Strong("Description: "), 
                html.Span(pm['description'])
            ], className="mb-2"),
            
            html.Div([
                html.Strong("Assigned To: "), 
                html.Span(pm.get('assigned_to', 'Unassigned'))
            ], className="mb-2") if pm.get('assigned_to') else html.Div(),
            
            # Voice summary section
            (html.Div([
                html.Hr(className="my-2"),
                html.Div([
                    dbc.Badge([
                        html.I(className="fas fa-brain me-1"),
                        "AI Analysis"
                    ], color="success", className="me-2"),
                    dbc.Badge([
                        html.I(className="fas fa-microphone me-1"),
                        f"{pm['voice_summary']['recording_count']} Voice Note(s)"
                    ], color="info", className="me-2")
                ], className="mb-2"),
                dcc.Markdown(
                    pm['voice_summary']['summary_text'][:200] + "..." if len(pm['voice_summary']['summary_text']) > 200 else pm['voice_summary']['summary_text'],
                    className="text-muted small mb-2",
                    style={"fontSize": "0.85rem", "lineHeight": "1.4"}
                ),
                html.Hr(className="my-2")
            ]) if pm.get('voice_summary') else html.Div()),
            
            html.Div([
                html.Div([
                    html.I(className="fas fa-calendar-alt me-2"),
                    html.Span(f"Due: {pm['due_date']}")
                ], className="text-muted small me-3"),
                html.Div([
                    html.I(className="fas fa-clock me-2"),
                    html.Span(f"{pm['estimated_hours']} hrs")
                ], className="text-muted small me-3"),
                html.Div([
                    html.I(className="fas fa-user me-2"),
                    html.Span(pm['created_by'])
                ], className="text-muted small")
            ], className="d-flex mb-3"),
            
            # Add voice recording button
            html.Div([
                dbc.Button([
                    html.I(className="fas fa-microphone me-2"),
                    "Record Voice Notes"
                ], 
                href=f"/voice?pm={pm['pm_number']}", 
                color="primary",
                size="sm",
                className="w-100")
            ])
        ])
    ], className="pm-card mb-3 shadow-sm")


def create_statistics_cards():
    """Create KPI statistics cards"""
    stats = pm_store.get_statistics()
    
    cards = [
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H3(stats['total'], className="text-primary mb-0"),
                    html.P("Total PMs", className="text-muted mb-0")
                ])
            ], className="text-center stats-card")
        ], width=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H3(stats['by_status']['Open'], className="text-info mb-0"),
                    html.P("Open", className="text-muted mb-0")
                ])
            ], className="text-center stats-card")
        ], width=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H3(stats['by_status']['In Progress'], className="text-warning mb-0"),
                    html.P("In Progress", className="text-muted mb-0")
                ])
            ], className="text-center stats-card")
        ], width=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H3(stats['overdue'], className="text-danger mb-0"),
                    html.P("Overdue", className="text-muted mb-0")
                ])
            ], className="text-center stats-card")
        ], width=3),
    ]
    
    return dbc.Row(cards, className="mb-4")


def layout():
    """PM List page layout"""
    records = pm_store.get_all_records()
    
    # Convert to DataFrame for table
    df = pd.DataFrame(records)
    if not df.empty:
        # Select and order columns for display
        df = df[['pm_number', 'asset_id', 'asset_name', 'description', 'priority', 
                 'status', 'due_date', 'estimated_hours', 'created_by']]
    
    return html.Div([
        # Header
        dbc.Row([
            dbc.Col([
                html.H2([
                    html.I(className="fas fa-clipboard-list me-3"),
                    "Preventive Maintenance Records"
                ], className="page-title mb-4")
            ])
        ]),
        
        # Statistics Cards
        create_statistics_cards(),
        
        # Filter and View Controls
        dbc.Row([
            dbc.Col([
                dbc.InputGroup([
                    dbc.InputGroupText(html.I(className="fas fa-search")),
                    dbc.Input(
                        id="pm-search-input",
                        placeholder="Search by PM number, asset, or description...",
                        type="text"
                    )
                ])
            ], width=5),
            
            dbc.Col([
                dbc.Select(
                    id="assigned-filter",
                    options=[
                        {"label": "All PMs", "value": "all"},
                        {"label": "My PMs", "value": "Guanjie Shen"},
                        {"label": "Unassigned", "value": "unassigned"}
                    ],
                    value="Guanjie Shen"
                )
            ], width=3),
            
            dbc.Col([
                dbc.Select(
                    id="status-filter",
                    options=[
                        {"label": "All Status", "value": "all"},
                        {"label": "Open", "value": "Open"},
                        {"label": "In Progress", "value": "In Progress"},
                        {"label": "Completed", "value": "Completed"}
                    ],
                    value="all"
                )
            ], width=2),
            
            dbc.Col([
                dbc.Select(
                    id="priority-filter",
                    options=[
                        {"label": "All Priorities", "value": "all"},
                        {"label": "Critical", "value": "Critical"},
                        {"label": "High", "value": "High"},
                        {"label": "Medium", "value": "Medium"},
                        {"label": "Low", "value": "Low"}
                    ],
                    value="all"
                )
            ], width=3)
        ], className="mb-4"),
        
        # View Toggle
        dbc.Row([
            dbc.Col([
                dbc.RadioItems(
                    id="view-toggle",
                    options=[
                        {"label": html.Span([html.I(className="fas fa-table me-2"), "Table View"], 
                                           className="d-inline-flex align-items-center"),
                         "value": "table"},
                        {"label": html.Span([html.I(className="fas fa-th-large me-2"), "Card View"], 
                                           className="d-inline-flex align-items-center"),
                         "value": "cards"}
                    ],
                    value="cards",
                    inline=True,
                    className="view-toggle"
                )
            ])
        ], className="mb-3"),
        
        # Content Area
        html.Div(id="pm-list-content"),
        
        # Store for data
        dcc.Store(id="pm-data-store", data=records)
    ], className="container-fluid py-4")


@callback(
    Output("pm-list-content", "children"),
    [Input("pm-data-store", "data"),
     Input("pm-search-input", "value"),
     Input("assigned-filter", "value"),
     Input("status-filter", "value"),
     Input("priority-filter", "value"),
     Input("view-toggle", "value")]
)
def update_pm_list(records, search_text, assigned_filter, status_filter, priority_filter, view_type):
    """Update PM list based on filters"""
    if not records:
        return html.Div("No PM records found.", className="text-center text-muted py-5")
    
    # Filter records
    filtered_records = records.copy()
    
    # Apply search filter
    if search_text:
        search_lower = search_text.lower()
        filtered_records = [
            r for r in filtered_records
            if (search_lower in r.get('pm_number', '').lower() or
                search_lower in r.get('asset_id', '').lower() or
                search_lower in r.get('asset_name', '').lower() or
                search_lower in r.get('description', '').lower())
        ]
    
    # Apply assigned filter
    if assigned_filter and assigned_filter != "all":
        if assigned_filter == "unassigned":
            filtered_records = [r for r in filtered_records if not r.get('assigned_to')]
        else:
            filtered_records = [r for r in filtered_records if r.get('assigned_to') == assigned_filter]
    
    # Apply status filter
    if status_filter and status_filter != "all":
        filtered_records = [r for r in filtered_records if r.get('status') == status_filter]
    
    # Apply priority filter
    if priority_filter and priority_filter != "all":
        filtered_records = [r for r in filtered_records if r.get('priority') == priority_filter]
    
    if not filtered_records:
        return html.Div("No matching PM records found.", className="text-center text-muted py-5")
    
    # Render based on view type
    if view_type == "cards":
        return html.Div([
            create_pm_card(pm) for pm in filtered_records
        ])
    else:
        # Table view
        df = pd.DataFrame(filtered_records)
        df = df[['pm_number', 'asset_id', 'asset_name', 'description', 'priority', 
                 'status', 'due_date', 'estimated_hours', 'created_by']]
        
        return dash_table.DataTable(
            id='pm-table',
            columns=[
                {"name": "PM Number", "id": "pm_number"},
                {"name": "Asset ID", "id": "asset_id"},
                {"name": "Asset Name", "id": "asset_name"},
                {"name": "Description", "id": "description"},
                {"name": "Priority", "id": "priority"},
                {"name": "Status", "id": "status"},
                {"name": "Due Date", "id": "due_date"},
                {"name": "Est. Hours", "id": "estimated_hours"},
                {"name": "Created By", "id": "created_by"}
            ],
            data=df.to_dict('records'),
            style_table={'overflowX': 'auto'},
            style_cell={
                'textAlign': 'left',
                'padding': '12px',
                'fontFamily': 'Inter, sans-serif'
            },
            style_header={
                'backgroundColor': '#f8f9fa',
                'fontWeight': 'bold',
                'borderBottom': '2px solid #dee2e6'
            },
            style_data_conditional=[
                {
                    'if': {'filter_query': '{priority} = "Critical"'},
                    'backgroundColor': '#fff5f5',
                    'borderLeft': '4px solid #dc3545'
                },
                {
                    'if': {'filter_query': '{priority} = "High"'},
                    'backgroundColor': '#fff8f0',
                    'borderLeft': '4px solid #fd7e14'
                },
                {
                    'if': {'filter_query': '{status} = "Completed"'},
                    'color': '#6c757d'
                }
            ],
            page_size=15,
            sort_action="native",
            filter_action="none",
            row_selectable="single",
            selected_rows=[],
            style_as_list_view=True,
        )


# Callback to refresh data periodically
@callback(
    Output("pm-data-store", "data"),
    Input("pm-data-store", "data")  # Dummy input for initial load
)
def refresh_pm_data(_):
    """Refresh PM data from store"""
    return pm_store.get_all_records()

