import streamlit as st
import base64
import os
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from PIL import Image
import numpy as np
import io

st.set_page_config(page_title="UTS Keamanan Data", layout="wide")

# 🌸 CSS Styling
st.markdown("""
    <style>
    body {
        background-color: #ffe6f0;
    }
    .main {
        background-color: #ffe6f0;
    }
    h1 {
        text-align: center;
        color: #d63384;
        font-family: 'Trebuchet MS', sans-serif;
    }
    h2, h3 {
        color: #c2185b;
        font-family: 'Trebuchet MS', sans-serif;
    }
    .stTextInput>div>div>input, .stTextArea textarea {
        background-color: #fff0f5;
        border: 1px solid #f8bbd0;
        border-radius: 10px;
    }
    .stButton button {
        background-color: #f48fb1;
        color: white;
        border-radius: 10px;
        padding: 0.5rem 1.2rem;
        border: none;
        font-weight: bold;
    }
    .stButton button:hover {
        background-color: #ec407a;
        color: white;
    }
    .stRadio>div {
        background-color: #ffe6f0;
        padding: 0.5rem;
        border-radius: 10px;
    }
    .sidebar .sidebar-content {
        background-color: #ffe6f0;
    }
    </style>
""", unsafe_allow_html=True)

# 🌸 Header
st.title("🔐💖 UTS Keamanan Data & Informasi")
st.write("<p style='text-align:center; color:#c2185b;'>AES Encryption dan Steganografi LSB dengan tampilan manis 🎀</p>", unsafe_allow_html=True)

# 🌸 Menu tab
menu = st.tabs(["💡 AES (Kasus 1)", "🖼️ Steganografi LSB (Kasus 4)"])

# =============================
# Tab 1 - AES
# =============================
with menu[0]:
    st.subheader("AES Encryption / Decryption")
    plaintext = st.text_area("📝 Plaintext", placeholder="Masukkan teks untuk dienkripsi...")

    st.subheader("🔑 Kunci AES")
    key_option = st.radio("Pilih cara input kunci", ["Generate baru", "Masukkan manual"])

    key_bytes = b""
    key_b64 = ""

    if key_option == "Generate baru":
        key_length = st.selectbox("Pilih panjang kunci", ["AES-128 (16 byte)", "AES-192 (24 byte)", "AES-256 (32 byte)"])
        if key_length == "AES-128 (16 byte)":
            key_bytes = os.urandom(16)
        elif key_length == "AES-192 (24 byte)":
            key_bytes = os.urandom(24)
        else:
            key_bytes = os.urandom(32)
        key_b64 = base64.b64encode(key_bytes).decode('utf-8')
        st.success(f"✨ Kunci (Base64): {key_b64}")

    else:
        key_input = st.text_input("Masukkan kunci dalam Base64")
        if key_input:
            try:
                key_bytes = base64.b64decode(key_input)
                if len(key_bytes) not in (16, 24, 32):
                    st.error("❌ Panjang kunci tidak valid (harus 16, 24, atau 32 byte).")
                    key_bytes = b""
                else:
                    key_b64 = key_input
            except Exception:
                st.error("❌ Format Base64 tidak valid.")

    col1, col2 = st.columns(2)
    with col1:
        encrypt_btn = st.button("🔒 Enkripsi")
    with col2:
        decrypt_btn = st.button("🔓 Dekripsi")

    if encrypt_btn:
        if not plaintext or not key_bytes:
            st.error("Isi plaintext dan kunci terlebih dahulu.")
        else:
            cipher = AES.new(key_bytes, AES.MODE_ECB)
            ciphertext = cipher.encrypt(pad(plaintext.encode(), AES.block_size))
            ciphertext_b64 = base64.b64encode(ciphertext).decode()
            st.success("✅ Enkripsi Berhasil!")
            st.code(ciphertext_b64, language="text")

    if decrypt_btn:
        ciphertext_input = st.text_area("Masukkan ciphertext (Base64) untuk dekripsi")
        if not ciphertext_input or not key_bytes:
            st.error("Isi ciphertext dan kunci terlebih dahulu.")
        else:
            try:
                cipher = AES.new(key_bytes, AES.MODE_ECB)
                decrypted = unpad(cipher.decrypt(base64.b64decode(ciphertext_input)), AES.block_size).decode()
                st.success("✅ Dekripsi Berhasil!")
                st.code(decrypted, language="text")
            except Exception as e:
                st.error(f"❌ Dekripsi gagal: {e}")

# =============================
# Tab 2 - Steganografi (Kasus 4)
# =============================
with menu[1]:
    st.subheader("🖼️ Steganografi LSB")

    mode = st.radio("Pilih mode:", ["Sisipkan Pesan", "Ekstrak Pesan"])

    if mode == "Sisipkan Pesan":
        uploaded_file = st.file_uploader("Pilih gambar (PNG/JPG)", type=["png", "jpg", "jpeg"])
        secret_message = st.text_area("Pesan rahasia yang ingin disisipkan")

        if st.button("✨ Sisipkan"):
            if uploaded_file and secret_message:
                image = Image.open(uploaded_file)
                img_array = np.array(image)
                flat = img_array.flatten()

                binary_message = ''.join(format(ord(c), '08b') for c in secret_message)
                binary_message += '1111111111111110'  # Penanda akhir pesan

                if len(binary_message) > len(flat):
                    st.error("Pesan terlalu panjang untuk disisipkan.")
                else:
                    for i in range(len(binary_message)):
                        flat[i] = (flat[i] & ~1) | int(binary_message[i])

                    stego_array = flat.reshape(img_array.shape)
                    stego_image = Image.fromarray(stego_array.astype('uint8'))
                    buf = io.BytesIO()
                    stego_image.save(buf, format="PNG")
                    byte_im = buf.getvalue()
                    st.download_button("📥 Download Gambar Berpesan", byte_im, "stego.png", "image/png")
                    st.success("✅ Pesan berhasil disisipkan!")

    else:
        uploaded_stego = st.file_uploader("Pilih gambar yang mengandung pesan", type=["png", "jpg", "jpeg"])

        if st.button("🔍 Ekstrak"):
            if uploaded_stego:
                image = Image.open(uploaded_stego)
                img_array = np.array(image)
                flat = img_array.flatten()

                bits = ""
                for val in flat:
                    bits += str(val & 1)

                message = ""
                for i in range(0, len(bits), 8):
                    byte = bits[i:i+8]
                    if byte == '11111110':
                        break
                    message += chr(int(byte, 2))

                st.success("📜 Pesan Tersembunyi:")
                st.code(message)
