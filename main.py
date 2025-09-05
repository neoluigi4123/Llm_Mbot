"""
Main script
"""
import time
from pathlib import Path
from PIL import Image

from Llm import chat, send_message, summarize_chat, save_context, get_model_capabilities
import Llm
from webcam import get_cam
import conf_module

SYSTEM_PROMPT = conf_module.load_conf('SYSTEM_PROMPT')

context_path = Path("context.json")

Llm.context = [{
    'role': 'system',
    'content': SYSTEM_PROMPT
}]

capabilities = get_model_capabilities()
if not "vision" in capabilities:
    print("please use a vision model")
    print(str(Llm.get_model_list()))
    exit()

# Main loop
while True:
    image_path = get_cam()
    save_context("Image updated", 'user', image_path=image_path)
    reply = chat("What would you do now?", 'user', thinking='False')
    time.sleep(5)