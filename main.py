"""
Main script
"""
import time
from pathlib import Path
from PIL import Image

from Llm import chat, summarize_chat, save_context, get_model_capabilities
import Llm
from webcam import get_cam
import conf_module

SYSTEM_PROMPT = conf_module.load_conf('SYSTEM_PROMPT')
DEFAULT_MODEL = conf_module.load_conf('DEFAULT_MODEL')

context_path = Path("context.json")

Llm.context = [{
    'role': 'system',
    'content': SYSTEM_PROMPT
}]

capabilities = get_model_capabilities()
print(capabilities)
if not "vision" in capabilities:
    print("please use a vision model")
    print(str(Llm.get_model_list()))
    exit()

retry = True
while retry:
    try:
        Llm.load()
        retry = False
    except:
        retry = True

print("model loaded")

# Main loop
while True:
    image_path = get_cam()
    print(image_path)

    save_context("Image updated", 'user', image_path=[image_path])
    print("image added to context")

    reply = chat("What would you do now? Provide the bracket with the action []!", 'user')
    print(reply)

    time.sleep(5)