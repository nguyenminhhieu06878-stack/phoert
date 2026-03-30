"""
Relation Extraction (RE) service
"""
from typing import List, Tuple
import re

from app.models.schemas import Entity, Relation, RelationType, KnowledgeTriplet


class RelationExtractionService:
    """Relation extraction service"""
    
    def __init__(self):
        """Initialize RE service"""
        self.relation_patterns = self._build_relation_patterns()
    
    def _build_relation_patterns(self):
        """Build regex patterns for relation extraction"""
        return {
            RelationType.WORK_FOR: [
                r'(.+?)\s+(?:làm việc tại|công tác tại|là|giữ chức|đảm nhiệm)\s+(.+)',
                r'(.+?)\s+(?:của|thuộc)\s+(.+)',
            ],
            RelationType.LOCATED_IN: [
                r'(.+?)\s+(?:ở|tại|nằm ở|nằm tại|thuộc)\s+(.+)',
                r'(.+?)\s+(?:,)\s+(thành phố|tỉnh|huyện|quận)\s+(.+)',
            ],
            RelationType.BORN_IN: [
                r'(.+?)\s+(?:sinh ra tại|sinh tại|quê ở|quê quán)\s+(.+)',
            ],
            RelationType.PARTICIPATE_IN: [
                r'(.+?)\s+(?:tham gia|tham dự|có mặt tại|dự)\s+(.+)',
            ],
            RelationType.LEAD_BY: [
                r'(.+?)\s+(?:do|được lãnh đạo bởi|dưới sự lãnh đạo của)\s+(.+)',
                r'(.+?)\s+(?:của|thuộc)\s+(.+?)\s+(?:lãnh đạo|quản lý)',
            ],
            RelationType.HAPPEN_AT: [
                r'(.+?)\s+(?:diễn ra tại|xảy ra tại|tổ chức tại)\s+(.+)',
                r'(.+?)\s+(?:vào|vào ngày|vào lúc)\s+(.+)',
            ],
        }
    
    def extract_relations(
        self, 
        text: str, 
        entities: List[Entity]
    ) -> Tuple[List[Relation], List[KnowledgeTriplet]]:
        """
        Extract relations from text and entities
        
        Args:
            text: Input text
            entities: List of extracted entities
            
        Returns:
            Tuple of (relations, triplets)
        """
        relations = []
        triplets = []
        
        # Pattern-based extraction
        pattern_relations = self._extract_by_patterns(text, entities)
        relations.extend(pattern_relations)
        
        # Entity pair-based extraction
        pair_relations = self._extract_by_entity_pairs(text, entities)
        relations.extend(pair_relations)
        
        # Convert relations to triplets
        triplets = self._relations_to_triplets(relations, entities)
        
        return relations, triplets
    
    def _extract_by_patterns(self, text: str, entities: List[Entity]) -> List[Relation]:
        """Extract relations using regex patterns"""
        relations = []
        
        for rel_type, patterns in self.relation_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    if len(match.groups()) >= 2:
                        subject = match.group(1).strip()
                        obj = match.group(2).strip()
                        
                        relations.append(Relation(
                            subject=subject,
                            predicate=rel_type,
                            object=obj,
                            confidence=0.7,
                            context=match.group(0)
                        ))
        
        return relations
    
    def _extract_by_entity_pairs(self, text: str, entities: List[Entity]) -> List[Relation]:
        """Extract relations between entity pairs"""
        relations = []
        
        # Check pairs of entities
        for i, ent1 in enumerate(entities):
            for ent2 in entities[i+1:]:
                # Skip if entities are too far apart
                if abs(ent1.start - ent2.start) > 100:
                    continue
                
                # Determine relation based on entity types
                rel_type = self._infer_relation_type(ent1, ent2, text)
                
                if rel_type:
                    # Extract context (sentence containing both entities)
                    context = self._extract_context(text, ent1, ent2)
                    
                    relations.append(Relation(
                        subject=ent1.text,
                        predicate=rel_type,
                        object=ent2.text,
                        confidence=0.6,
                        context=context
                    ))
        
        return relations
    
    def _infer_relation_type(
        self, 
        ent1: Entity, 
        ent2: Entity, 
        text: str
    ) -> RelationType:
        """Infer relation type based on entity types"""
        
        # PERSON - ORGANIZATION
        if ent1.type.value == "PERSON" and ent2.type.value == "ORGANIZATION":
            return RelationType.WORK_FOR
        
        # ORGANIZATION - LOCATION
        if ent1.type.value == "ORGANIZATION" and ent2.type.value == "LOCATION":
            return RelationType.LOCATED_IN
        
        # PERSON - LOCATION
        if ent1.type.value == "PERSON" and ent2.type.value == "LOCATION":
            # Check context for birth-related keywords
            context = text[max(0, ent1.start-50):min(len(text), ent2.end+50)]
            if any(kw in context.lower() for kw in ['sinh', 'quê', 'gốc']):
                return RelationType.BORN_IN
            return RelationType.LOCATED_IN
        
        # EVENT - LOCATION
        if ent1.type.value == "EVENT" and ent2.type.value == "LOCATION":
            return RelationType.HAPPEN_AT
        
        # EVENT - DATE
        if ent1.type.value == "EVENT" and ent2.type.value == "DATE":
            return RelationType.HAPPEN_AT
        
        # PERSON - EVENT
        if ent1.type.value == "PERSON" and ent2.type.value == "EVENT":
            return RelationType.PARTICIPATE_IN
        
        return None
    
    def _extract_context(self, text: str, ent1: Entity, ent2: Entity) -> str:
        """Extract sentence context containing both entities"""
        start = min(ent1.start, ent2.start)
        end = max(ent1.end, ent2.end)
        
        # Expand to sentence boundaries
        sentence_start = max(0, text.rfind('.', 0, start) + 1)
        sentence_end = text.find('.', end)
        if sentence_end == -1:
            sentence_end = len(text)
        
        return text[sentence_start:sentence_end].strip()
    
    def _relations_to_triplets(
        self, 
        relations: List[Relation], 
        entities: List[Entity]
    ) -> List[KnowledgeTriplet]:
        """Convert relations to knowledge triplets"""
        triplets = []
        
        # Create entity lookup
        entity_map = {e.text: e for e in entities}
        
        for rel in relations:
            # Find matching entities
            subj_entity = entity_map.get(rel.subject)
            obj_entity = entity_map.get(rel.object)
            
            # If exact match not found, try fuzzy match
            if not subj_entity:
                subj_entity = self._find_entity_fuzzy(rel.subject, entities)
            if not obj_entity:
                obj_entity = self._find_entity_fuzzy(rel.object, entities)
            
            if subj_entity and obj_entity:
                triplets.append(KnowledgeTriplet(
                    subject=subj_entity,
                    predicate=rel.predicate,
                    object=obj_entity,
                    confidence=rel.confidence,
                    source_text=rel.context
                ))
        
        return triplets
    
    def _find_entity_fuzzy(self, text: str, entities: List[Entity]) -> Entity:
        """Find entity using fuzzy matching"""
        text_lower = text.lower()
        for entity in entities:
            if text_lower in entity.text.lower() or entity.text.lower() in text_lower:
                return entity
        return None


# Singleton instance
re_service = RelationExtractionService()
