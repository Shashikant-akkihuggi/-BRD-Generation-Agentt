# Usage Guide

## Getting Started

### 1. Create a Project

Start by creating a new project with relevant keywords that will help filter relevant information:

```bash
curl -X POST http://localhost:8000/api/projects \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Mobile Banking App",
    "description": "New mobile banking application",
    "keywords": ["authentication", "payment", "security", "mobile"]
  }'
```

### 2. Ingest Data

Add data from various sources:

#### Upload Files
```bash
curl -X POST http://localhost:8000/api/ingestion/1/upload \
  -F "file=@requirements.pdf"
```

#### Add Manual Content
```bash
curl -X POST http://localhost:8000/api/ingestion/1/manual \
  -H "Content-Type: application/json" \
  -d '{
    "source_type": "slack",
    "source_id": "general-channel",
    "content": "The system must support biometric authentication for mobile users.",
    "author": "product@company.com",
    "timestamp": "2024-01-15T10:00:00Z"
  }'
```

### 3. Detect Conflicts

Check for conflicting requirements:

```bash
curl -X POST http://localhost:8000/api/ingestion/1/detect-conflicts
```

### 4. Generate BRD

Generate the Business Requirements Document:

```bash
curl -X POST http://localhost:8000/api/documents/1/generate
```

### 5. View Document

Retrieve the generated document:

```bash
curl http://localhost:8000/api/documents/1/documents
```

### 6. Edit Document

Make changes using natural language:

```bash
curl -X POST http://localhost:8000/api/editing/1/edit \
  -H "Content-Type: application/json" \
  -d '{
    "instruction": "Add a requirement about GDPR compliance",
    "section": "non_functional_requirements"
  }'
```

### 7. Export Document

Export in your preferred format:

```bash
# Export as Markdown
curl http://localhost:8000/api/documents/1/export/markdown -o brd.md

# Export as JSON
curl http://localhost:8000/api/documents/1/export/json -o brd.json
```

## Example Workflow

1. Create project with keywords
2. Upload meeting transcripts, emails, documents
3. Add manual entries from Slack/Teams
4. Detect conflicts
5. Generate initial BRD
6. Review and edit using natural language
7. Export final version
8. Generate traceability matrix for stakeholders

## Tips

- Use specific keywords to improve filtering accuracy
- Add context-rich content for better extraction
- Review conflicts before finalizing
- Use version history to track changes
- Export traceability matrix for compliance
