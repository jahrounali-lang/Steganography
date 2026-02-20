# 🔐 Advanced Steganography Toolkit  
### Hide & Extract Any File Inside Images (LSB + AES-256)

> Hidden in Plain Sight  
> A powerful Python-based steganography toolkit that allows you to securely hide and extract any file inside images using LSB (Least Significant Bit) technique combined with AES-256 encryption.

---

## 🚀 Overview

This project consists of two main tools:

- Stegan.py  → Hide any file inside an image (with AES-256 encryption)
- Extract.py → Extract and optionally decrypt hidden data from the image

It combines:

- Image Steganography (RGB LSB manipulation)
- AES-256 CBC encryption
- Image capacity analysis
- Automatic guide generation
- Clean CLI interface with colored output

---

## 🧠 How It Works

### 🔹 Embedding Process (Stegan.py)

1. The file is read as raw bytes.
2. Data is encrypted using AES-256 (CBC mode).
3. The encrypted data length (4 bytes) is prepended.
4. Bits are embedded into image pixels:
   - 1 bit per RGB channel
   - Total: 3 bits per pixel
5. The modified image is saved as a new PNG file.
6. A guide file is optionally generated containing:
   - Extraction instructions
   - AES key (if auto-generated)

---

### 🔹 Extraction Process (Extract.py)

1. Reads image pixel LSB values.
2. Extracts first 32 bits → determines hidden data length.
3. Extracts encrypted bytes.
4. Optionally decrypts using AES-256.
5. Saves:
   - Extracted encrypted file
   - Decrypted file (if key provided)

---

## 📂 Project Structure

Stegan.py     # Hide & encrypt file into image  
Extract.py    # Extract & decrypt hidden data  
README.md  

---

## 📦 Requirements

- Python 3.10+
- Pillow
- cryptography

Install dependencies:

```bash
pip install pillow cryptography
```

---

## ⚙️ Installation

Clone repository:

```bash
git clone https://github.com/your-username/advanced-steganography-toolkit.git
cd advanced-steganography-toolkit
pip install pillow cryptography
```

Run:

```bash
python Stegan.py
```

To extract:

```bash
python Extract.py
```

---

## 🖥 Usage Guide

### 🔹 1️⃣ Hide a File

Run:

```bash
python Stegan.py
```

Menu:

1 → Steganography (hide any file in image)  
2 → Scan folder (check image capacities)  
0 → Exit  

Steps:
1. Choose or generate AES key
2. Provide carrier image path
3. Provide file to hide
4. Output saved to Desktop:
   - hidden_TIMESTAMP.png
   - guide_TIMESTAMP.txt

---

### 🔹 2️⃣ Scan Image Capacity

Scans folder and shows:
- Filename
- Resolution
- Format
- Maximum safe embedding size

Supported formats:
- PNG
- JPG / JPEG
- BMP
- TIFF
- WEBP
- HEIC

---

### 🔹 3️⃣ Extract Hidden Data

Run:

```bash
python Extract.py
```

Steps:
1. Provide stego-image path
2. Tool extracts encrypted bytes
3. Preview shown (hex + text)
4. Optionally provide AES key
5. Saves:
   - Extracted encrypted file
   - Decrypted file (if key correct)

---

## 📊 Capacity Formula

Capacity (bytes) = (Width × Height × 3) / 8  

- 3 bits per pixel (RGB)
- First 4 bytes reserved for length
- Safe margin applied

---

## 🔐 Encryption Details

- Algorithm: AES-256
- Mode: CBC
- IV: Random 16 bytes
- Padding: PKCS7
- Key size: 32 bytes (64 hex characters)

If the key is lost → data is unrecoverable.

---

## ⚠️ Important Notes

- Use PNG format for best reliability.
- Do NOT recompress or resize the image after embedding.
- JPEG compression may corrupt hidden data.
- Keep AES key secure.
- For educational & research purposes only.

---

## 🧪 Example Use Cases

- Secure data hiding
- Digital watermarking research
- Cybersecurity demonstrations
- Educational cryptography projects
- CTF practice environments

---

## 🎯 Features Summary

✔ Hide any file type  
✔ AES-256 encryption  
✔ Automatic key generation  
✔ Image capacity scanner  
✔ Extraction preview (hex + text)  
✔ Cross-platform support  
✔ Clean, user-friendly CLI  

---

## 👨‍💻 Author

Ali  
Made with secrecy & style 🔐  

---

## 📜 License

MIT License — Free to use, modify, and distribute.
