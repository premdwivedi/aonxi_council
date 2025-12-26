import json
from typing import List

class TenantMemory:
    def __init__(self, memory_file_path: str):
        self.memory_file_path = memory_file_path
        with open(memory_file_path, 'r') as f:
            self.data = json.load(f)
        self.snippets = self.data.get("memory_snippets", [])

    def retrieve(self, query: str, top_k: int = 3) -> List[str]:
        # deeply minimal "retrieval" - in a real app this would be vector search
        # here we return all snippets for the LLM to filter, or simple keyword match
        # to ensure it fits in context, let's just dump the relevant ones if keywords match,
        # otherwise return everything (it's small enough).
        
        # Simple heuristic: if any word in query matches content or category
        query_terms = query.lower().split()
        scored_snippets = []
        
        for snippet in self.snippets:
            score = 0
            text = (snippet.get("content", "") + " " + snippet.get("category", "")).lower()
            for term in query_terms:
                if term in text:
                    score += 1
            scored_snippets.append((score, snippet))
            
        # Sort by score descending
        scored_snippets.sort(key=lambda x: x[0], reverse=True)
        
        # Format for context
        results = []
        for _, snippet in scored_snippets[:top_k]:
            results.append(f"[{snippet['category']}] {snippet['content']}")
            
        return results

    def get_all_context(self) -> str:
        """Returns all memory as a single string context block."""
        return "\n".join([f"- [{s['category']}] {s['content']}" for s in self.snippets])
