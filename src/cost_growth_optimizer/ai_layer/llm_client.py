"""
LLM Client for "Chat with Data" features.
Uses Hugging Face Inference API (Free Tier).
"""

import os
import json
from typing import Dict, Optional, Generator
from huggingface_hub import InferenceClient
from dotenv import load_dotenv

load_dotenv()

class CostGrowthLLM:
    """
    Client for interacting with LLM to explain optimization results.
    """
    
    def __init__(self, api_token: Optional[str] = None, model_id: str = "mistralai/Mistral-7B-Instruct-v0.3"):
        self.token = api_token or os.getenv("HUGGINGFACE_API_TOKEN")
        self.model_id = model_id
        
        if not self.token:
            print("Warning: HUGGINGFACE_API_TOKEN not found. Chat features will be disabled.")
            self.client = None
        else:
            self.client = InferenceClient(token=self.token)

    def is_configured(self) -> bool:
        return self.client is not None

    def stream_chat(self, messages: list) -> Generator[str, None, None]:
        """
        Stream response from LLM given a list of messages.
        messages format: [{"role": "user", "content": "..."}, ...]
        """
        if not self.client:
            yield "⚠️ API Token not configured. Please add HUGGINGFACE_API_TOKEN to .env"
            return

        try:
            stream = self.client.chat_completion(
                model=self.model_id,
                messages=messages,
                max_tokens=500,
                stream=True
            )
            
            for chunk in stream:
                content = chunk.choices[0].delta.content
                if content:
                    yield content
                    
        except Exception as e:
            yield f"❌ Error communicating with LLM: {str(e)}"

    def explain_scenario(self, scenario_summary: Dict, user_question: str = None) -> Generator[str, None, None]:
        """
        Generate an explanation for a specific optimization scenario.
        """
        
        # Construct context from the scenario data
        context = f"""
        You are a Strategy Consultant AI Assistant.
        Analyze this optimization result:
        
        Scenario: {scenario_summary.get('scenario_label', 'Default')}
        - Total Initiatives Selected: {scenario_summary.get('num_selected')}
        - Total Growth Value: ${scenario_summary.get('total_growth', 0):,.0f}
        - Total Cost: ${scenario_summary.get('total_cost', 0):,.0f}
        - Budget Used: {scenario_summary.get('budget_utilization', 0)*100:.1f}%
        - Risk Level: {scenario_summary.get('risk_utilization', 0)*100:.1f}% of max capacity
        
        Key selected initiatives (Top 5 by Growth):
        {json.dumps(scenario_summary.get('top_initiatives', []), indent=2)}
        """
        
        system_prompt = "You are a helpful, professional strategy consultant. Answer concise and insightful."
        
        if not user_question:
            user_question = "Summarize the key trade-offs in this strategy and why these initiatives were likely chosen."
            
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Context: {context}\n\nQuestion: {user_question}"}
        ]
        
        return self.stream_chat(messages)
