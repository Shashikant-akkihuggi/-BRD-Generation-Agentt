from typing import List, Dict, Any
from datetime import datetime
from app.models import RequirementType, ExtractedItem, DataSource

class DocumentGenerator:
    """Generates structured BRD documents from extracted information."""
    
    def generate_brd(self, project_name: str, items: List[ExtractedItem], 
                     sources: List[DataSource], conflicts: List = None) -> Dict[str, Any]:
        """Generate a complete BRD document."""
        
        items_by_type = self._group_by_type(items)
        
        brd = {
            "title": f"Business Requirements Document - {project_name}",
            "generated_at": datetime.utcnow().isoformat(),
            "version": 1,
            "sections": {
                "executive_summary": self._generate_executive_summary(items, project_name),
                "business_objectives": self._generate_section(items_by_type.get(RequirementType.BUSINESS_OBJECTIVE, [])),
                "stakeholder_analysis": self._generate_stakeholder_analysis(sources, items),
                "functional_requirements": self._generate_requirements_section(items_by_type.get(RequirementType.FUNCTIONAL, [])),
                "non_functional_requirements": self._generate_requirements_section(items_by_type.get(RequirementType.NON_FUNCTIONAL, [])),
                "assumptions": self._generate_section(items_by_type.get(RequirementType.ASSUMPTION, [])),
                "success_metrics": self._generate_section(items_by_type.get(RequirementType.SUCCESS_METRIC, [])),
                "timeline": self._generate_timeline(sources),
                "conflicts": self._generate_conflicts_section(conflicts) if conflicts else None,
            }
        }
        
        return brd
    
    def _group_by_type(self, items: List[ExtractedItem]) -> Dict[RequirementType, List[ExtractedItem]]:
        """Group extracted items by type."""
        grouped = {}
        for item in items:
            if item.item_type not in grouped:
                grouped[item.item_type] = []
            grouped[item.item_type].append(item)
        return grouped
    
    def _generate_executive_summary(self, items: List[ExtractedItem], project_name: str) -> Dict[str, Any]:
        """Generate executive summary section."""
        objectives = [item for item in items if item.item_type == RequirementType.BUSINESS_OBJECTIVE]
        
        summary_text = f"This document outlines the business requirements for {project_name}. "
        summary_text += f"The project encompasses {len(items)} identified requirements across functional, "
        summary_text += f"non-functional, and business objective categories. "
        
        if objectives:
            summary_text += f"Key objectives include: {', '.join([obj.content[:50] + '...' for obj in objectives[:3]])}."
        
        return {
            "content": summary_text,
            "statistics": {
                "total_requirements": len(items),
                "functional": len([i for i in items if i.item_type == RequirementType.FUNCTIONAL]),
                "non_functional": len([i for i in items if i.item_type == RequirementType.NON_FUNCTIONAL]),
            }
        }
    
    def _generate_section(self, items: List[ExtractedItem]) -> Dict[str, Any]:
        """Generate a generic section with items and citations."""
        return {
            "items": [
                {
                    "id": f"REQ-{item.id}",
                    "content": item.content,
                    "confidence": item.confidence_score,
                    "citation": {
                        "source_id": item.source_id,
                        "source_type": item.source.source_type.value if item.source else None,
                        "author": item.source.author if item.source else None,
                        "timestamp": item.source.timestamp.isoformat() if item.source and item.source.timestamp else None,
                    }
                }
                for item in items
            ]
        }
    
    def _generate_requirements_section(self, items: List[ExtractedItem]) -> Dict[str, Any]:
        """Generate requirements section with priority."""
        return {
            "items": [
                {
                    "id": f"REQ-{item.id}",
                    "content": item.content,
                    "priority": "High" if item.confidence_score > 0.8 else "Medium" if item.confidence_score > 0.5 else "Low",
                    "citation": {
                        "source_id": item.source_id,
                        "source_type": item.source.source_type.value if item.source else None,
                        "author": item.source.author if item.source else None,
                    }
                }
                for item in items
            ]
        }
    
    def _generate_stakeholder_analysis(self, sources: List[DataSource], items: List[ExtractedItem]) -> Dict[str, Any]:
        """Generate stakeholder analysis section."""
        authors = {}
        for source in sources:
            if source.author:
                if source.author not in authors:
                    authors[source.author] = {"contributions": 0, "sentiment": []}
                authors[source.author]["contributions"] += 1
        
        for item in items:
            if item.source and item.source.author and item.sentiment:
                authors[item.source.author]["sentiment"].append(item.sentiment.value)
        
        stakeholders = []
        for author, data in authors.items():
            sentiment_summary = "neutral"
            if data["sentiment"]:
                positive = data["sentiment"].count("positive")
                negative = data["sentiment"].count("negative")
                if positive > negative:
                    sentiment_summary = "positive"
                elif negative > positive:
                    sentiment_summary = "negative"
            
            stakeholders.append({
                "name": author,
                "contributions": data["contributions"],
                "overall_sentiment": sentiment_summary
            })
        
        return {"stakeholders": stakeholders}
    
    def _generate_timeline(self, sources: List[DataSource]) -> Dict[str, Any]:
        """Generate timeline section."""
        timestamps = [s.timestamp for s in sources if s.timestamp]
        
        if not timestamps:
            return {"content": "Timeline information not available from source data."}
        
        return {
            "project_start": min(timestamps).isoformat(),
            "latest_activity": max(timestamps).isoformat(),
            "total_days": (max(timestamps) - min(timestamps)).days
        }
    
    def _generate_conflicts_section(self, conflicts: List) -> Dict[str, Any]:
        """Generate conflicts section."""
        return {
            "total_conflicts": len(conflicts),
            "conflicts": [
                {
                    "id": f"CONFLICT-{c.id}",
                    "description": c.description,
                    "item1": c.item1.content if c.item1 else None,
                    "item2_id": c.item2_id,
                    "resolved": bool(c.resolved)
                }
                for c in conflicts
            ]
        }
    
    def generate_traceability_matrix(self, items: List[ExtractedItem]) -> List[Dict[str, Any]]:
        """Generate requirement traceability matrix."""
        matrix = []
        for item in items:
            matrix.append({
                "requirement_id": f"REQ-{item.id}",
                "requirement_type": item.item_type.value,
                "content": item.content,
                "source_type": item.source.source_type.value if item.source else None,
                "source_author": item.source.author if item.source else None,
                "source_timestamp": item.source.timestamp.isoformat() if item.source and item.source.timestamp else None,
                "confidence": item.confidence_score,
            })
        return matrix
