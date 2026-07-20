"""RAG helpers for the monitoring homework.

Supports both OpenAI Responses API and Chat Completions (for providers
like DeepSeek that only expose chat.completions).
"""

import os

INSTRUCTIONS = '''
Your task is to answer questions from the course participants
based on the provided context.

Use the context to find relevant information and provide accurate
answers. If the answer is not found in the context,
respond with "I don't know."
'''

PROMPT_TEMPLATE = '''
QUESTION: {question}

CONTEXT:
{context}
'''.strip()


class RAGBase:

    def __init__(
        self,
        index,
        llm_client,
        instructions=INSTRUCTIONS,
        prompt_template=PROMPT_TEMPLATE,
        model=None,
    ):
        self.index = index
        self.llm_client = llm_client
        self.instructions = instructions
        self.prompt_template = prompt_template
        self.model = model or os.getenv("LLM_MODEL", "gpt-5.4-mini")
        # Prefer responses API when available (OpenAI); fall back to chat.
        self._use_responses = hasattr(llm_client, "responses") and os.getenv(
            "USE_CHAT_COMPLETIONS", ""
        ).lower() not in ("1", "true", "yes")
        # Force chat when base_url points at non-OpenAI hosts
        base = str(getattr(llm_client, "base_url", "") or "")
        if any(h in base for h in ("deepseek", "together", "fireworks", "localhost")):
            self._use_responses = False
        if os.getenv("USE_CHAT_COMPLETIONS", "").lower() in ("1", "true", "yes"):
            self._use_responses = False

    def search(self, query, num_results=5):
        return self.index.search(query, num_results=num_results)

    def build_context(self, search_results):
        lines = []

        for doc in search_results:
            lines.append(doc['filename'])
            lines.append(doc['content'])
            lines.append('')

        return '\n'.join(lines).strip()

    def build_prompt(self, query, search_results):
        context = self.build_context(search_results)
        return self.prompt_template.format(
            question=query, context=context
        )

    def llm(self, prompt):
        if self._use_responses:
            input_messages = [
                {'role': 'developer', 'content': self.instructions},
                {'role': 'user', 'content': prompt}
            ]
            response = self.llm_client.responses.create(
                model=self.model,
                input=input_messages
            )
            return response

        # Chat Completions path (DeepSeek and most OpenAI-compatible APIs)
        messages = [
            {'role': 'system', 'content': self.instructions},
            {'role': 'user', 'content': prompt},
        ]
        response = self.llm_client.chat.completions.create(
            model=self.model,
            messages=messages,
        )
        return response

    def get_output_text(self, response):
        """Normalize output text across Responses and Chat Completions APIs."""
        if hasattr(response, "output_text") and response.output_text is not None:
            return response.output_text
        return response.choices[0].message.content

    def get_usage(self, response):
        """Normalize token usage across APIs.

        Returns (input_tokens, output_tokens).
        """
        usage = getattr(response, "usage", None)
        if usage is None:
            return 0, 0
        # Responses API style
        if hasattr(usage, "input_tokens"):
            return int(usage.input_tokens or 0), int(usage.output_tokens or 0)
        # Chat Completions style
        return (
            int(getattr(usage, "prompt_tokens", 0) or 0),
            int(getattr(usage, "completion_tokens", 0) or 0),
        )

    def rag(self, query):
        search_results = self.search(query)
        prompt = self.build_prompt(query, search_results)
        response = self.llm(prompt)
        return self.get_output_text(response)
