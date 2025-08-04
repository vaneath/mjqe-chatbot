import ollama
from typing import List, Dict, Optional
from app.config import settings


class LLMService:
    """Service for handling LLM operations using Ollama."""
    
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_MODEL
        self.client = ollama.Client(host=self.base_url)
    
    def generate_answer(self, query: str, context_docs: List[Dict], max_tokens: int = 1000) -> str:
        """
        Generate an answer based on the query and retrieved context documents.
        
        Args:
            query: User's question
            context_docs: List of relevant documents from vector search
            max_tokens: Maximum tokens for the response
            
        Returns:
            Generated answer as string
        """
        # Prepare context from documents
        context_text = self._prepare_context(context_docs)
        
        # Create the prompt
        prompt = self._create_prompt(query, context_text)
        
        try:
            # Generate response using Ollama
            response = self.client.generate(
                model=self.model,
                prompt=prompt,
                options={
                    'num_predict': max_tokens,
                    'temperature': 0.7,
                    'top_p': 0.9
                }
            )
            
            return response['response'].strip()
            
        except Exception as e:
            print(f"Error generating answer: {e}")
            return f"I apologize, but I encountered an error while generating the answer. Please try again. Error: {str(e)}"
    
    def _prepare_context(self, context_docs: List[Dict]) -> str:
        """
        Prepare context text from retrieved documents.
        
        Args:
            context_docs: List of document dictionaries
            
        Returns:
            Formatted context string
        """
        if not context_docs:
            return "No relevant information found."
        
        context_parts = []
        for i, doc in enumerate(context_docs, 1):
            text = doc.get('text', '').strip()
            source = doc.get('source', 'Unknown source')
            score = doc.get('score', 0)
            
            if text:
                context_parts.append(f"Document {i} (Source: {source}, Relevance: {score:.3f}):\n{text}\n")
        
        return "\n".join(context_parts)
    
    def _create_prompt(self, query: str, context: str) -> str:
        """
        Create a prompt for the LLM with context and query.
        
        Args:
            query: User's question
            context: Retrieved context documents
            
        Returns:
            Formatted prompt string
        """
        prompt = f"""You are a helpful knowledge assistant for an organization. Your task is to answer questions based on the provided context information.

        Context Information:
        {context}

        User Question: {query}

        Instructions:
        1. Answer the question based ONLY on the provided context information
        2. If the context doesn't contain enough information to answer the question, say "I don't have enough information to answer this question based on the available documents."
        3. Be concise but comprehensive
        4. If you reference information from the context, mention the source
        5. Use a helpful and professional tone

        Answer:"""
        
        return prompt
    
    def test_connection(self) -> Dict:
        """
        Test the connection to Ollama and check if the model is available.
        
        Returns:
            Dictionary with connection status and model info
        """
        try:
            # Test basic connection
            models = self.client.list()
            print(f"Raw models response: {models}")
            
            # Fix: Handle different response formats from ollama.list()
            model_names = []
            if hasattr(models, 'models'):
                # Newer versions return an object with 'models' attribute
                model_names = [model.model for model in models.models]
            elif isinstance(models, dict) and 'models' in models:
                # Some versions return a dict with 'models' key
                model_names = [model['model'] for model in models['models']]
            elif isinstance(models, list):
                # Handle if it's directly a list
                for model in models:
                    if hasattr(model, 'model'):
                        model_names.append(model.model)
                    elif isinstance(model, dict) and 'model' in model:
                        model_names.append(model['model'])
                    elif isinstance(model, str):
                        model_names.append(model)
            
            print(f"Extracted model names: {model_names}")
            
            if self.model in model_names:
                return {
                    'status': 'connected',
                    'model': self.model,
                    'available_models': model_names,
                    'message': f'Successfully connected to Ollama. Model "{self.model}" is available.'
                }
            else:
                return {
                    'status': 'model_not_found',
                    'model': self.model,
                    'available_models': model_names,
                    'message': f'Connected to Ollama but model "{self.model}" not found. Available models: {model_names}'
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'model': self.model,
                'error': str(e),
                'message': f'Failed to connect to Ollama at {self.base_url}. Error: {str(e)}'
            }
    
    def pull_model(self, model_name: Optional[str] = None) -> Dict:
        """
        Pull/download a model from Ollama registry.
        
        Args:
            model_name: Name of the model to pull (defaults to self.model)
            
        Returns:
            Dictionary with pull status
        """
        target_model = model_name or self.model
        
        try:
            print(f"Pulling model: {target_model}")
            # Pull the model
            response = self.client.pull(target_model)
            
            return {
                'status': 'success',
                'model': target_model,
                'message': f'Successfully pulled model "{target_model}"'
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'model': target_model,
                'error': str(e),
                'message': f'Failed to pull model "{target_model}". Error: {str(e)}'
            }


# Global instance
llm_service = LLMService()