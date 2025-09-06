"""
Llm Function Script
"""
from ollama import Client
from ollama._types import ResponseError
import json
import re

import conf_module
import robot

# Constant:
LINK = conf_module.load_conf('LINK')
DEFAULT_MODEL = conf_module.load_conf('DEFAULT_MODEL')

ollama_client = Client(
    host=LINK
)

context = []

logs = []

def load(model: str = DEFAULT_MODEL):
    """Infer with a model in streaming to load it. Returns when the model output the first token."""
    if model is None:
        model = DEFAULT_MODEL

    # start a streaming chat
    stream = ollama_client.chat(
        model=model,
        messages=[{'role': 'user', 'content': 'Hi'}],
        stream=True
    )

    try:
        first = next(stream) # Fails if no stream

        stream.close()
    except StopIteration:
        pass

    return "model loaded"


def get_model_capabilities(model: str = DEFAULT_MODEL):
    if model is None:
        model = DEFAULT_MODEL

    info = ollama_client._request_raw("POST", "/api/show",json={"name":model}).json()
    capabilities = info["capabilities"]
    return capabilities


def summarize_chat(num: int = 10, model: str = DEFAULT_MODEL):
    """Summarize the first `num` messages (after system prompt) and replace them with a summary."""

    if len(context) <= num + 1:
        print("Not enough messages to summarize.")
        return

    system_msg = context[0]

    to_summarize = context[1:num+1]
    keep_rest = context[num+1:]

    summarization_prompt = (
        "Summarize the following conversation in a concise but clear way. "
        "Keep important details, but remove fluff. Make it short enough to fit in one message.\n\n"
        f"{json.dumps(to_summarize, ensure_ascii=False, indent=2)}"
    )

    response = ollama_client.chat(
        model=model,
        messages=[
            {"role": "system", "content": "You are a summarizer. Do not tell what you're about to do, summarize only."},
            {"role": "user", "content": summarization_prompt}
        ],
        think=False
    )

    summary_text = response["message"]["content"].strip()

    # Build new summarized context
    summarized_msg = {
        "role": "system",
        "content": f"(Summary of earlier conversation)\n{summary_text}"
    }

    new_context = [system_msg, summarized_msg] + keep_rest

    context.clear()
    context.extend(new_context)

    with open("/home/neo_luigi/Documents/Python_Llm/context.json", "w", encoding="utf-8") as f:
        json.dump(context, f, ensure_ascii=False, indent=2)


def save_context(content, role='user', image_path: list = None):
    if image_path:
        context.append({
            'role': role,
            'content': content,
            'images': image_path
        })
        
    else:
        context.append({
            'role': role,
            'content': content
        })

    try:
        data_str = json.dumps(context, ensure_ascii=False, indent=2)

        json.loads(data_str)

        path = "context.json"
        with open(path, "w", encoding="utf-8") as f:
            f.write(data_str)

    except Exception as e:
        raise RuntimeError(f"Couldn't save context: {e}")


def chat(content: str, role: str = 'user', model: str = DEFAULT_MODEL, num_retry_fail: int = 5):
    """Generate a reply from the LLM with optional multimodal tool calling.

    Args:
        content (str): The prompt given to the model.
        role (str, optional): The role to label the message with. 
            Options: 'user', 'assistant', 'system'. Defaults to 'user'.
        model (str, optional): The model to use for generation. Defaults to 'qwen3:8b'.
    Returns:
        str: The generated reply from the model.
    """
    if num_retry_fail >= 0:
        try:
            if model == None:
                model = DEFAULT_MODEL

            save_context(content, role=role)

            response = ollama_client.chat(
                model=model,
                messages=context,
                think=False,
                stream=False,
            )

            logs.append(response.model_dump(mode='json'))
            with open("logs.json", "w", encoding="utf-8") as f:
                json.dump(logs, f, ensure_ascii=False, indent=2)

            if response['message'].get('content'):
                save_context(response['message']['content'], 'assistant')
                result = response['message']['content']
                match = re.search(r"\[(.*?)\]", result)
                if match:
                    action = match.group(1)
                    robot.move(action)
                    print("Action:", action)
                else:
                    print("No action found")

                return(response['message']['content'])
                
        except ResponseError as e:
            if e.status_code == "524":
                num_retry_fail -= 1
    else:
        return("couldn't generate the message.")


def get_model_list():
    """Return a list of all available models on the Ollama server."""
    models_info = ollama_client.list()
    return [model["model"] for model in models_info.get("models", [])]