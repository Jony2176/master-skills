# A2UI Examples Reference

## Booking Confirmation Dialog

```json
{"surfaceUpdate": {"surfaceId": "booking", "components": [
  {"id": "root", "component": {"Column": {"children": {"explicitList": ["icon-row", "title", "details", "actions"]}}}},
  {"id": "icon-row", "component": {"Row": {"children": {"explicitList": ["check-icon"]}, "distribution": "center"}}},
  {"id": "check-icon", "component": {"Icon": {"name": {"literalString": "check"}}}},
  {"id": "title", "component": {"Text": {"text": {"literalString": "Booking Confirmed!"}, "usageHint": "h2"}}},
  {"id": "details", "component": {"Column": {"children": {"explicitList": ["date-row", "time-row", "guests-row"]}}}},
  {"id": "date-row", "component": {"Text": {"text": {"path": "/booking/dateDisplay"}}}},
  {"id": "time-row", "component": {"Text": {"text": {"path": "/booking/timeDisplay"}}}},
  {"id": "guests-row", "component": {"Text": {"text": {"path": "/booking/guestsDisplay"}}}},
  {"id": "actions", "component": {"Row": {"children": {"explicitList": ["add-calendar-btn", "done-btn"]}, "distribution": "spaceAround"}}},
  {"id": "add-calendar-btn", "component": {"Button": {"child": "calendar-text", "action": {"name": "add_to_calendar"}}}},
  {"id": "calendar-text", "component": {"Text": {"text": {"literalString": "Add to Calendar"}}}},
  {"id": "done-btn", "component": {"Button": {"child": "done-text", "primary": true, "action": {"name": "done"}}}},
  {"id": "done-text", "component": {"Text": {"text": {"literalString": "Done"}}}}
]}}
{"dataModelUpdate": {"surfaceId": "booking", "contents": [
  {"key": "booking", "valueMap": [
    {"key": "dateDisplay", "valueString": "📅 December 20, 2025"},
    {"key": "timeDisplay", "valueString": "🕐 7:00 PM"},
    {"key": "guestsDisplay", "valueString": "👥 2 guests"}
  ]}
]}}
{"beginRendering": {"surfaceId": "booking", "root": "root"}}
```

## Search Results with Actions

```json
{"surfaceUpdate": {"surfaceId": "search", "components": [
  {"id": "root", "component": {"Column": {"children": {"explicitList": ["search-header", "results-list"]}}}},
  {"id": "search-header", "component": {"Text": {"text": {"literalString": "Search Results"}, "usageHint": "h2"}}},
  {"id": "results-list", "component": {"List": {"children": {"template": {"dataBinding": "/results", "componentId": "result-card"}}}}},
  {"id": "result-card", "component": {"Card": {"child": "result-content"}}},
  {"id": "result-content", "component": {"Row": {"children": {"explicitList": ["result-info", "result-actions"]}, "distribution": "spaceBetween", "alignment": "center"}}},
  {"id": "result-info", "component": {"Column": {"children": {"explicitList": ["result-title", "result-desc"]}}}},
  {"id": "result-title", "component": {"Text": {"text": {"path": "/title"}, "usageHint": "h4"}}},
  {"id": "result-desc", "component": {"Text": {"text": {"path": "/description"}, "usageHint": "caption"}}},
  {"id": "result-actions", "component": {"Row": {"children": {"explicitList": ["view-btn", "save-btn"]}}}},
  {"id": "view-btn", "component": {"Button": {"child": "view-text", "action": {"name": "view_item", "context": [{"key": "itemId", "value": {"path": "/id"}}]}}}},
  {"id": "view-text", "component": {"Text": {"text": {"literalString": "View"}}}},
  {"id": "save-btn", "component": {"Button": {"child": "save-text", "action": {"name": "save_item", "context": [{"key": "itemId", "value": {"path": "/id"}}]}}}},
  {"id": "save-text", "component": {"Text": {"text": {"literalString": "Save"}}}}
]}}
{"dataModelUpdate": {"surfaceId": "search", "contents": [
  {"key": "results", "valueList": [
    {"valueMap": [
      {"key": "id", "valueString": "1"},
      {"key": "title", "valueString": "Italian Restaurant"},
      {"key": "description", "valueString": "Fine dining, 4.5 stars"}
    ]},
    {"valueMap": [
      {"key": "id", "valueString": "2"},
      {"key": "title", "valueString": "Sushi Bar"},
      {"key": "description", "valueString": "Japanese cuisine, 4.8 stars"}
    ]}
  ]}
]}}
{"beginRendering": {"surfaceId": "search", "root": "root"}}
```

## Settings Panel with Multiple Input Types

