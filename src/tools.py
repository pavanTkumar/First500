from typing import List, Dict
import json

document_search_tool = {
    "type": "function",
    "function": {
        "name": "search_documents",
        "description": "Search through company documents including policies, FAQs, API documentation, and security guidelines. Use this when the user asks about company policies, product features, API usage, security practices, or any information that might be in the documents.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query to find relevant information in documents"
                },
                "num_results": {
                    "type": "integer",
                    "description": "Number of relevant document chunks to retrieve (default: 3)",
                    "default": 3
                }
            },
            "required": ["query"]
        }
    }
}

def get_tools() -> List[Dict]:
    return [document_search_tool]
