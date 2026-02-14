# API Documentation

## Base URL
`http://localhost:8000/api`

## Projects

### Create Project
```
POST /projects
Content-Type: application/json

{
  "name": "E-commerce Platform",
  "description": "New online shopping platform",
  "keywords": ["payment", "cart", "checkout"]
}
```

### List Projects
```
GET /projects
```

### Get Project
```
GET /projects/{project_id}
```

### Delete Project
```
DELETE /projects/{project_id}
```

## Data Ingestion

### Upload File
```
POST /ingestion/{project_id}/upload
Content-Type: multipart/form-data

file: <file>
```

### Add Manual Content
```
POST /ingestion/{project_id}/manual
Content-Type: application/json

{
  "source_type": "slack",
  "source_id": "channel-123",
  "content": "We need to implement user authentication...",
  "author": "john@example.com",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Detect Conflicts
```
POST /ingestion/{project_id}/detect-conflicts
```

## Documents

### Generate BRD
```
POST /documents/{project_id}/generate
```

### List Documents
```
GET /documents/{project_id}/documents
```

### Get Document
```
GET /documents/document/{document_id}
```

### Export Document
```
GET /documents/{project_id}/export/{format}
Formats: json, markdown
```

### Get Traceability Matrix
```
GET /documents/{project_id}/traceability
```

## Editing

### Edit Document
```
POST /editing/{document_id}/edit
Content-Type: application/json

{
  "instruction": "Add a requirement about two-factor authentication",
  "section": "functional_requirements"
}
```
