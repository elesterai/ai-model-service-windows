import streamlit as st
import requests
from PIL import Image
import io
import base64

st.set_page_config(page_title="Hybrid AI Model Service", layout="wide")

# --- Sidebar Configuration ---
st.sidebar.title("⚙️ Configuration")
st.sidebar.markdown("Choose your inference engine:")

backend_mode = st.sidebar.radio(
    "Inference Backend",
    ("Local (Windows RTX 3070)", "Remote (Linux RTX 3090)")
)

if backend_mode == "Local (Windows RTX 3070)":
    # 預設 Local Kubernetes 內部通訊網址
    # 在同一個 Pod 內，Streamlit 呼叫 FastAPI 確實是 localhost:8000
    api_url = st.sidebar.text_input("Local API URL", "http://localhost:8000/predict")
    st.sidebar.success("Using Local GPU")
else:
    # 預設 Remote 網址 (使用者需要填入 SSH Tunnel 或 NodePort 的網址)
    # 假設使用者透過 SSH Tunnel 將遠端 8000 port 對應到本機 8001
    default_remote = "http://host.docker.internal:8001/predict" 
    api_url = st.sidebar.text_input("Remote API URL", default_remote)
    st.sidebar.info("Using Remote GPU (via SSH Tunnel or Public IP)")
    st.sidebar.markdown("""
    **Connection Tip:**
    If running this UI in Docker/WSL, use `host.docker.internal` to access Windows host ports.
    
    Ex: `ssh -L 8001:localhost:8000 user@remote-server`
    """)

st.sidebar.markdown("---")

# --- Main Content ---
st.title("🕵️‍♀️ Hybrid AI Model Service - YOLOv8")
st.markdown(f"""
    **Current Backend:** `{backend_mode}`  
    **API Endpoint:** `{api_url}`
""")

uploaded_file = st.file_uploader("Choose an image...", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    col1, col2 = st.columns(2)
    
    with col1:
        image = Image.open(uploaded_file)
        st.image(image, caption="Uploaded Image", use_column_width=True)

    if st.button("Detect Objects", type="primary"):
        with st.spinner(f"Sending request to {backend_mode}..."):
            try:
                # Prepare file
                image_bytes = io.BytesIO()
                image.save(image_bytes, format=image.format)
                image_bytes.seek(0)
                files = {"file": (uploaded_file.name, image_bytes, uploaded_file.type)}
                
                # Send Request
                response = requests.post(api_url, files=files, timeout=30) # Add timeout
                
                if response.status_code == 200:
                    result = response.json()
                    
                    with col2:
                        # Display Annotated Image
                        if "annotated_image_base64" in result:
                            img_data = base64.b64decode(result["annotated_image_base64"])
                            annotated_img = Image.open(io.BytesIO(img_data))
                            st.image(annotated_img, caption=f"Result from {result.get('device_used', 'Unknown')}", use_column_width=True)
                    
                    st.success("Detection Completed!")
                    
                    # Display Info
                    st.json({
                        "Backend": backend_mode,
                        "Device": result.get('device_used'),
                        "Detections": result.get('detections', [])
                    })
                        
                else:
                    st.error(f"Backend Error: {response.status_code} - {response.text}")
            
            except requests.exceptions.ConnectionError:
                st.error(f"❌ Failed to connect to {api_url}")
                st.warning("Tip: If using Remote, ensure SSH Tunnel is active or IP is correct.")
            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")
