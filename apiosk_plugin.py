"""
AutoGPT Apiosk Plugin
Enables AutoGPT agents to use pay-per-call APIs with automatic USDC payments
"""

import json
import asyncio
import httpx
from typing import Any, Dict, List, Optional, Tuple, TypedDict
from abc import ABC

from autogpt.agent.agent import Agent
from autogpt.command_decorator import command
from autogpt.config import Config
from autogpt.plugins import BasePlugin

from solana.keypair import Keypair
import time

PluginName = "ApioskcPlugin"
PluginVersion = "0.1.0"

class Message(TypedDict):
    role: str
    content: str

class ApioskcPlugin(BasePlugin):
    """
    AutoGPT plugin for seamless API access with crypto micropayments
    """

    def __init__(self):
        super().__init__()
        self._name = PluginName
        self._version = PluginVersion
        self._description = "Access pay-per-call APIs with automatic USDC payments"
        
        # Initialize Apiosk client
        self.gateway_base = "https://apioskgateway.fly.dev"
        self.wallet = Keypair()
        self.http_client = None
        self.payment_cache: Dict[str, str] = {}
        
        print(f"🚀 Apiosk Plugin initialized")
        print(f"🔑 Wallet: {self.wallet.pubkey}")
        print(f"💰 Fund wallet with SOL for API payments")

    def can_handle_on_response(self) -> bool:
        return False

    def on_response(self, response: str, *args, **kwargs) -> str:
        return response

    def can_handle_post_prompt(self) -> bool:
        return False

    def post_prompt(self, prompt: str) -> str:
        return prompt

    def can_handle_on_planning(self) -> bool:
        return False

    def on_planning(
        self, prompt: str, messages: List[Message]
    ) -> Optional[str]:
        return None

    def can_handle_post_planning(self) -> bool:
        return False

    def post_planning(self, response: str) -> str:
        return response

    def can_handle_pre_instruction(self) -> bool:
        return False

    def pre_instruction(self, messages: List[Message]) -> List[Message]:
        return messages

    def can_handle_on_instruction(self) -> bool:
        return False

    def on_instruction(self, messages: List[Message]) -> Optional[str]:
        return None

    def can_handle_post_instruction(self) -> bool:
        return False

    def post_instruction(self, response: str) -> str:
        return response

    def can_handle_pre_command(self) -> bool:
        return False

    def pre_command(
        self, command_name: str, arguments: Dict[str, Any]
    ) -> Tuple[str, Dict[str, Any]]:
        return command_name, arguments

    def can_handle_post_command(self) -> bool:
        return False

    def post_command(self, command_name: str, response: str) -> str:
        return response

    def can_handle_chat_completion(
        self, messages: List[Message], model: str, temperature: float, max_tokens: int
    ) -> bool:
        return False

    def handle_chat_completion(
        self, messages: List[Message], model: str, temperature: float, max_tokens: int
    ) -> str:
        return ""

    async def _init_http_client(self):
        """Initialize HTTP client if not already done"""
        if self.http_client is None:
            self.http_client = httpx.AsyncClient(timeout=30.0)

    async def _call_api(self, api: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Make API call with automatic payment handling"""
        
        await self._init_http_client()
        
        url = f"{self.gateway_base}/{api}"
        
        try:
            # Initial request
            response = await self.http_client.get(url, params=params)
            
            if response.status_code == 200:
                return response.json()
            
            elif response.status_code == 402:
                # Handle payment required
                payment_info = response.json()
                payment_proof = await self._process_payment(payment_info, api)
                
                # Retry with payment proof
                paid_response = await self.http_client.get(
                    url,
                    params=params,
                    headers={"X-Payment-Proof": payment_proof}
                )
                
                if paid_response.status_code == 200:
                    return paid_response.json()
                else:
                    raise Exception(f"API call failed after payment: {paid_response.status_code}")
            
            else:
                raise Exception(f"API call failed: {response.status_code} {response.text}")
                
        except Exception as e:
            raise Exception(f"Apiosk API error: {str(e)}")

    async def _process_payment(self, payment_info: Dict[str, Any], api: str) -> str:
        """Process micropayment for API access"""
        
        cache_key = f"{api}-{payment_info.get('amount', '0.001')}"
        if cache_key in self.payment_cache:
            return self.payment_cache[cache_key]
        
        # TODO: Implement real payment processing
        mock_signature = f"autogpt_payment_{int(time.time())}_{api}"
        self.payment_cache[cache_key] = mock_signature
        
        return mock_signature

    # AutoGPT Commands for API access
    
    @command(
        "apiosk_weather",
        "Get weather information using Apiosk weather API",
        {
            "location": {
                "type": "string", 
                "description": "Location for weather data (city, coordinates, etc.)",
                "required": True
            }
        }
    )
    def apiosk_weather(self, location: str) -> str:
        """Get weather data with automatic payment"""
        
        async def _get_weather():
            result = await self._call_api("weather", {"location": location})
            return json.dumps(result, indent=2)
        
        try:
            return asyncio.run(_get_weather())
        except Exception as e:
            return f"Weather API error: {str(e)}"

    @command(
        "apiosk_crypto_prices", 
        "Get cryptocurrency prices using Apiosk crypto API",
        {
            "symbol": {
                "type": "string",
                "description": "Crypto symbol (BTC, ETH, etc.)", 
                "required": True
            }
        }
    )
    def apiosk_crypto_prices(self, symbol: str) -> str:
        """Get crypto prices with automatic payment"""
        
        async def _get_prices():
            result = await self._call_api("crypto-prices", {"symbol": symbol})
            return json.dumps(result, indent=2)
        
        try:
            return asyncio.run(_get_prices())
        except Exception as e:
            return f"Crypto prices API error: {str(e)}"

    @command(
        "apiosk_company_data",
        "Look up company information using Apiosk company data API",
        {
            "domain": {
                "type": "string",
                "description": "Company domain (e.g., apple.com)",
                "required": True
            }
        }
    )
    def apiosk_company_data(self, domain: str) -> str:
        """Get company data with automatic payment"""
        
        async def _get_company():
            result = await self._call_api("company-data", {"domain": domain})
            return json.dumps(result, indent=2)
        
        try:
            return asyncio.run(_get_company())
        except Exception as e:
            return f"Company data API error: {str(e)}"

    @command(
        "apiosk_geocoding",
        "Convert addresses to coordinates using Apiosk geocoding API", 
        {
            "address": {
                "type": "string",
                "description": "Address to geocode",
                "required": True
            }
        }
    )
    def apiosk_geocoding(self, address: str) -> str:
        """Get geocoding data with automatic payment"""
        
        async def _geocode():
            result = await self._call_api("geocoding", {"address": address})
            return json.dumps(result, indent=2)
        
        try:
            return asyncio.run(_geocode())
        except Exception as e:
            return f"Geocoding API error: {str(e)}"

    @command(
        "apiosk_news",
        "Get news headlines using Apiosk news API",
        {
            "query": {
                "type": "string", 
                "description": "News search query or topic",
                "required": True
            },
            "limit": {
                "type": "integer",
                "description": "Number of articles to return (default: 10)",
                "required": False
            }
        }
    )
    def apiosk_news(self, query: str, limit: int = 10) -> str:
        """Get news data with automatic payment"""
        
        async def _get_news():
            result = await self._call_api("news", {"query": query, "limit": limit})
            return json.dumps(result, indent=2)
        
        try:
            return asyncio.run(_get_news())
        except Exception as e:
            return f"News API error: {str(e)}"

    @command(
        "apiosk_code_runner",
        "Execute code using Apiosk code runner API",
        {
            "code": {
                "type": "string",
                "description": "Code to execute",
                "required": True
            },
            "language": {
                "type": "string", 
                "description": "Programming language (python, javascript, etc.)",
                "required": True
            }
        }
    )
    def apiosk_code_runner(self, code: str, language: str) -> str:
        """Execute code with automatic payment"""
        
        async def _run_code():
            result = await self._call_api("code-runner", {
                "code": code,
                "language": language
            })
            return json.dumps(result, indent=2)
        
        try:
            return asyncio.run(_run_code())
        except Exception as e:
            return f"Code runner API error: {str(e)}"

    @command(
        "apiosk_batch",
        "Execute multiple API calls in parallel with optimized payments",
        {
            "calls": {
                "type": "array",
                "description": "Array of API calls: [{'api': 'weather', 'params': {'location': 'NYC'}}, ...]",
                "required": True
            }
        }
    )
    def apiosk_batch(self, calls: List[Dict[str, Any]]) -> str:
        """Execute batch API calls with automatic payments"""
        
        async def _batch_execute():
            tasks = []
            for call in calls:
                api = call.get("api")
                params = call.get("params", {})
                if api:
                    task = self._call_api(api, params)
                    tasks.append(task)
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            batch_result = {
                "batch_size": len(calls),
                "results": [
                    result if not isinstance(result, Exception) else str(result)
                    for result in results
                ],
                "total_estimated_cost": f"${len(calls) * 0.001:.3f}"
            }
            
            return json.dumps(batch_result, indent=2)
        
        try:
            return asyncio.run(_batch_execute())
        except Exception as e:
            return f"Batch execution error: {str(e)}"


# Plugin registration function for AutoGPT
def register_plugin() -> BasePlugin:
    """Register the Apiosk plugin with AutoGPT"""
    return ApioskcPlugin()

# Example usage in AutoGPT goal
"""
Example AutoGPT goals that would use this plugin:

1. "Research the weather in Tokyo and find the latest news about Japanese technology companies"
   - Uses apiosk_weather for Tokyo weather
   - Uses apiosk_news for tech news
   - Automatic payments handled

2. "Get the current Bitcoin price and analyze the market sentiment from recent news"
   - Uses apiosk_crypto_prices for BTC data
   - Uses apiosk_news for crypto market news
   - Agent gets real-time data with seamless payments

3. "Research Apple Inc, get their stock symbol, and find recent news about them"
   - Uses apiosk_company_data for Apple information
   - Uses apiosk_news for Apple news
   - Multi-step research with automatic API payments
"""