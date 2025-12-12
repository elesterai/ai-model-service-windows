import streamlit as st
import requests
from PIL import Image
import io
import base64

FASTAPI_URL = "http://localhost:8000/predict"

st.set_page_config(page_title="AI Model Service UI - YOLOv8", layout="centered")

st.title("🕵️‍♀️ AI Model Service - YOLOv8 Object Detection")
st.markdown("""
    Upload an image, and let our YOLOv8 model detect objects for you!
    Powered by FastAPI and deployed on Kubernetes with GPU support.
""")

uploaded_file = st.file_uploader("Choose an image...", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # Display uploaded image
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Original Image", use_column_width=True)
    st.write("")

    if st.button("Detect Objects"):
        with st.spinner("Detecting objects..."):
            try:
                # Prepare file for POST request
                image_bytes = io.BytesIO()
                image.save(image_bytes, format=image.format)
                image_bytes.seek(0)

                files = {"file": (uploaded_file.name, image_bytes, uploaded_file.type)}
                
                response = requests.post(FASTAPI_URL, files=files)
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # 1. Display Annotated Image
                    if "annotated_image_base64" in result:
                        img_data = base64.b64decode(result["annotated_image_base64"])
                        annotated_img = Image.open(io.BytesIO(img_data))
                        st.image(annotated_img, caption="Detected Objects", use_column_width=True)
                    
                    st.success("Detection Completed!")
                    
                    # 2. Display Device Info
                    if "device_used" in result:
                        st.info(f"Computation Device: {result['device_used']}")

                    # 3. Display Detections List
                    if "detections" in result and result["detections"]:
                        st.subheader("Detected Objects List:")
                        for det in result["detections"]:
                            st.write(f"- **{det['class_name']}**: {det['confidence']:.2f}")
                    else:
                        st.warning("No objects detected.")
                        
                else:
                    st.error(f"Error during detection: {response.status_code} - {response.text}")
            except requests.exceptions.ConnectionError:
                st.error("Could not connect to the FastAPI service. Is it running?")
            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")