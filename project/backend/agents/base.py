import os
import json
import time
from openai import OpenAI, RateLimitError
from dotenv import load_dotenv

MODEL = "llama-3.3-70b-versatile"

def _call_with_retry(client_fn, max_retries=4, **kwargs):
    """Call an API with exponential backoff on rate limit errors."""
    for attempt in range(max_retries):
        try:
            return client_fn(**kwargs)
        except RateLimitError as e:
            wait = 2 ** attempt * 10  # 10s, 20s, 40s, 80s
            if attempt < max_retries - 1:
                time.sleep(wait)
            else:
                raise e

def execute_agent(system_prompt: str, user_input: str, tools: list = None, tool_map: dict = None, memory_context: list = None, context_kwargs: dict = None):
    """
    Executes the agent and returns a dict containing:
    - "response": final LLM response text
    - "reasoning": list of strings detailing tool execution
    """
    load_dotenv(override=True)
    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL", "https://api.groq.com/openai/v1")
    )

    messages = [{"role": "system", "content": system_prompt}]
    
    if memory_context:
        messages.extend(memory_context)
        
    messages.append({"role": "user", "content": user_input})
    
    kwargs = {
        "model": MODEL,
        "messages": messages,
    }
    
    if tools:
        kwargs["tools"] = tools
        kwargs["tool_choice"] = "auto"
        
    reasoning_logs = []
    
    try:
        response = _call_with_retry(client.chat.completions.create, **kwargs)
        message = response.choices[0].message
        
        if message.tool_calls:
            reasoning_logs.append(f"Agent decided to use tools: {[tc.function.name for tc in message.tool_calls]}")
            messages.append(message)
            for tool_call in message.tool_calls:
                function_name = tool_call.function.name
                raw_args = json.loads(tool_call.function.arguments)
                # Safe fallback: if LLM sends null/None for no-param tools, use empty dict
                arguments = raw_args if isinstance(raw_args, dict) else {}
                reasoning_logs.append(f"Executing {function_name} with parameters: {arguments}")
                
                tool_result_str = ""
                if tool_map and function_name in tool_map:
                    try:
                        if context_kwargs:
                            arguments.update(context_kwargs)
                        res = tool_map[function_name](**arguments)
                        tool_result_str = json.dumps(res)
                        reasoning_logs.append(f"Result of {function_name}: {tool_result_str}")
                    except Exception as e:
                        tool_result_str = json.dumps({"error": str(e)})
                        reasoning_logs.append(f"Error in {function_name}: {str(e)}")
                else:
                    tool_result_str = json.dumps({"error": f"Function {function_name} not found"})
                
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": function_name,
                    "content": tool_result_str
                })
            
            reasoning_logs.append("Synthesizing final answer based on tool outputs.")
            final_response = _call_with_retry(
                client.chat.completions.create,
                model=MODEL,
                messages=messages
            )
            return {
                "response": final_response.choices[0].message.content,
                "reasoning": reasoning_logs
            }
            
        return {
            "response": message.content,
            "reasoning": ["No tools were invoked; answered directly."]
        }
    except Exception as e:
        return {
            "response": f"Agent error: {str(e)}",
            "reasoning": [f"Execution failed: {str(e)}"]
        }
