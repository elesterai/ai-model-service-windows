import requests
import sys
import argparse

def test_api(image_path, url="http://localhost:30007/predict"):
    print(f"Sending image: {image_path} to {url}...")
    
    try:
        with open(image_path, "rb") as f:
            files = {"file": f}
            response = requests.post(url, files=files)
        
        if response.status_code == 200:
            print("--- Success ---")
            print("Response:", response.json())
        else:
            print("--- Error ---")
            print(f"Status Code: {response.status_code}")
            print("Detail:", response.text)
            
    except Exception as e:
        print(f"Failed to connect: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI Model Service Client")
    parser.add_argument("image_path", help="Path to the image file (jpg/png)")
    parser.add_argument("--url", default="http://localhost:30007/predict", help="API Endpoint URL")
    
    args = parser.parse_args()
    test_api(args.image_path, args.url)
