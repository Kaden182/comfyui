import json
from urllib import request

#This is the ComfyUI api prompt format.

#If you want it for a specific workflow you can "File -> Export (API)" in the interface.

#this is the one for the default workflow


def queue_prompt(prompt):
    p = {"prompt": prompt}

    # If the workflow contains API nodes, you can add a Comfy API key to the `extra_data`` field of the payload.
    # p["extra_data"] = {
    #     "api_key_comfy_org": "comfyui-87d01e28d*******************************************************"  # replace with real key
    # }
    # See: https://docs.comfy.org/tutorials/api-nodes/overview
    # Generate a key here: https://platform.comfy.org/login

    data = json.dumps(p).encode('utf-8')
    req =  request.Request("http://127.0.0.1:8188/prompt", data=data)
    request.urlopen(req)

# 保存为 prompt.json
with open("/home/kaden/ComfyUI/图生图.json", "r", encoding="utf-8") as f:
    prompt_text = f.read()

prompt = json.loads(prompt_text)

#set the text prompt for our positive CLIPTextEncode
prompt["6"]["inputs"]["text"] = "photograph of victorian woman with wings, sky clouds, meadow grass\n"

#set the seed for our KSampler node
prompt["3"]["inputs"]["seed"] = 5


queue_prompt(prompt)


