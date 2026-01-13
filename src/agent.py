import json
from typing import Dict, List, Optional
from openai import AzureOpenAI, OpenAI
from src.config import (
    OPENAI_API_KEY,
    OPENAI_API_BASE,
    OPENAI_API_VERSION,
    AZURE_OPENAI_DEPLOYMENT_NAME
)
from src.document_processor import DocumentProcessor
from src.memory import session_memory
from src.tools import get_tools

class AIAgent:
    def __init__(self):
        if OPENAI_API_BASE:
            self.client = AzureOpenAI(
                api_key=OPENAI_API_KEY,
                api_version=OPENAI_API_VERSION,
                azure_endpoint=OPENAI_API_BASE
            )
            self.model = AZURE_OPENAI_DEPLOYMENT_NAME
        else:
            self.client = OpenAI(api_key=OPENAI_API_KEY)
            self.model = "gpt-4"

        self.document_processor = DocumentProcessor()
        self.document_processor.load_vector_store()
        self.tools = get_tools()

    def _execute_tool(self, tool_name: str, arguments: Dict) -> str:
        if tool_name == "search_documents":
            query = arguments.get("query", "")
            num_results = arguments.get("num_results", 3)

            results = self.document_processor.search_documents(query, k=num_results)

            formatted_results = "Retrieved information from documents:\n\n"
            for i, result in enumerate(results, 1):
                formatted_results += f"Source {i}: {result['source']}\n"
                formatted_results += f"Content: {result['content'][:500]}...\n\n"

            return formatted_results

        return "Tool not found"

    def process_query(self, query: str, session_id: Optional[str] = None) -> Dict:
        if session_id:
            session_memory.add_message(session_id, "user", query)
            conversation_history = session_memory.get_messages(session_id)
        else:
            conversation_history = [{"role": "user", "content": query}]

        system_message = {
            "role": "system",
            "content": """You are a helpful AI assistant that can answer questions about company policies, products, and documentation.

When a user asks a question:
1. Determine if you need to search documents to answer accurately
2. If the question is about company policies, product features, API documentation, or security guidelines, use the search_documents tool
3. If it's a general question you can answer directly, respond without using tools
4. Always provide clear, concise, and accurate answers
5. When using information from documents, cite the source

Be professional, helpful, and accurate in your responses."""
        }

        messages = [system_message] + conversation_history

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=self.tools,
            tool_choice="auto"
        )

        response_message = response.choices[0].message
        sources = []

        if response_message.tool_calls:
            messages.append(response_message)

            for tool_call in response_message.tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)

                tool_response = self._execute_tool(function_name, function_args)

                if function_name == "search_documents":
                    results = self.document_processor.search_documents(
                        function_args.get("query", ""),
                        k=function_args.get("num_results", 3)
                    )
                    sources = list(set([r["source"] for r in results]))

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": function_name,
                    "content": tool_response
                })

            final_response = self.client.chat.completions.create(
                model=self.model,
                messages=messages
            )

            answer = final_response.choices[0].message.content
        else:
            answer = response_message.content

        if session_id:
            session_memory.add_message(session_id, "assistant", answer)

        return {
            "answer": answer,
            "sources": sources
        }
