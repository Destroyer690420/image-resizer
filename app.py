"""
Bulk Image Resizer - Minimal UI
"""

import io
import zipfile
from PIL import Image
import streamlit as st

# Configuration
st.set_page_config(
    page_title="Bulk Image Resizer",
    page_icon="🖼️",
    layout="centered"
)

TARGET_SIZE = 1000

# Minimal dark theme CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap');
    
    * { font-family: 'Inter', sans-serif; }
    
    .stApp {
        background: linear-gradient(135deg, #0f0f1a 0%, #1a1a2e 100%);
    }
    
    .main-title {
        color: #667eea;
        font-size: 2rem;
        font-weight: 600;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .stFileUploader > div > div {
        background: rgba(102, 126, 234, 0.05);
        border: 2px dashed rgba(102, 126, 234, 0.3);
        border-radius: 12px;
    }
    
    .stButton > button, .stDownloadButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        font-weight: 600;
        border-radius: 10px;
        width: 100%;
    }
    
    #MainMenu, footer, header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


def process_image(image: Image.Image, bg_color: tuple) -> Image.Image:
    """Resize and center image on 1000x1000 canvas."""
    if image.mode in ('RGBA', 'LA', 'P'):
        background = Image.new('RGB', image.size, bg_color)
        if image.mode == 'P':
            image = image.convert('RGBA')
        if image.mode in ('RGBA', 'LA'):
            background.paste(image, mask=image.split()[-1])
        else:
            background.paste(image)
        image = background
    elif image.mode != 'RGB':
        image = image.convert('RGB')
    
    w, h = image.size
    scale = min(TARGET_SIZE / w, TARGET_SIZE / h)
    new_w, new_h = int(w * scale), int(h * scale)
    
    resized = image.resize((new_w, new_h), Image.Resampling.LANCZOS)
    canvas = Image.new('RGB', (TARGET_SIZE, TARGET_SIZE), bg_color)
    canvas.paste(resized, ((TARGET_SIZE - new_w) // 2, (TARGET_SIZE - new_h) // 2))
    
    return canvas


def create_zip(images: list) -> bytes:
    """Create ZIP from processed images."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        for name, img in images:
            img_buf = io.BytesIO()
            ext = name.lower().split('.')[-1]
            fmt = 'PNG' if ext == 'png' else 'WEBP' if ext == 'webp' else 'JPEG'
            img.save(img_buf, format=fmt, quality=95)
            zf.writestr(f"resized_{name}", img_buf.getvalue())
    buf.seek(0)
    return buf.getvalue()


# Initialize session state
if 'processed' not in st.session_state:
    st.session_state.processed = None
    st.session_state.zip_data = None

# UI
st.markdown('<h1 class="main-title">🖼️ Bulk Image Resizer</h1>', unsafe_allow_html=True)

# 1. File Upload
uploaded_files = st.file_uploader(
    "Upload Images",
    type=['jpg', 'jpeg', 'png', 'webp'],
    accept_multiple_files=True
)

st.markdown("<br>", unsafe_allow_html=True)

# 2. Process Button
if st.button("⚡ Process Images", disabled=not uploaded_files, use_container_width=True):
    processed = []
    bg_color = (255, 255, 255)  # White background
    
    progress = st.progress(0)
    for i, f in enumerate(uploaded_files):
        try:
            img = Image.open(f)
            processed.append((f.name, process_image(img, bg_color)))
        except Exception as e:
            st.error(f"Error: {f.name}")
        progress.progress((i + 1) / len(uploaded_files))
    progress.empty()
    
    if processed:
        st.session_state.processed = processed
        st.session_state.zip_data = create_zip(processed)
        st.success(f"✅ Processed {len(processed)} images")

st.markdown("<br>", unsafe_allow_html=True)

# 3. Download Button
if st.session_state.zip_data:
    st.download_button(
        "📥 Download All",
        data=st.session_state.zip_data,
        file_name="processed_images.zip",
        mime="application/zip",
        use_container_width=True
    )

st.markdown("<br>", unsafe_allow_html=True)

# 4. Clear All Button
if st.button("🗑️ Clear All", use_container_width=True):
    st.session_state.processed = None
    st.session_state.zip_data = None
    st.rerun()
