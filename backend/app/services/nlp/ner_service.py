"""
Named Entity Recognition (NER) service using PhoBERT
"""
from typing import List, Tuple
import torch
from transformers import AutoTokenizer, AutoModelForTokenClassification
import numpy as np

from app.models.schemas import Entity, EntityType
from app.core.config import settings


class NERService:
    """Named Entity Recognition service"""
    
    # Entity label mapping
    LABEL_MAP = {
        'B-PER': EntityType.PERSON,
        'I-PER': EntityType.PERSON,
        'B-ORG': EntityType.ORGANIZATION,
        'I-ORG': EntityType.ORGANIZATION,
        'B-LOC': EntityType.LOCATION,
        'I-LOC': EntityType.LOCATION,
        'B-DATE': EntityType.DATE,
        'I-DATE': EntityType.DATE,
        'B-MONEY': EntityType.MONEY,
        'I-MONEY': EntityType.MONEY,
        'B-EVENT': EntityType.EVENT,
        'I-EVENT': EntityType.EVENT,
        'O': None
    }
    
    def __init__(self):
        """Initialize NER service"""
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = None
        self.tokenizer = None
        self.loaded = False
        
    def load_model(self):
        """Load PhoBERT model for NER"""
        try:
            # Try to load fine-tuned model
            model_path = settings.NER_MODEL_PATH
            self.tokenizer = AutoTokenizer.from_pretrained(model_path)
            self.model = AutoModelForTokenClassification.from_pretrained(model_path)
            self.model.to(self.device)
            self.model.eval()
            self.loaded = True
            print(f"✓ NER model loaded from {model_path}")
        except Exception as e:
            # Fallback to base PhoBERT
            print(f"⚠ Could not load fine-tuned NER model: {e}")
            print("⚠ Using rule-based NER as fallback")
            self.loaded = False
    
    def extract_entities_ml(self, text: str, tokens: List[str]) -> List[Entity]:
        """
        Extract entities using ML model
        
        Args:
            text: Input text
            tokens: Tokenized text
            
        Returns:
            List of entities
        """
        if not self.loaded:
            return []
        
        try:
            # Tokenize for BERT
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True
            )
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Predict
            with torch.no_grad():
                outputs = self.model(**inputs)
                predictions = torch.argmax(outputs.logits, dim=2)
            
            # Convert predictions to entities
            entities = self._predictions_to_entities(
                text, 
                predictions[0].cpu().numpy(),
                inputs['input_ids'][0].cpu().numpy()
            )
            
            return entities
            
        except Exception as e:
            print(f"Error in ML-based NER: {e}")
            return []
    
    def extract_entities_rule_based(self, text: str, tokens: List[str]) -> List[Entity]:
        """
        Extract entities using rule-based approach (fallback)
        
        Args:
            text: Input text
            tokens: Tokenized text
            
        Returns:
            List of entities
        """
        entities = []
        
        # Pattern for Vietnamese person names (simplified)
        import re
        
        # Common Vietnamese surnames
        surnames = [
            'Nguyễn', 'Trần', 'Lê', 'Phạm', 'Hoàng', 'Huỳnh', 'Phan', 
            'Vũ', 'Võ', 'Đặng', 'Bùi', 'Đỗ', 'Hồ', 'Ngô', 'Dương', 'Lý'
        ]
        
        # Person name pattern
        person_pattern = r'\b(' + '|'.join(surnames) + r')\s+[A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ][a-zàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]+(?:\s+[A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ][a-zàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]+)*'
        
        for match in re.finditer(person_pattern, text):
            entities.append(Entity(
                text=match.group(),
                type=EntityType.PERSON,
                start=match.start(),
                end=match.end(),
                confidence=0.7
            ))
        
        # Organization pattern (simplified)
        org_keywords = ['Công ty', 'Tập đoàn', 'Tổng công ty', 'Ngân hàng', 'Bộ', 'Ủy ban', 'Viện', 'Trường']
        org_pattern = r'\b(' + '|'.join(org_keywords) + r')\s+[A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ][^\.,;!?]*'
        
        for match in re.finditer(org_pattern, text):
            entities.append(Entity(
                text=match.group().strip(),
                type=EntityType.ORGANIZATION,
                start=match.start(),
                end=match.end(),
                confidence=0.6
            ))
        
        # Location pattern
        location_keywords = ['thành phố', 'tỉnh', 'huyện', 'xã', 'phường', 'quận', 'đường']
        loc_pattern = r'\b(' + '|'.join(location_keywords) + r')\s+[A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ][^\.,;!?]*'
        
        for match in re.finditer(loc_pattern, text, re.IGNORECASE):
            entities.append(Entity(
                text=match.group().strip(),
                type=EntityType.LOCATION,
                start=match.start(),
                end=match.end(),
                confidence=0.65
            ))
        
        # Date pattern
        date_pattern = r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|\bngày\s+\d{1,2}\s+tháng\s+\d{1,2}\s+năm\s+\d{4}\b'
        
        for match in re.finditer(date_pattern, text, re.IGNORECASE):
            entities.append(Entity(
                text=match.group(),
                type=EntityType.DATE,
                start=match.start(),
                end=match.end(),
                confidence=0.8
            ))
        
        return entities
    
    def extract_entities(self, text: str, tokens: List[str]) -> List[Entity]:
        """
        Extract entities from text
        
        Args:
            text: Input text
            tokens: Tokenized text
            
        Returns:
            List of entities
        """
        # Try ML-based first
        entities = self.extract_entities_ml(text, tokens)
        
        # If no entities or model not loaded, use rule-based
        if not entities:
            entities = self.extract_entities_rule_based(text, tokens)
        
        # Remove duplicates and overlapping entities
        entities = self._remove_overlapping_entities(entities)
        
        return entities
    
    def _predictions_to_entities(
        self, 
        text: str, 
        predictions: np.ndarray,
        input_ids: np.ndarray
    ) -> List[Entity]:
        """Convert model predictions to Entity objects"""
        entities = []
        current_entity = None
        
        # Get tokens from input_ids
        tokens = self.tokenizer.convert_ids_to_tokens(input_ids)
        
        for idx, (token, pred_id) in enumerate(zip(tokens, predictions)):
            if token in ['[CLS]', '[SEP]', '[PAD]']:
                continue
            
            label = self.model.config.id2label.get(pred_id, 'O')
            entity_type = self.LABEL_MAP.get(label)
            
            if label.startswith('B-'):
                # Start of new entity
                if current_entity:
                    entities.append(current_entity)
                current_entity = {
                    'text': token,
                    'type': entity_type,
                    'start': idx,
                    'end': idx + 1
                }
            elif label.startswith('I-') and current_entity:
                # Continuation of entity
                current_entity['text'] += ' ' + token
                current_entity['end'] = idx + 1
            else:
                # Outside entity
                if current_entity:
                    entities.append(current_entity)
                    current_entity = None
        
        # Add last entity
        if current_entity:
            entities.append(current_entity)
        
        # Convert to Entity objects
        return [
            Entity(
                text=e['text'],
                type=e['type'],
                start=e['start'],
                end=e['end'],
                confidence=0.85
            )
            for e in entities
        ]
    
    def _remove_overlapping_entities(self, entities: List[Entity]) -> List[Entity]:
        """Remove overlapping entities, keeping the one with higher confidence"""
        if not entities:
            return []
        
        # Sort by start position
        sorted_entities = sorted(entities, key=lambda e: (e.start, -e.confidence))
        
        result = []
        last_end = -1
        
        for entity in sorted_entities:
            if entity.start >= last_end:
                result.append(entity)
                last_end = entity.end
        
        return result


# Singleton instance
ner_service = NERService()
