import urllib.request
import json

# --- Message Types (Emulating google.genai.types) ---

class Part:
    def __init__(self, text):
        self.text = text

class Content:
    def __init__(self, role, parts):
        self.role = role
        self.parts = parts

class GenerateContentConfig:
    def __init__(self, system_instruction=None, tools=None):
        self.system_instruction = system_instruction
        self.tools = tools

# Schema system for function declarations
class Type:
    STRING = "STRING"
    NUMBER = "NUMBER"
    INTEGER = "INTEGER"
    BOOLEAN = "BOOLEAN"
    ARRAY = "ARRAY"
    OBJECT = "OBJECT"

class Schema:
    def __init__(self, type=None, description=None, properties=None, items=None):
        self.type = type
        self.description = description
        self.properties = properties
        self.items = items

class FunctionDeclaration:
    def __init__(self, name, description, parameters=None):
        self.name = name
        self.description = description
        self.parameters = parameters

class Tool:
    def __init__(self, function_declarations=None):
        self.function_declarations = function_declarations

# Function call response types
class FunctionCall:
    def __init__(self, name, args):
        self.name = name
        self.args = args

# This acts as the 'types' namespace so you can access types.Content
class _TypesModule:
    Part = Part
    Content = Content
    GenerateContentConfig = GenerateContentConfig
    Type = Type
    Schema = Schema
    FunctionDeclaration = FunctionDeclaration
    Tool = Tool
    FunctionCall = FunctionCall


# --- Response Types ---

class UsageMetadata:
    def __init__(self, prompt_token_count, candidates_token_count):
        self.prompt_token_count = prompt_token_count
        self.candidates_token_count = candidates_token_count

class GenerateContentResponse:
    def __init__(self, text, usage_metadata=None, function_calls=None):
        self.text = text
        self.usage_metadata = usage_metadata
        self.function_calls = function_calls


# --- Client Logic ---

class _Models:
    def generate_content(self, model=None, contents=None, config=None, **kwargs):
        url = "http://localhost:1234/v1/chat/completions"
        
        # Extract system instruction and tools from config if provided
        system_instruction = None
        tools = None
        
        if config:
            if hasattr(config, 'system_instruction'):
                system_instruction = config.system_instruction
            if hasattr(config, 'tools'):
                tools = config.tools  # This is a LIST of Tool objects
        
        # Build messages list
        messages = []
        
        # Add system prompt first if provided
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        
        # Add conversation messages
        if isinstance(contents, list):
            for msg in contents:
                # Extract text from the 'parts' list inside the Content object
                text_content = " ".join([part.text for part in msg.parts])
                messages.append({"role": msg.role, "content": text_content})
        else:
            # Fallback for simple string prompt
            messages.append({"role": "user", "content": contents})

        # Build function tools payload for OpenAI-compatible API
        # tools is a LIST of Tool objects, each with function_declarations
        tools_payload = None
        if tools and isinstance(tools, list):
            tools_payload = []
            for tool in tools:  # Iterate over list of Tool objects
                if hasattr(tool, 'function_declarations'):
                    for func_decl in tool.function_declarations:  # Each Tool has a list of FunctionDeclarations
                        tool_entry = {
                            "type": "function",
                            "function": {
                                "name": func_decl.name,
                                "description": func_decl.description,
                                "parameters": self._schema_to_dict(func_decl.parameters) if func_decl.parameters else {}
                            }
                        }
                        tools_payload.append(tool_entry)

        payload = {
            "model": "", 
            "messages": messages,
            # Disable Qwen thinking tags here
            "chat_template_kwargs": {"enable_thinking": False},
            "tool_choice": "auto"
        }
        
        # Add tools if provided
        if tools_payload:
            payload["tools"] = tools_payload

        try:
            data = json.dumps(payload).encode('utf-8')
            req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
            
            with urllib.request.urlopen(req) as response:
                result = json.loads(response.read().decode())
                
                usage_data = result.get('usage', {})
                metadata = UsageMetadata(
                    prompt_token_count=usage_data.get('prompt_tokens', 0),
                    candidates_token_count=usage_data.get('completion_tokens', 0)
                )
                
                # Extract the assistant's response
                choice = result['choices'][0]
                message = choice.get('message', {})
                
                # Check for function/tool calls in response
                function_calls = None
                
                # LM Studio/OpenAI returns tool_calls as an array
                if 'tool_calls' in message and message['tool_calls']:
                    function_calls = []
                    for tool_call in message['tool_calls']:
                        func = tool_call.get('function', {})
                        args = json.loads(func.get('arguments', '{}'))
                        function_calls.append(FunctionCall(func.get('name'), args))
                
                # Also check for legacy function_call format
                elif 'function_call' in message and message['function_call']:
                    func_call = message['function_call']
                    args = json.loads(func_call.get('arguments', '{}'))
                    function_calls = [FunctionCall(func_call.get('name'), args)]
                
                # Get text content
                text = message.get('content', '')
                
                return GenerateContentResponse(text, metadata, function_calls)

        except Exception as e:
            print(f"[ERROR] LM Studio connection failed: {e}")
            metadata = UsageMetadata(prompt_token_count=0, candidates_token_count=0)
            return GenerateContentResponse("LM Studio is not reachable on localhost:1234.", metadata, None)
    
    def _schema_to_dict(self, schema):
        """Convert Schema object to dictionary for API payload"""
        result = {}
        if schema.type:
            result['type'] = schema.type.lower()
        if schema.description:
            result['description'] = schema.description
        if schema.properties:
            result['properties'] = {}
            for key, prop in schema.properties.items():
                result['properties'][key] = self._schema_to_dict(prop)
        if schema.items:
            result['items'] = self._schema_to_dict(schema.items)
        return result

class _Client:
    def __init__(self, api_key=None):
        self.models = _Models()

# --- Setup Namespace ---
class _GenAiNamespace:
    Client = _Client
    
genai = genai = _GenAiNamespace()
# Attach types to the genai object so it's accessible via genai.types
types = _TypesModule()
