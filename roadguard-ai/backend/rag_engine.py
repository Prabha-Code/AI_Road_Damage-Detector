from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import os


class RAGEngine:
    """
    Retrieval Augmented Generation Engine for road repair knowledge.

    Retrieves relevant repair guidelines and recommendations based on damage type.
    """

    def __init__(self, knowledge_base_path="rag_data/road_repair_knowledge.txt"):
        """
        Initialize RAG engine with knowledge base.

        Args:
            knowledge_base_path: Path to knowledge base file
        """
        self.knowledge_base_path = knowledge_base_path
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.index = None
        self.docs = []

        self._load_knowledge_base()

    def _load_knowledge_base(self):
        """Load and index knowledge base documents."""
        if not os.path.exists(self.knowledge_base_path):
            print(f"Warning: Knowledge base file {self.knowledge_base_path} not found.")
            self.docs = []
            return

        with open(self.knowledge_base_path, "r", encoding="utf-8") as f:
            self.docs = [line.strip() for line in f.readlines() if line.strip()]

        if len(self.docs) == 0:
            print("Warning: Knowledge base is empty.")
            return

        print(f"Loaded {len(self.docs)} documents from knowledge base")

        # Create embeddings
        embeddings = self.model.encode(self.docs, convert_to_numpy=True)

        # Create FAISS index
        embedding_dim = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(embedding_dim)
        self.index.add(embeddings.astype(np.float32))

    def retrieve_info(self, query, top_k=3):
        """
        Retrieve relevant documents from knowledge base.

        Args:
            query: Query string (e.g., damage type or question)
            top_k: Number of top results to return

        Returns:
            List of relevant documents
        """
        if self.index is None or len(self.docs) == 0:
            return ["No knowledge base available. Please check road_repair_knowledge.txt"]

        # Encode query
        query_embedding = self.model.encode([query], convert_to_numpy=True)

        # Search
        distances, indices = self.index.search(query_embedding.astype(np.float32), top_k)

        # Retrieve documents
        results = [self.docs[i] for i in indices[0]]
        return results

    def generate_recommendations(self, damage_type, confidence):
        """
        Generate repair recommendations based on damage type and confidence.

        Args:
            damage_type: Type of road damage detected
            confidence: Model confidence score (0-1)

        Returns:
            Dictionary with recommendations
        """
        # Retrieve relevant documents
        docs = self.retrieve_info(damage_type, top_k=3)

        # Generate actionable recommendations
        recommendations = {
            "damage_type": damage_type,
            "confidence": confidence,
            "knowledge_base": docs,
            "action_items": self._get_action_items(damage_type),
            "priority_level": self._get_priority(damage_type, confidence)
        }

        return recommendations

    def _get_action_items(self, damage_type):
        """Get action items based on damage type."""
        action_map = {
            "Normal Road": [
                "Continue regular maintenance",
                "Schedule preventive inspections"
            ],
            "Crack": [
                "Fill cracks with sealant",
                "Apply crack filler within 2 weeks",
                "Schedule follow-up inspection in 3 months"
            ],
            "Pothole": [
                "Deploy emergency repair crew",
                "Install warning barriers immediately",
                "Complete patching within 48 hours",
                "Safety protocols: cones and warning signs required"
            ],
            "Severe Damage": [
                "URGENT: Close road section",
                "Schedule immediate infrastructure team",
                "Plan full resurfacing",
                "Divert traffic if necessary",
                "Estimated repair time: 5-7 days"
            ]
        }
        return action_map.get(damage_type, [])

    def _get_priority(self, damage_type, confidence):
        """Determine priority level for repair."""
        if damage_type == "Severe Damage":
            return "CRITICAL (Priority 1)"
        elif damage_type == "Pothole":
            return "HIGH (Priority 2)" if confidence > 0.8 else "MEDIUM (Priority 3)"
        elif damage_type == "Crack":
            return "MEDIUM (Priority 3)" if confidence > 0.7 else "LOW (Priority 4)"
        else:
            return "LOW (Priority 4)"


if __name__ == "__main__":
    # Test RAG engine
    rag = RAGEngine()

    # Test retrieval
    query = "Pothole damage repair"
    results = rag.retrieve_info(query, top_k=2)

    print("Query:", query)
    print("\nRetrieved documents:")
    for i, doc in enumerate(results, 1):
        print(f"{i}. {doc}\n")

    # Test recommendations
    recs = rag.generate_recommendations("Pothole", 0.92)
    print("\nRecommendations:")
    print(f"Damage: {recs['damage_type']}")
    print(f"Priority: {recs['priority_level']}")
    print(f"Actions: {recs['action_items']}")
