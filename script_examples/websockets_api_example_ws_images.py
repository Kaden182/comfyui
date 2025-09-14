#This is an example that uses the websockets api and the SaveImageWebsocket node to get images directly without
#them being saved to disk

import websocket #NOTE: websocket-client (https://github.com/websocket-client/websocket-client)
import uuid
import json
import urllib.request
import urllib.parse

server_address = "127.0.0.1:8188"
client_id = str(uuid.uuid4())

def queue_prompt(prompt):
    p = {"prompt": prompt, "client_id": client_id}
    data = json.dumps(p).encode('utf-8')
    req =  urllib.request.Request("http://{}/prompt".format(server_address), data=data)
    return json.loads(urllib.request.urlopen(req).read())

def get_image(filename, subfolder, folder_type):
    data = {"filename": filename, "subfolder": subfolder, "type": folder_type}
    url_values = urllib.parse.urlencode(data)
    with urllib.request.urlopen("http://{}/view?{}".format(server_address, url_values)) as response:
        return response.read()

def get_history(prompt_id):
    with urllib.request.urlopen("http://{}/history/{}".format(server_address, prompt_id)) as response:
        return json.loads(response.read())

def get_images(ws, prompt):
    prompt_id = queue_prompt(prompt)['prompt_id']
    output_images = {}
    current_node = ""
    while True:
        out = ws.recv()
        print(out)
        #import pdb;pdb.set_trace()
        if isinstance(out, str):
            message = json.loads(out)
            if message['type'] == 'executing':
                data = message['data']
                if data['prompt_id'] == prompt_id:
                    if data['node'] is None:
                        break #Execution is done
                    else:
                        current_node = data['node']
        else:
            # import pdb;pdb.set_trace()
            if current_node == '73':
                images_output = output_images.get(prompt_id, [])
                images_output.append(out[8:])
                output_images[prompt_id] = images_output
    return output_images


# 保存为 prompt.json
with open("/mnt/workspace/ComfyUI/script_examples/growth.json", "r", encoding="utf-8") as f:
    prompt_text = f.read()

    
    
prompt = json.loads(prompt_text)

#===提示词
#positive
prompt["18"]["inputs"]["text"] = "High quality,25-year-old woman,doctor,real skin,realistic lighting,"
#negative
prompt["60"]["inputs"]["text"] = "ng_deepnegative_v1_75t,(badhandv4:1.2),EasyNegative,(worst quality:2),blur,less quality"


#==K采样器
#seed
prompt["59"]["inputs"]["seed"] = 5180303530621
#de_noise
prompt["59"]["inputs"]["denoise"] = 0.6

#===随机噪波
prompt["42"]["inputs"]["noise_seed"] = 1093926143072810

#===输入图像
prompt["61"]["inputs"]["image"] = "/mnt/workspace/ComfyUI/input/wulei.jpeg"



ws = websocket.WebSocket()
ws.connect("ws://{}/ws?clientId={}".format(server_address, client_id))
images = get_images(ws, prompt)
ws.close() # for in case this example is used in an environment where it will be repeatedly called, like in a Gradio app. otherwise, you'll randomly receive connection timeouts
#Commented out code to display the output images:

# import pdb;pdb.set_trace()
for prompt_id in images:
    for image_data in images[prompt_id]:
        from PIL import Image
        import io
        image = Image.open(io.BytesIO(image_data))
        print(f"/mnt/workspace/ComfyUI/output/{prompt_id}.png")
        image.save(f"/mnt/workspace/ComfyUI/output/{prompt_id}.png")