# Google Calendar MCP Server

A Model Context Protocol (MCP) server for Google Calendar, written in Python. Uses **stdio transport** — the client spawns the server as a subprocess and 
communicates via standard input/output pipes. Enables AI assistants to create, read, update, and delete calendar events.

## Setup

### Prerequisites

- Google Cloud Project with **Calendar API** enabled
- OAuth 2.0 Client ID (Desktop application type)

### 1. Google Cloud Configuration

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a project → Enable **Google Calendar API**
3. APIs & Services → Credentials → Create OAuth 2.0 Client ID
4. Application type: **Desktop app**
5. Download `credentials.json`
6. OAuth consent screen → Add your email as a test user

### 2. Credentials

Place `credentials.json` in the project root. The server launches an interactive browser flow to generate `token.pickle` on first run.

### 3. Environment Variables

Create `.env` (optional, defaults shown):

```env
CREDENTIALS_FILE=credentials.json
TOKEN_FILE=token.pickle
```

### 4. Project Structure

```
google-calendar-mcp/
├── src/
│   ├── server.py           # MCP server — tool definitions and handlers
│   └── auth.py             # Google OAuth 2.0 authentication flow
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
├── .gitignore              # Excludes sensitive files
├── credentials.json        # OAuth client secrets (not committed)
├── token.pickle            # Auto-generated auth token (not committed)
└── .env                    # Optional environment overrides (not committed)
```


## Tools Available

1. `list_calendars`
2. `list_events`	 	
3. `create_event`
4. `update_event` 
5. `delete_event` 
