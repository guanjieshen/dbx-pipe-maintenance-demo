"""
Map View Page - Interactive pipeline map with PM locations
"""
from dash import html, dcc, callback, Input, Output
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
from data.pm_store import pm_store
from data.pipeline_geography import (
    PIPELINE_SEGMENTS, MAJOR_FACILITIES, PM_GEOGRAPHIC_DATA,
    MAP_CENTER, MAP_ZOOM
)
import config


def create_pipeline_map(filtered_pm_records=None):
    """Create interactive Plotly map with pipelines and PM locations
    
    Args:
        filtered_pm_records: Optional list of PM records to display. If None, shows all PMs.
    """
    
    fig = go.Figure()
    
    # Add pipeline segments as lines
    for segment in PIPELINE_SEGMENTS:
        lats = [coord["lat"] for coord in segment["coordinates"]]
        lons = [coord["lon"] for coord in segment["coordinates"]]
        
        # Color by pipeline type - using Enbridge brand colors
        color = "#FFB81C" if segment["type"] == "Crude Oil" else "#353535"
        
        fig.add_trace(go.Scattermapbox(
            lat=lats,
            lon=lons,
            mode='lines',
            line=dict(width=3, color=color),
            name=segment["name"],
            visible='legendonly',  # Hidden by default, can be toggled in legend
            hovertemplate=(
                f"<b>{segment['name']}</b><br>" +
                f"Type: {segment['type']}<br>" +
                f"Diameter: {segment['diameter']}\"<br>" +
                f"Capacity: {segment['capacity_bpd']:,} BPD<br>" +
                "<extra></extra>"
            )
        ))
    
    # Get PM records (use filtered if provided, otherwise get all)
    pm_records = filtered_pm_records if filtered_pm_records is not None else pm_store.get_all_records()
    
    # Create lookup for PM details
    pm_lookup = {pm["pm_number"]: pm for pm in pm_records}
    
    # Add PM markers by priority with shape-based accessibility
    priority_colors = {
        "Critical": "#dc3545",
        "High": "#fd7e14",
        "Medium": "#007bff",
        "Low": "#17a2b8"
    }
    
    # Different shapes for accessibility (color vision deficiency support)
    priority_symbols = {
        "Critical": "triangle",  # Triangle for most urgent
        "High": "diamond",       # Diamond for high priority
        "Medium": "circle",      # Circle for medium
        "Low": "square"          # Square for low
    }
    
    priority_sizes = {
        "Critical": 16,  # Larger for critical
        "High": 14,
        "Medium": 12,
        "Low": 10
    }
    
    for priority in ["Critical", "High", "Medium", "Low"]:
        pm_lats = []
        pm_lons = []
        pm_texts = []
        
        for geo_data in PM_GEOGRAPHIC_DATA:
            pm_number = geo_data["pm_number"]
            if pm_number in pm_lookup:
                pm = pm_lookup[pm_number]
                if pm.get("priority") == priority:
                    pm_lats.append(geo_data["lat"])
                    pm_lons.append(geo_data["lon"])
                    
                    # Create hover text
                    hover_text = (
                        f"<b>{pm_number}</b><br>" +
                        f"<b>Facility:</b> {geo_data['facility']}<br>" +
                        f"<b>Pipeline:</b> {geo_data['pipeline']}<br>" +
                        f"<b>State:</b> {geo_data['state']}<br>" +
                        f"<b>Asset:</b> {pm['asset_id']}<br>" +
                        f"<b>Priority:</b> {pm['priority']}<br>" +
                        f"<b>Status:</b> {pm['status']}<br>" +
                        f"<b>Description:</b> {pm['description'][:60]}...<br>" +
                        f"<b>Due:</b> {pm['due_date']}<br>" +
                        f"<b>Est. Hours:</b> {pm['estimated_hours']}"
                    )
                    pm_texts.append(hover_text)
        
        if pm_lats:
            fig.add_trace(go.Scattermapbox(
                lat=pm_lats,
                lon=pm_lons,
                mode='markers',
                marker=dict(
                    size=priority_sizes[priority],
                    color=priority_colors[priority],
                    symbol=priority_symbols[priority],
                    opacity=0.95
                ),
                name=f"{priority} Priority PM",
                text=pm_texts,
                hovertemplate="%{text}<extra></extra>"
            ))
    
    # Add Line 5 facilities (highlighted)
    line5_facilities = [f for f in MAJOR_FACILITIES if f.get('pipeline') == 'Line 5']
    if line5_facilities:
        line5_lats = [f["lat"] for f in line5_facilities]
        line5_lons = [f["lon"] for f in line5_facilities]
        line5_texts = [
            f"<b>{f['name']}</b><br>Pipeline: Line 5<br>Type: {f['type']}<br>Capacity: {f['capacity_bbls']:,} bbls"
            for f in line5_facilities
        ]
        
        fig.add_trace(go.Scattermapbox(
            lat=line5_lats,
            lon=line5_lons,
            mode='markers',
            marker=dict(
                size=14,
                color='#FFB81C',
                symbol='circle',
                opacity=0.9
            ),
            name='Line 5 Stations',
            visible='legendonly',  # Hidden by default
            text=line5_texts,
            hovertemplate="%{text}<extra></extra>"
        ))
    
    # Add other major facilities
    other_facilities = [f for f in MAJOR_FACILITIES if f.get('pipeline') != 'Line 5']
    if other_facilities:
        other_lats = [f["lat"] for f in other_facilities]
        other_lons = [f["lon"] for f in other_facilities]
        other_texts = [
            f"<b>{f['name']}</b><br>Pipeline: {f.get('pipeline', 'N/A')}<br>Type: {f['type']}<br>Capacity: {f['capacity_bbls']:,} bbls"
            for f in other_facilities
        ]
        
        fig.add_trace(go.Scattermapbox(
            lat=other_lats,
            lon=other_lons,
            mode='markers',
            marker=dict(
                size=10,
                color='#353535',
                symbol='square'
            ),
            name='Other Facilities',
            visible='legendonly',  # Hidden by default
            text=other_texts,
            hovertemplate="%{text}<extra></extra>"
        ))
    
    # Update layout with optimized contrast
    fig.update_layout(
        mapbox=dict(
            style="carto-positron",  # Light neutral background for better contrast
            center=dict(lat=MAP_CENTER["lat"], lon=MAP_CENTER["lon"]),
            zoom=MAP_ZOOM
        ),
        height=700,
        margin={"r": 0, "t": 0, "l": 0, "b": 0},
        showlegend=True,
        legend=dict(
            yanchor="top",
            y=0.98,
            xanchor="left",
            x=0.01,
            bgcolor="rgba(255, 255, 255, 0.98)",
            bordercolor="#FFB81C",
            borderwidth=2,
            font=dict(size=11),
            itemsizing="constant",
            groupclick="toggleitem"
        ),
        hovermode='closest'
    )
    
    return fig


