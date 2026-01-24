# Pipeline Maintenance Demo for Enbridge

An AI-powered pipeline maintenance demonstration application built with Dash and Databricks. This app showcases intelligent PM (Preventive Maintenance) record creation through voice transcription and parsing.

## 🎯 Features

- 🎤 **Voice Recording**: Record maintenance notes directly in the browser
- 🤖 **AI Transcription**: Automatic transcription using Azure OpenAI Whisper
- 📊 **Interactive Map**: Visualize pipeline assets and maintenance status on a map
- 🎨 **Enbridge Branding**: Professional UI with official Enbridge colors and logo
- 🔧 **Demo Mode**: Works with mock data when API endpoints aren't available

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file from the template:

```bash
cp .env.example .env
```

**For Demo Mode** (default): No configuration needed! The app uses mock data.

**For Production Mode**: Edit `.env` and set:
- `DEMO_MODE=False`
- `AZURE_OPENAI_ENDPOINT`: Your Azure OpenAI Whisper endpoint
- `AZURE_OPENAI_API_KEY`: Your Azure OpenAI API key
- `DATABRICKS_HOST`: Your Databricks workspace URL
- `DATABRICKS_TOKEN`: Authentication token
- `LLM_ENDPOINT`: Model serving endpoint for PM parsing

### 3. Run the Application

**Option A: Using the start script**
```bash
bash start.sh
```

**Option B: Direct Python**
```bash
python app.py
```

Access the application at `http://localhost:8080`

## 📁 Project Structure

```
dbx-pipe-maintenance-demo/
├── app.py                      # Main Dash application
├── config.py                   # Configuration management
├── requirements.txt            # Python dependencies
├── .env.example               # Environment template
├── databricks.yml             # Databricks App configuration
├── start.sh                   # Quick start script
│
├── pages/                     # Application pages
│   ├── map_view.py           # Pipeline map visualization
│   ├── pm_list.py            # PM list view (Maximo simulation)
│   ├── voice_record.py       # Voice recording interface
│   └── review_submit.py      # PM review and submission
│
├── services/                  # Backend services
│   ├── audio_storage.py      # Audio file management
│   ├── transcription.py      # Azure OpenAI Whisper integration
│   └── llm_parser.py         # LLM-based PM parsing
│
├── data/                      # Data management
│   ├── pm_store.py           # In-memory PM record storage
│   └── pipeline_geography.py # Pipeline location data
│
├── assets/                    # Static assets
│   ├── audio_recorder.js     # Browser audio recording
│   ├── styles.css            # Custom styling
│   └── logo.png              # Enbridge logo
│
└── audio_recordings/          # Saved audio files (gitignored)
```

## 🎮 Usage

### 1. View Pipeline Map
- Navigate to the **Map** page (default landing page)
- View pipeline segments, pump stations, and PM locations
- See maintenance statistics and status breakdown

### 2. Record Voice PM
- Go to the **Voice Record** page
- Click **Start Recording** and speak your maintenance notes
- Click **Stop Recording** when done
- View the transcription and Azure OpenAI response

### 3. View PM List
- Navigate to the **PM List** page
- Browse existing maintenance records
- Filter and search PMs

### 4. Review & Submit
- Review AI-parsed PM details
- Make edits if needed
- Submit to create the PM record

## 🔧 Configuration

### Demo Mode vs Production Mode

**Demo Mode** (`DEMO_MODE=True`):
- Uses realistic mock transcriptions
- No external API calls required
- Perfect for presentations and demos
- Audio files are still saved locally

**Production Mode** (`DEMO_MODE=False`):
- Connects to Azure OpenAI Whisper for real transcription
- Requires valid API credentials
- Audio files saved to `audio_recordings/` directory

### Audio Recording

- Recordings are saved as WebM files
- Organized by date: `audio_recordings/YYYY-MM-DD/PM_YYYYMMDD_HHMMSS.webm`
- Maximum duration: 180 seconds (configurable in `config.py`)
- Sample rate: 44.1kHz

### Enbridge Branding

Official Enbridge colors are configured in `config.py`:
- Primary: Yellow (`#FFB81C`)
- Secondary: Black (`#353535`)

## 🚢 Deployment to Databricks

### Prerequisites

1. Databricks workspace with Apps enabled
2. Databricks CLI configured
3. Model serving endpoints set up (for production mode)

### Deploy

```bash
databricks apps deploy
```

The `databricks.yml` file contains the deployment configuration.

## 🎨 Customization

- **Colors**: Update `ENBRIDGE_PRIMARY_COLOR` and `ENBRIDGE_SECONDARY_COLOR` in `config.py`
- **Sample Data**: Modify seed data in `data/pm_store.py`
- **Pipeline Geography**: Edit locations in `data/pipeline_geography.py`
- **UI Styling**: Customize `assets/styles.css`
- **Mock Responses**: Adjust mock data in service files

## 🐛 Troubleshooting

### Audio Recording Not Working
- Ensure you're using HTTPS or localhost (browser security requirement)
- Grant microphone permissions when prompted
- Check browser console for errors

### Transcription Fails
- Verify Azure OpenAI endpoint URL is correct
- Check API key is valid and has proper permissions
- Ensure `DEMO_MODE=False` if you want real transcription
- Check network connectivity to Azure

### App Won't Start
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Check port 8080 is available (or change `APP_PORT` in `.env`)
- Review terminal output for specific error messages

## 📝 License

Internal demo application for Enbridge presentations.

---

**Built with:** Dash • Plotly • Azure OpenAI • Databricks
