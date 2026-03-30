"""
Neo4j graph database service
"""
from typing import List, Dict, Any, Optional
from neo4j import GraphDatabase
from neo4j.exceptions import ServiceUnavailable

from app.core.config import settings
from app.models.schemas import (
    Entity, Relation, KnowledgeTriplet,
    GraphNode, GraphEdge, GraphData, GraphStats
)


class Neo4jService:
    """Neo4j database service"""
    
    def __init__(self):
        """Initialize Neo4j service"""
        self.driver = None
        self.connected = False
    
    def connect(self):
        """Connect to Neo4j database"""
        try:
            self.driver = GraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
            )
            # Test connection
            with self.driver.session() as session:
                session.run("RETURN 1")
            self.connected = True
            print(f"✓ Connected to Neo4j at {settings.NEO4J_URI}")
        except ServiceUnavailable as e:
            print(f"✗ Could not connect to Neo4j: {e}")
            self.connected = False
    
    def close(self):
        """Close Neo4j connection"""
        if self.driver:
            self.driver.close()
            self.connected = False
    
    def create_entity_node(self, entity: Entity) -> str:
        """
        Create entity node in graph
        
        Args:
            entity: Entity object
            
        Returns:
            Node ID
        """
        if not self.connected:
            self.connect()
        
        with self.driver.session() as session:
            result = session.run(
                """
                MERGE (e:Entity {text: $text, type: $type})
                ON CREATE SET e.created_at = datetime()
                ON MATCH SET e.updated_at = datetime()
                SET e.confidence = $confidence
                RETURN id(e) as node_id
                """,
                text=entity.text,
                type=entity.type.value,
                confidence=entity.confidence
            )
            record = result.single()
            return str(record["node_id"]) if record else None
    
    def create_relation_edge(self, relation: Relation) -> str:
        """
        Create relation edge in graph
        
        Args:
            relation: Relation object
            
        Returns:
            Edge ID
        """
        if not self.connected:
            self.connect()
        
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (s:Entity {text: $subject})
                MATCH (o:Entity {text: $object})
                MERGE (s)-[r:RELATION {type: $rel_type}]->(o)
                ON CREATE SET r.created_at = datetime()
                ON MATCH SET r.updated_at = datetime()
                SET r.confidence = $confidence, r.context = $context
                RETURN id(r) as edge_id
                """,
                subject=relation.subject,
                object=relation.object,
                rel_type=relation.predicate.value,
                confidence=relation.confidence,
                context=relation.context
            )
            record = result.single()
            return str(record["edge_id"]) if record else None
    
    def save_triplet(self, triplet: KnowledgeTriplet) -> bool:
        """
        Save knowledge triplet to graph
        
        Args:
            triplet: KnowledgeTriplet object
            
        Returns:
            Success status
        """
        try:
            # Create subject and object nodes
            self.create_entity_node(triplet.subject)
            self.create_entity_node(triplet.object)
            
            # Create relation
            relation = Relation(
                subject=triplet.subject.text,
                predicate=triplet.predicate,
                object=triplet.object.text,
                confidence=triplet.confidence,
                context=triplet.source_text
            )
            self.create_relation_edge(relation)
            
            return True
        except Exception as e:
            print(f"Error saving triplet: {e}")
            return False
    
    def save_triplets(self, triplets: List[KnowledgeTriplet]) -> int:
        """
        Save multiple triplets
        
        Args:
            triplets: List of triplets
            
        Returns:
            Number of successfully saved triplets
        """
        count = 0
        for triplet in triplets:
            if self.save_triplet(triplet):
                count += 1
        return count
    
    def find_entity(self, entity_text: str) -> Optional[GraphNode]:
        """Find entity by text"""
        if not self.connected:
            self.connect()
        
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (e:Entity {text: $text})
                RETURN id(e) as id, e.text as text, e.type as type, 
                       properties(e) as props
                """,
                text=entity_text
            )
            record = result.single()
            if record:
                return GraphNode(
                    id=str(record["id"]),
                    label=record["text"],
                    type=record["type"],
                    properties=dict(record["props"])
                )
        return None
    
    def find_relations(self, entity1: str, entity2: str) -> List[GraphEdge]:
        """Find relations between two entities"""
        if not self.connected:
            self.connect()
        
        edges = []
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (e1:Entity {text: $entity1})-[r:RELATION]->(e2:Entity {text: $entity2})
                RETURN id(r) as id, id(e1) as source, id(e2) as target,
                       r.type as type, properties(r) as props
                """,
                entity1=entity1,
                entity2=entity2
            )
            for record in result:
                edges.append(GraphEdge(
                    id=str(record["id"]),
                    source=str(record["source"]),
                    target=str(record["target"]),
                    type=record["type"],
                    properties=dict(record["props"])
                ))
        return edges
    
    def get_entity_neighbors(self, entity_text: str, depth: int = 1) -> GraphData:
        """Get entity and its neighbors"""
        if not self.connected:
            self.connect()
        
        nodes = []
        edges = []
        
        with self.driver.session() as session:
            result = session.run(
                f"""
                MATCH path = (e:Entity {{text: $text}})-[r:RELATION*1..{depth}]-(n:Entity)
                RETURN e, r, n
                """,
                text=entity_text
            )
            
            for record in result:
                # Process nodes and edges from path
                # Simplified version
                pass
        
        return GraphData(nodes=nodes, edges=edges)
    
    def execute_cypher(self, query: str, parameters: Dict[str, Any] = None) -> List[Dict]:
        """Execute custom Cypher query"""
        if not self.connected:
            self.connect()
        
        results = []
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            for record in result:
                results.append(dict(record))
        return results
    
    def get_graph_stats(self) -> GraphStats:
        """Get graph statistics"""
        if not self.connected:
            self.connect()
        
        with self.driver.session() as session:
            # Count nodes
            node_result = session.run("MATCH (n:Entity) RETURN count(n) as count")
            total_nodes = node_result.single()["count"]
            
            # Count edges
            edge_result = session.run("MATCH ()-[r:RELATION]->() RETURN count(r) as count")
            total_edges = edge_result.single()["count"]
            
            # Node types
            type_result = session.run(
                "MATCH (n:Entity) RETURN n.type as type, count(n) as count"
            )
            node_types = {record["type"]: record["count"] for record in type_result}
            
            # Edge types
            edge_type_result = session.run(
                "MATCH ()-[r:RELATION]->() RETURN r.type as type, count(r) as count"
            )
            edge_types = {record["type"]: record["count"] for record in edge_type_result}
            
            # Calculate metrics
            avg_degree = (2 * total_edges / total_nodes) if total_nodes > 0 else 0
            max_edges = total_nodes * (total_nodes - 1)
            density = (total_edges / max_edges) if max_edges > 0 else 0
            
            return GraphStats(
                total_nodes=total_nodes,
                total_edges=total_edges,
                node_types=node_types,
                edge_types=edge_types,
                avg_degree=avg_degree,
                density=density
            )
    
    def clear_graph(self):
        """Clear all nodes and edges (use with caution!)"""
        if not self.connected:
            self.connect()
        
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
            print("✓ Graph cleared")


# Singleton instance
neo4j_service = Neo4jService()
