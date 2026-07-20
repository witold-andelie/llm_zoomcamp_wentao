"""OpenTelemetry-instrumented RAG subclass for Module 5 homework."""

from opentelemetry import trace

from cost import compute_cost
from rag_helper import RAGBase

tracer = trace.get_tracer("llm-zoomcamp")


class RAGTraced(RAGBase):
    """Wraps rag / search / llm each in their own OTel span."""

    def search(self, query, num_results=5):
        with tracer.start_as_current_span("search") as span:
            span.set_attribute("query", query)
            span.set_attribute("num_results", num_results)
            results = super().search(query, num_results=num_results)
            span.set_attribute("results_count", len(results))
            return results

    def llm(self, prompt):
        with tracer.start_as_current_span("llm") as span:
            response = super().llm(prompt)
            input_tokens, output_tokens = self.get_usage(response)
            cost = compute_cost(input_tokens, output_tokens)
            span.set_attribute("input_tokens", input_tokens)
            span.set_attribute("output_tokens", output_tokens)
            span.set_attribute("cost", cost)
            span.set_attribute("model", self.model)
            return response

    def rag(self, query):
        with tracer.start_as_current_span("rag") as span:
            span.set_attribute("query", query)
            search_results = self.search(query)
            prompt = self.build_prompt(query, search_results)
            response = self.llm(prompt)
            answer = self.get_output_text(response)
            span.set_attribute("answer_length", len(answer or ""))
            return answer