```json
{"surfaceUpdate": {"surfaceId": "settings", "components": [
  {"id": "root", "component": {"Column": {"children": {"explicitList": ["header", "settings-card"]}}}},
  {"id": "header", "component": {"Text": {"text": {"literalString": "Settings"}, "usageHint": "h1"}}},
  {"id": "settings-card", "component": {"Card": {"child": "settings-content"}}},
  {"id": "settings-content", "component": {"Column": {"children": {"explicitList": ["notifications-check", "volume-slider", "theme-choice", "divider", "save-row"]}}}},
  {"id": "notifications-check", "component": {"CheckBox": {"label": {"literalString": "Enable Notifications"}, "value": {"path": "/settings/notifications"}}}},
  {"id": "volume-slider", "component": {"Slider": {"value": {"path": "/settings/volume"}, "minValue": 0, "maxValue": 100}}},
  {"id": "theme-choice", "component": {"MultipleChoice": {"selections": {"path": "/settings/theme"}, "options": [
    {"key": "light", "label": {"literalString": "Light Mode"}},
    {"key": "dark", "label": {"literalString": "Dark Mode"}},
    {"key": "auto", "label": {"literalString": "Auto"}}
  ], "maxAllowedSelections": 1}}},
  {"id": "divider", "component": {"Divider": {}}},
  {"id": "save-row", "component": {"Row": {"children": {"explicitList": ["save-btn"]}, "distribution": "end"}}},
  {"id": "save-btn", "component": {"Button": {"child": "save-text", "primary": true, "action": {"name": "save_settings"}}}},
  {"id": "save-text", "component": {"Text": {"text": {"literalString": "Save Settings"}}}}
]}}
{"dataModelUpdate": {"surfaceId": "settings", "contents": [
  {"key": "settings", "valueMap": [
    {"key": "notifications", "valueBoolean": true},
    {"key": "volume", "valueNumber": 75},
    {"key": "theme", "valueList": [{"valueString": "auto"}]}
  ]}
]}}
{"beginRendering": {"surfaceId": "settings", "root": "root"}}
```

## Tabbed Interface

```json
{"surfaceUpdate": {"surfaceId": "profile", "components": [
  {"id": "root", "component": {"Tabs": {"tabItems": [
    {"title": {"literalString": "Profile"}, "child": "profile-tab"},
    {"title": {"literalString": "Activity"}, "child": "activity-tab"},
    {"title": {"literalString": "Settings"}, "child": "settings-tab"}
  ]}}},
  {"id": "profile-tab", "component": {"Column": {"children": {"explicitList": ["avatar-row", "name-field", "bio-field"]}}}},
  {"id": "avatar-row", "component": {"Row": {"children": {"explicitList": ["avatar"]}, "distribution": "center"}}},
  {"id": "avatar", "component": {"Image": {"url": {"path": "/user/avatarUrl"}, "usageHint": "avatar"}}},
  {"id": "name-field", "component": {"TextField": {"label": {"literalString": "Display Name"}, "text": {"path": "/user/name"}}}},
  {"id": "bio-field", "component": {"TextField": {"label": {"literalString": "Bio"}, "text": {"path": "/user/bio"}, "textFieldType": "longText"}}},
  {"id": "activity-tab", "component": {"Text": {"text": {"literalString": "Activity content here"}}}},
  {"id": "settings-tab", "component": {"Text": {"text": {"literalString": "Settings content here"}}}}
]}}
{"dataModelUpdate": {"surfaceId": "profile", "contents": [
  {"key": "user", "valueMap": [
    {"key": "name", "valueString": "Alice"},
    {"key": "bio", "valueString": "Software developer"},
    {"key": "avatarUrl", "valueString": "https://example.com/avatar.jpg"}
  ]}
]}}
{"beginRendering": {"surfaceId": "profile", "root": "root"}}
```

## DateTime Booking Form

```json
{"surfaceUpdate": {"surfaceId": "appointment", "components": [
  {"id": "root", "component": {"Column": {"children": {"explicitList": ["header", "form-card"]}}}},
  {"id": "header", "component": {"Text": {"text": {"literalString": "Schedule Appointment"}, "usageHint": "h1"}}},
  {"id": "form-card", "component": {"Card": {"child": "form-content"}}},
  {"id": "form-content", "component": {"Column": {"children": {"explicitList": ["date-input", "time-input", "notes-field", "submit-row"]}}}},
  {"id": "date-input", "component": {"DateTimeInput": {"value": {"path": "/appointment/date"}, "enableDate": true, "enableTime": false}}},
  {"id": "time-input", "component": {"DateTimeInput": {"value": {"path": "/appointment/time"}, "enableDate": false, "enableTime": true}}},
  {"id": "notes-field", "component": {"TextField": {"label": {"literalString": "Additional Notes"}, "text": {"path": "/appointment/notes"}, "textFieldType": "longText"}}},
  {"id": "submit-row", "component": {"Row": {"children": {"explicitList": ["cancel-btn", "submit-btn"]}, "distribution": "end"}}},
  {"id": "cancel-btn", "component": {"Button": {"child": "cancel-text", "action": {"name": "cancel"}}}},
  {"id": "cancel-text", "component": {"Text": {"text": {"literalString": "Cancel"}}}},
  {"id": "submit-btn", "component": {"Button": {"child": "submit-text", "primary": true, "action": {"name": "book_appointment"}}}},
  {"id": "submit-text", "component": {"Text": {"text": {"literalString": "Book Appointment"}}}}
]}}
{"dataModelUpdate": {"surfaceId": "appointment", "contents": [
  {"key": "appointment", "valueMap": [
    {"key": "date", "valueString": ""},
    {"key": "time", "valueString": ""},
    {"key": "notes", "valueString": ""}
  ]}
]}}
{"beginRendering": {"surfaceId": "appointment", "root": "root"}}
```

## Incremental Update Example

After initial render, update only specific components:

```json
{"surfaceUpdate": {"surfaceId": "main", "components": [
  {"id": "status-text", "component": {"Text": {"text": {"literalString": "Processing..."}}}}
]}}
```

Then update again:

```json
{"surfaceUpdate": {"surfaceId": "main", "components": [
  {"id": "status-text", "component": {"Text": {"text": {"literalString": "Complete!"}}}}
]}}
```

Only the `status-text` component updates, preserving other UI elements.
