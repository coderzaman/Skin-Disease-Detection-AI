import streamlit as st
import requests
from PIL import Image

# আপনার FastAPI সার্ভারের লিংক
API_URL = "http://backend:8000/analyze_skin"

# পেজের কনফিগারেশন (টাইটেল এবং আইকন)
st.set_page_config(
    page_title="DermaDetect AI",
    page_icon="🩺",
    layout="wide" # পেজটি ছড়ানো হবে
)

# হেডার সেকশন
st.title("🩺 DermaDetect AI")
st.subheader("Your AI-Powered Skin Disease Analyzer & Advisor")
st.markdown("Upload an image of a skin condition to get a CNN-powered diagnosis and personalized advice from our LLM.")

st.divider() # একটি সুন্দর আন্ডারলাইন

# পেজটিকে ২ ভাগে ভাগ করা (বাম ও ডান কলাম)
col1, col2 = st.columns(2)

# বাম দিকের কলাম: ছবি আপলোডের জন্য
with col1:
    st.header("Upload Image")
    uploaded_file = st.file_uploader("Choose a skin image...", type=["jpg", "jpeg", "png"])

    if uploaded_file is not None:
        # আপলোড করা ছবিটি স্ক্রিনে দেখানো
        image = Image.open(uploaded_file)
        st.image(image, caption="Uploaded Image", use_container_width=True)
        
        # অ্যানালাইজ বাটন
        analyze_button = st.button("🔍 Analyze Skin Condition", type="primary", use_container_width=True)

# ডান দিকের কলাম: রেজাল্ট দেখানোর জন্য
with col2:
    st.header("AI Analysis Result")
    
    if uploaded_file is not None and analyze_button:
        # অ্যানালাইসিস চলাকালীন লোডিং স্পিনার দেখানো
        with st.spinner("Analyzing image and generating advice... Please wait."):
            try:
                # ছবিটিকে API-তে পাঠানোর জন্য প্রস্তুত করা
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                response = requests.post(API_URL, files=files)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # ডেটা এক্সট্রাক্ট করা
                    disease = data.get("disease", "Unknown")
                    confidence = data.get("confidence", 0.0) * 100
                    recommendations = data.get("recommendations", "N/A")
                    next_steps = data.get("next_steps", "N/A")
                    tips = data.get("tips", "N/A")
                    
                    # সফল হওয়ার মেসেজ
                    st.success("Analysis Complete!")
                    
                    # হাইলাইটেড বক্সে রোগের নাম ও কনফিডেন্স দেখানো
                    st.metric(label="Detected Condition", value=disease, delta=f"{confidence:.2f}% Confidence", delta_color="normal")
                    
                    st.markdown("---")
                    
                    # সুন্দর বক্স (Expander) আকারে বিস্তারিত তথ্য দেখানো
                    with st.expander("📝 AI Recommendations", expanded=True):
                        st.write(recommendations)
                        
                    with st.expander("🚶‍♂️ Next Steps", expanded=True):
                        st.write(next_steps)
                        
                    with st.expander("💡 Home Care & Tips", expanded=True):
                        st.write(tips)
                        
                else:
                    st.error(f"Error from API: {response.text}")
            except Exception as e:
                st.error(f"Failed to connect to backend. Is FastAPI running? Error: {e}")
    elif uploaded_file is None:
        st.info("👈 Please upload an image on the left and click 'Analyze' to see the results.")