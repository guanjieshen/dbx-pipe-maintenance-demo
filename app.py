"""
Pipeline Maintenance Demo - Main Application
Multi-page Dash app for Enbridge PM management
"""
import dash
from dash import html, dcc, callback, Input, Output, State
import dash_bootstrap_components as dbc
import config

# Import pages
from pages import pm_list, voice_record, review_submit, map_view

# Initialize Dash app with Bootstrap theme
app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css"
    ],
    suppress_callback_exceptions=True,
    title="Pipeline Maintenance Demo"
)

# Server for deployment
server = app.server

# Navigation bar component
def create_navbar():
    """Create navigation bar"""
    return dbc.Navbar(
        dbc.Container([
            dbc.Row([
                dbc.Col([
                    html.A(
                        html.Img(
                            src="/assets/logo.png",
                            height="45px",
                            style={
                                "display": "inline-block",
                                "verticalAlign": "middle"
                            },
                            alt="Enbridge Logo"
                        ),
                        href="/",
                        style={
                            "textDecoration": "none",
                            "display": "inline-flex",
                            "alignItems": "center"
                        }
                    )
                ], width="auto")
            ], align="center"),
            dbc.Row([
                dbc.Col([
                    dbc.Nav([
                        dbc.NavItem(dbc.NavLink([
                            html.I(className="fas fa-map-marked-alt me-2"),
                            "Map"
                        ], href="/", id="nav-map")),
                        dbc.NavItem(dbc.NavLink([
                            html.I(className="fas fa-list me-2"),
                            "PM List"
                        ], href="/list", id="nav-pm-list")),
                        dbc.NavItem(dbc.NavLink([
                            html.I(className="fas fa-edit me-2"),
                            "Review"
                        ], href="/review", id="nav-review"))
                    ], navbar=True)
                ])
            ], className="ms-auto", align="center")
        ], fluid=True),
        color="light",
        light=True,
        sticky="top",
        className="shadow-sm mb-4"
    )


# Footer component
def create_footer():
    """Create footer"""
    return html.Footer([
        dbc.Container([
            dbc.Row([
                dbc.Col([
                    html.Div([
                        html.P([
                            html.I(className="fas fa-info-circle me-2"),
                            "Demo Application - Powered by Databricks & Dash"
                        ], className="text-muted small mb-0"),
                        html.P([
                            "Mode: ",
                            dbc.Badge("DEMO" if config.DEMO_MODE else "PRODUCTION", 
                                    color="info" if config.DEMO_MODE else "success")
                        ], className="small mb-0 mt-2")
                    ], className="text-center py-3")
                ])
            ])
        ], fluid=True)
    ], className="footer mt-auto bg-light")


# Main app layout
app.layout = html.Div([
    dcc.Location(id="url", refresh=False),
    create_navbar(),
    html.Div(id="page-content", style={"minHeight": "calc(100vh - 200px)"}),
    create_footer(),
    dcc.Store(id="shared-pm-data")  # Shared store for PM data between pages
], style={"display": "flex", "flexDirection": "column", "minHeight": "100vh"})


# Callback for page routing
@callback(
    Output("page-content", "children"),
    Input("url", "pathname")
)
def display_page(pathname):
    """Route to appropriate page based on URL"""
    if pathname == "/list":
        return pm_list.layout()
    elif pathname == "/voice":
        return voice_record.layout()
    elif pathname == "/review":
        return review_submit.layout()
    elif pathname == "/" or pathname is None:
        return map_view.layout()
    else:
        # 404 page
        return dbc.Container([
            dbc.Row([
                dbc.Col([
                    html.Div([
                        html.H1("404", className="display-1 text-muted"),
                        html.H3("Page Not Found"),
                        html.P("The page you're looking for doesn't exist.", className="text-muted"),
                        dbc.Button([
                            html.I(className="fas fa-home me-2"),
                            "Go Home"
                        ], href="/", color="primary")
                    ], className="text-center py-5")
                ])
            ])
        ])


# Callback to update active nav link
@callback(
    [Output("nav-map", "active"),
     Output("nav-pm-list", "active"),
     Output("nav-review", "active")],
    Input("url", "pathname")
)
def update_active_nav(pathname):
    """Update active navigation link based on current page"""
    if pathname == "/list":
        return False, True, False
    elif pathname == "/review":
        return False, False, True
    else:
        return True, False, False  # Map is default


# Callback to share PM data between pages
@callback(
    Output("shared-pm-data", "data"),
    Input("url", "pathname"),
    State("shared-pm-data", "data")
)
def manage_shared_data(pathname, current_data):
    """Manage shared PM data across pages"""
    # This is a placeholder - actual implementation would handle
    # data transfer from voice recording to review page
    return current_data


# Integration with review_submit page to pass data
@callback(
    Output("shared-pm-data", "data", allow_duplicate=True),
    Input("transcription-store", "data"),
    prevent_initial_call=True
)
def transfer_transcription_data(transcription_data):
    """Transfer transcription data to shared store"""
    if transcription_data:
        # Store in review_submit module's temporary storage
        review_submit.set_temp_pm_data(transcription_data)
    return transcription_data


# Run the app
if __name__ == "__main__":
    app.run_server(
        host=config.APP_HOST,
        port=config.APP_PORT,
        debug=config.DEBUG
    )