def layout():
    """Map view page layout"""
    stats = pm_store.get_statistics()
    
    return html.Div([
        # Header
        dbc.Row([
            dbc.Col([
                html.H2([
                    html.I(className="fas fa-map-marked-alt me-3"),
                    "Pipeline Operations Map"
                ], className="page-title mb-2"),
                html.P(
                    "Enbridge US Liquids Pipeline Network - Preventive Maintenance Overview",
                    className="text-muted mb-4"
                )
            ])
        ]),
        
        # Statistics Bar - Enhanced Visual Hierarchy
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.H2(stats['total'], className="text-primary mb-1", 
                                   style={"fontWeight": "700", "fontSize": "2.5rem"}),
                            html.P("Total PMs", className="text-muted mb-0", 
                                  style={"fontSize": "0.85rem", "fontWeight": "600"})
                        ], style={"padding": "0.5rem 0"})
                    ])
                ], className="text-center shadow-sm stat-card-hover")
            ], width=2),
            
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.H2(stats['by_priority'].get('Critical', 0), 
                                   className="text-danger mb-1",
                                   style={"fontWeight": "700", "fontSize": "2.5rem"}),
                            html.P("Critical", className="text-muted mb-0",
                                  style={"fontSize": "0.85rem", "fontWeight": "600"})
                        ], style={"padding": "0.5rem 0"})
                    ])
                ], className="text-center shadow-sm stat-card-hover")
            ], width=2),
            
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.H2(stats['by_priority'].get('High', 0), 
                                   className="text-warning mb-1",
                                   style={"fontWeight": "700", "fontSize": "2.5rem"}),
                            html.P("High Priority", className="text-muted mb-0",
                                  style={"fontSize": "0.85rem", "fontWeight": "600"})
                        ], style={"padding": "0.5rem 0"})
                    ])
                ], className="text-center shadow-sm stat-card-hover")
            ], width=2),
            
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.H2(stats['overdue'], className="text-danger mb-1",
                                   style={"fontWeight": "700", "fontSize": "2.5rem"}),
                            html.P("Overdue", className="text-muted mb-0",
                                  style={"fontSize": "0.85rem", "fontWeight": "600"})
                        ], style={"padding": "0.5rem 0"})
                    ])
                ], className="text-center shadow-sm stat-card-hover")
            ], width=2),
            
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.H2(stats['by_status'].get('In Progress', 0), 
                                   className="text-info mb-1",
                                   style={"fontWeight": "700", "fontSize": "2.5rem"}),
                            html.P("In Progress", className="text-muted mb-0",
                                  style={"fontSize": "0.85rem", "fontWeight": "600"})
                        ], style={"padding": "0.5rem 0"})
                    ])
                ], className="text-center shadow-sm stat-card-hover")
            ], width=2),
            
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.H2(stats.get('unique_states', 0), className="text-primary mb-1",
                                   style={"fontWeight": "700", "fontSize": "2.5rem"}),
                            html.P("States", className="text-muted mb-0",
                                  style={"fontSize": "0.85rem", "fontWeight": "600"})
                        ], style={"padding": "0.5rem 0"})
                    ])
                ], className="text-center shadow-sm stat-card-hover")
            ], width=2)
        ], className="mb-4"),
        
        # Legend - Logical Grouping with Enhanced Whitespace
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        # Asset Layers Section
                        html.Div([
                            html.H6("Asset Layers", className="mb-3", 
                                   style={"fontWeight": "700", "color": "#353535", 
                                         "borderBottom": "2px solid #FFB81C", "paddingBottom": "0.5rem"}),
                            html.Div([
                                html.Span([
                                    html.I(className="fas fa-minus me-2", 
                                          style={"color": "#FFB81C", "fontWeight": "bold"}),
                                    "Crude Oil Pipelines"
                                ], className="me-4"),
                                html.Span([
                                    html.I(className="fas fa-minus me-2", 
                                          style={"color": "#353535", "fontWeight": "bold"}),
                                    "NGL Pipelines"
                                ], className="me-4"),
                                html.Span([
                                    html.I(className="fas fa-circle me-2", 
                                          style={"color": "#FFB81C", "fontSize": "1.1em"}),
                                    "Line 5 Stations"
                                ], className="me-4"),
                                html.Span([
                                    html.I(className="fas fa-square me-2", 
                                          style={"color": "#353535"}),
                                    "Other Facilities"
                                ])
                            ], style={"marginBottom": "1.5rem"})
                        ]),
                        
                        # Maintenance Status Section
                        html.Div([
                            html.H6("Maintenance Status", className="mb-3", 
                                   style={"fontWeight": "700", "color": "#353535",
                                         "borderBottom": "2px solid #FFB81C", "paddingBottom": "0.5rem"}),
                            html.Div([
                                html.Span([
                                    html.I(className="fas fa-caret-up me-2", 
                                          style={"color": "#dc3545", "fontSize": "1.2em"}),
                                    "Critical PM"
                                ], className="me-4", title="Triangle shape for accessibility"),
                                html.Span([
                                    html.I(className="fas fa-diamond me-2", 
                                          style={"color": "#fd7e14", "fontSize": "0.9em"}),
                                    "High PM"
                                ], className="me-4", title="Diamond shape for accessibility"),
                                html.Span([
                                    html.I(className="fas fa-circle me-2", 
                                          style={"color": "#007bff"}),
                                    "Medium PM"
                                ], className="me-4", title="Circle shape for accessibility"),
                                html.Span([
                                    html.I(className="fas fa-square me-2", 
                                          style={"color": "#17a2b8"}),
                                    "Low PM"
                                ], title="Square shape for accessibility")
                            ])
                        ])
                    ], style={"padding": "1.25rem 1.5rem"})
                ], className="shadow-sm legend-hover")
            ])
        ], className="mb-4", style={"marginTop": "1rem"}),
        
        # Map
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        dcc.Graph(
                            id="pipeline-map",
                            figure=create_pipeline_map(),
                            config={
                                'displayModeBar': True,
                                'displaylogo': False,
                                'modeBarButtonsToRemove': ['lasso2d', 'select2d']
                            }
                        )
                    ], className="p-0")
                ], className="shadow")
            ])
        ]),
        
        # Coverage Information
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.H5([
                            html.I(className="fas fa-info-circle me-2"),
                            "Network Coverage"
                        ], className="mb-3"),
                        html.P([
                            html.Strong("Major Systems: "),
                            "Line 5 (10 stations), Lakehead System, Line 6B, Southern Access Extension, Line 61, Ozark Pipeline, Texas Eastern"
                        ], className="mb-2"),
                        html.P([
                            html.Strong("States Covered: "),
                            "North Dakota, Minnesota, Wisconsin, Michigan, Indiana, Illinois, Oklahoma, Texas"
                        ], className="mb-2"),
                        html.P([
                            html.Strong("Total Capacity: "),
                            "~5.9 Million BPD across all systems"
                        ], className="mb-2"),
                        html.P([
                            html.Strong("Line 5 Route: "),
                            "Superior WI → Ino → Saxon → Rapid River MI → Naubinway → St. Ignace → Straits Crossing → Indian River → Lewiston → Marysville → Sarnia ON"
                        ], className="mb-2"),
                        html.P([
                            html.Strong("Key Hubs: "),
                            "Superior WI, Clearbrook MN, Cushing OK, Houston TX"
                        ], className="mb-0")
                    ])
                ], className="shadow-sm mt-4")
            ])
        ])
        
    ], className="container-fluid py-4")

