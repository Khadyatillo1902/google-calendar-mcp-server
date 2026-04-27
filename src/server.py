import json
import sys
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from mcp.server import Server, NotificationOptions
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
from src.auth import get_calendar_service

server = Server("google-calendar-server")
calendar_service = get_calendar_service()

@server.list_tools()
async def handle_list_tools() -> List[Tool]:
    """List available tools."""
    return [
        Tool(
            name="list_calendar",
            description="List all available Google calendars",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
        Tool(
            name="list_events",
            description="List calendar events within a date range",
            inputSchema={
                "type": "object",
                "properties": {
                    "calendar_id": {
                        "type": "string",
                        "description": "Calendar ID (default: 'primary')",
                        "default": "primary",
                    },
                    "time_min": {
                        "type": "string",
                        "description": "Start time in ISO format",
                    },
                    "time_max": {
                        "type": "string",
                        "description": "End time in ISO format",
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Maximum number of events",
                        "default": 10,
                    },
                    "query": {
                        "type": "string",
                        "description": "Search query to filter events",
                    },
                },
            },
        ),
        Tool(
            name="create_event",
            description="Create a new calendar event",
            inputSchema={
                "type": "object",
                "properties": {
                    "calendar_id": {
                        "type": "string",
                        "description": "Calendar ID (default: 'primary')",
                        "default": "primary",
                    },
                    "summary": {
                        "type": "string",
                        "description": "Event title",
                    },
                    "description": {
                        "type": "string",
                        "description": "Event description",
                    },
                    "location": {
                        "type": "string",
                        "description": "Event location",
                    },
                    "start_time": {
                        "type": "string",
                        "description": "Start time in ISO format",
                    },
                    "end_time": {
                        "type": "string",
                        "description": "End time in ISO format",
                    },
                    "attendees": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of attendee emails",
                    },
                    "timezone": {
                        "type": "string",
                        "description": "Timezone (e.g., America/New_York)",
                        "default": "UTC",
                    },
                },
                "required": ["summary", "start_time", "end_time"],
            },
        ),
        Tool(
            name="update_event",
            description="Update an existing calendar event",
            inputSchema={
                "type": "object",
                "properties": {
                    "calendar_id": {
                        "type": "string",
                        "description": "Calendar ID (default: 'primary')",
                        "default": "primary",
                    },
                    "event_id": {
                        "type": "string",
                        "description": "Event ID to update",
                    },
                    "summary": {
                        "type": "string",
                        "description": "New event title",
                    },
                    "description": {
                        "type": "string",
                        "description": "New event description",
                    },
                    "location": {
                        "type": "string",
                        "description": "New location",
                    },
                    "start_time": {
                        "type": "string",
                        "description": "New start time",
                    },
                    "end_time": {
                        "type": "string",
                        "description": "New end time",
                    },
                },
                "required": ["event_id"],
            },
        ),
        Tool(
            name="delete_event",
            description="Delete a calendar event",
            inputSchema={
                "type": "object",
                "properties": {
                    "calendar_id": {
                        "type": "string",
                        "description": "Calendar ID (default: 'primary')",
                        "default": "primary",
                    },
                    "event_id": {
                        "type": "string",
                        "description": "Event ID to delete",
                    },
                },
                "required": ["event_id"],
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
    """Handle tool execution."""
    try:
        if name=="list_calendar":
            result = calendar_service.calendarList().list().execute()
            calendars = [
                {
                    "id": cal["id"],
                    "summary": cal.get("summary", "No name"),
                    "primary": cal.get("primary", False),
                    "timezone": cal.get("timeZone", "UTC"),
                }
                for cal in result.get("items", [])
            ]
            return [TextContent(
                type="text",
                text=json.dumps(calendars, indent=2)
            )]
        elif name=="list_events":
            calendar_id = arguments.get("calendar_id", "primary")
            time_min = arguments.get("time_min", datetime.utcnow().isoformat() + "Z")
            time_max = arguments.get("time_max")
            max_results = arguments.get("max_results", 10)
            query = arguments.get("query")

            params = {
                "calendarId": calendar_id,
                "timeMin": time_min,
                "maxResults": max_results,
                "singleEvents": True,
                "orderBy": "startTime",
            }
            if time_max:
                params["timeMax"] = time_max
            if query:
                params["q"] = query
            
            result = calendar_service.events().list(**params).execute()

            events = [
                {
                    "id": event["id"],
                    "summary": event.get("summary", "Untitled"),
                    "description": event.get("description", ""),
                    "location": event.get("location", ""),
                    "start": event.get("start", {}),
                    "end": event.get("end", {}),
                    "attendees": [a["email"] for a in event.get("attendees", [])],
                    "htmlLink": event.get("htmlLink", ""),
                    "status": event.get("status", ""),
                }
                for event in result.get("items", [])
            ]
            return [TextContent(
                type="text",
                text=json.dumps(events, indent=2)
            )]
        elif name == "create_event":
            calendar_id = arguments.get("calendar_id", "primary")
            timezone = arguments.get("timezone", "UTC")
            
            event = {
                "summary": arguments["summary"],
                "description": arguments.get("description", ""),
                "location": arguments.get("location", ""),
                "start": {
                    "dateTime": arguments["start_time"],
                    "timeZone": timezone,
                },
                "end": {
                    "dateTime": arguments["end_time"],
                    "timeZone": timezone,
                },
            }

            if arguments.get("attendees"):
                event["attendees"] = [
                    {"email": email} for email in arguments["attendees"]
                ]

            result = calendar_service.events().insert(
                calendarId=calendar_id,
                body=event,
                sendUpdates="all" if arguments.get("attendees") else "none"
            ).execute()

            return [TextContent(
                type="text",
                text=f"✅ Event created!\nID: {result['id']}\nLink: {result.get('htmlLink', 'N/A')}"
            )]

        elif name == "update_event":
            calendar_id = arguments.get("calendar_id", "primary")
            event_id = arguments["event_id"]
            
            # Build update body with only provided fields
            event = {}
            if "summary" in arguments:
                event["summary"] = arguments["summary"]
            if "description" in arguments:
                event["description"] = arguments["description"]
            if "location" in arguments:
                event["location"] = arguments["location"]
            if "start_time" in arguments:
                event["start"] = {
                    "dateTime": arguments["start_time"],
                    "timeZone": arguments.get("timezone", "UTC"),
                }
            if "end_time" in arguments:
                event["end"] = {
                    "dateTime": arguments["end_time"],
                    "timeZone": arguments.get("timezone", "UTC"),
                }

            result = calendar_service.events().patch(
                calendarId=calendar_id,
                eventId=event_id,
                body=event,
            ).execute()

            return [TextContent(
                type="text",
                text=f"✅ Event updated!\nLink: {result.get('htmlLink', 'N/A')}"
            )]
        elif name == "delete_event":
            calendar_id = arguments.get("calendar_id", "primary")
            event_id = arguments["event_id"]

            calendar_service.events().delete(
                calendarId=calendar_id,
                eventId=event_id,
            ).execute()

            return [TextContent(
                type="text",
                text="✅ Event deleted successfully!"
            )]

        else:
            raise ValueError(f"Unknown tool: {name}")

    except Exception as e:
        return [TextContent(
            type="text",
            text=f"❌ Error: {str(e)}"
        )]
    

async def main():
    """Run MCP server"""

    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            initialization_options=server.create_initialization_options(),
        )


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())