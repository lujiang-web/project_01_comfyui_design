import requests

# Get full history and find the successful one
url = 'http://127.0.0.1:8188/history'
response = requests.get(url, timeout=10)
history = response.json()

# Find entries with outputs
for prompt_id, data in reversed(list(history.items())):
    outputs = data.get("outputs", {})
    if outputs:
        print(f'Found completed prompt: {prompt_id}')
        for node_id, output in outputs.items():
            if "images" in output:
                for img in output["images"]:
                    filename = img["filename"]
                    print(f'Image: {filename}')

                    # Download image
                    view_url = f'http://127.0.0.1:8188/view'
                    params = {"filename": filename, "type": "output"}
                    img_response = requests.get(view_url, params=params, timeout=30)

                    save_path = f'cache/renders/{filename}'
                    with open(save_path, 'wb') as f:
                        f.write(img_response.content)
                    print(f'Saved to: {save_path}')
        break
