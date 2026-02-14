from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Project, Document, ExtractedItem, Conflict
from app.schemas import DocumentResponse
from app.services.generator import DocumentGenerator
from app.auth import require_editor, require_viewer
import io
import json

router = APIRouter()
generator = DocumentGenerator()

@router.post("/{project_id}/generate", response_model=DocumentResponse)
def generate_document(
    project_id: int, 
    current_user: dict = Depends(require_editor()),  # Editor or Admin can generate
    db: Session = Depends(get_db)
):
    """
    Generate BRD document for a project.
    Requires: Editor or Admin role.
    """
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    items = db.query(ExtractedItem).filter(ExtractedItem.project_id == project_id).all()
    conflicts = db.query(Conflict).filter(Conflict.project_id == project_id).all()
    
    if not items:
        raise HTTPException(status_code=400, detail="No extracted items found. Please ingest data first.")
    
    brd_content = generator.generate_brd(project.name, items, project.sources, conflicts)
    
    # Get latest version number
    latest_doc = db.query(Document).filter(
        Document.project_id == project_id
    ).order_by(Document.version.desc()).first()
    
    version = (latest_doc.version + 1) if latest_doc else 1
    
    document = Document(
        project_id=project_id,
        version=version,
        content=brd_content
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    
    return document

@router.get("/{project_id}/documents", response_model=List[DocumentResponse])
def list_documents(
    project_id: int, 
    current_user: dict = Depends(require_viewer()),  # All users can list
    db: Session = Depends(get_db)
):
    """
    List all document versions for a project.
    Requires: Any authenticated user.
    """
    documents = db.query(Document).filter(
        Document.project_id == project_id
    ).order_by(Document.version.desc()).all()
    return documents

@router.get("/document/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: int, 
    current_user: dict = Depends(require_viewer()),  # All users can read
    db: Session = Depends(get_db)
):
    """
    Get a specific document version.
    Requires: Any authenticated user.
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document

@router.get("/{project_id}/traceability")
def get_traceability_matrix(
    project_id: int, 
    current_user: dict = Depends(require_viewer()),  # All users can view
    db: Session = Depends(get_db)
):
    """
    Generate requirement traceability matrix.
    Requires: Any authenticated user.
    """
    items = db.query(ExtractedItem).filter(ExtractedItem.project_id == project_id).all()
    
    if not items:
        raise HTTPException(status_code=404, detail="No requirements found")
    
    matrix = generator.generate_traceability_matrix(items)
    return {"matrix": matrix}

@router.get("/{project_id}/export/{format}")
def export_document(
    project_id: int, 
    format: str, 
    current_user: dict = Depends(require_viewer()),  # All users can export
    db: Session = Depends(get_db)
):
    """
    Export document in specified format (json, markdown).
    Requires: Any authenticated user.
    """
    latest_doc = db.query(Document).filter(
        Document.project_id == project_id
    ).order_by(Document.version.desc()).first()
    
    if not latest_doc:
        raise HTTPException(status_code=404, detail="No document found")
    
    if format == "json":
        content = json.dumps(latest_doc.content, indent=2)
        media_type = "application/json"
        filename = f"brd_v{latest_doc.version}.json"
    elif format == "markdown":
        content = _convert_to_markdown(latest_doc.content)
        media_type = "text/markdown"
        filename = f"brd_v{latest_doc.version}.md"
    else:
        raise HTTPException(status_code=400, detail="Unsupported format")
    
    return StreamingResponse(
        io.BytesIO(content.encode()),
        media_type=media_type,
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

def _convert_to_markdown(content: dict) -> str:
    """Convert BRD content to Markdown format."""
    md = f"# {content['title']}\n\n"
    md += f"**Generated:** {content['generated_at']}\n"
    md += f"**Version:** {content['version']}\n\n"
    
    sections = content.get('sections', {})
    
    for section_name, section_data in sections.items():
        if section_data is None:
            continue
        
        title = section_name.replace('_', ' ').title()
        md += f"## {title}\n\n"
        
        if isinstance(section_data, dict):
            if 'content' in section_data:
                md += f"{section_data['content']}\n\n"
            
            if 'items' in section_data:
                for item in section_data['items']:
                    md += f"- **{item.get('id', 'N/A')}**: {item.get('content', '')}\n"
                md += "\n"
    
    return md
