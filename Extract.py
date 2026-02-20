# =====================================================
# Extract.py - Extract hidden data from stego image
# =====================================================
# pip install pillow cryptography



import os
import time
import binascii
from pathlib import Path

from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend

os.system('cls' if os.name == 'nt' else 'clear')

class Colors:
    CYAN = "\033[36m"
    MAGENTA = "\033[35m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    RED = "\033[31m"
    BOLD = "\033[1m"
    RESET = "\033[0m"


def print_header():
    c = Colors()
    print(f"\n{c.CYAN}╔════════════════════════════════════════════════════════════╗{c.RESET}")
    print(f"{c.CYAN}║      Extract Hidden Data from Image - v1.4                 ║{c.RESET}")
    print(f"{c.CYAN}║   (LSB extraction + optional AES-256 decryption)           ║{c.RESET}")
    print(f"{c.CYAN}╚════════════════════════════════════════════════════════════╝{c.RESET}\n")
    print(f"{c.YELLOW}Tool made by Ali • Use responsibly{c.RESET}\n")


def extract_bits(image_path: str) -> bytes | None:
    try:
        print(f"{Colors.CYAN}Processing image: {image_path}{Colors.RESET}")
        img = Image.open(image_path).convert("RGB")
        width, height = img.size
        pixels = img.load()

        print(f"{Colors.YELLOW}Extracting LSB bits... (this may take a moment){Colors.RESET}")

        bits = ""
        bit_count = 0
        length = None

        for y in range(height):
            for x in range(width):
                r, g, b = pixels[x, y]

                bits += str(r & 1)
                bits += str(g & 1)
                bits += str(b & 1)
                bit_count += 3

                # After 32 bits → we have the length
                if length is None and bit_count >= 32:
                    length_bits = bits[:32]
                    length = int(length_bits, 2)
                    print(f"{Colors.GREEN}→ Hidden data length detected: {length:,} bytes{Colors.RESET}")

                # Stop when we have all bits we need
                if length is not None and bit_count >= 32 + length * 8:
                    break
            if length is not None and bit_count >= 32 + length * 8:
                break

        if length is None:
            print(f"{Colors.RED}Could not detect hidden data length.{Colors.RESET}")
            return None

        data_bits = bits[32 : 32 + length * 8]
        data = bytes(int(data_bits[i:i+8], 2) for i in range(0, len(data_bits), 8))

        print(f"{Colors.GREEN}Extraction complete → {len(data):,} bytes extracted.{Colors.RESET}")
        return data

    except Exception as e:
        print(f"{Colors.RED}Error during extraction: {e}{Colors.RESET}")
        return None


def decrypt_aes(encrypted_data: bytes, key: bytes) -> bytes | None:
    try:
        print(f"{Colors.YELLOW}Decryption in progress...{Colors.RESET}")
        iv = encrypted_data[:16]
        ciphertext = encrypted_data[16:]

        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        padded = decryptor.update(ciphertext) + decryptor.finalize()

        unpadder = padding.PKCS7(128).unpadder()
        decrypted = unpadder.update(padded) + unpadder.finalize()

        print(f"{Colors.GREEN}Decryption successful!{Colors.RESET}")
        return decrypted
    except Exception as e:
        print(f"{Colors.RED}Decryption failed: {e}{Colors.RESET}")
        print(f"{Colors.YELLOW}Possible reasons: wrong key, corrupted data, or not encrypted.{Colors.RESET}")
        return None


def save_file(data: bytes, default_name: str, desktop: str) -> str:
    save_path = input(f"\n{Colors.YELLOW}Enter path to save file (or Enter for Desktop/{default_name}): {Colors.RESET}").strip()

    if not save_path:
        save_path = os.path.join(desktop, default_name)
        print(f"{Colors.CYAN}Saving to Desktop: {save_path}{Colors.RESET}")
    else:
        save_path = save_path.strip('"').strip("'")

    try:
        with open(save_path, 'wb') as f:
            f.write(data)
        print(f"{Colors.GREEN}File saved successfully: {save_path}{Colors.RESET}")
        return save_path
    except Exception as e:
        print(f"{Colors.RED}Failed to save file: {e}{Colors.RESET}")
        return ""


def preview_data(data: bytes, bytes_to_show=500):
    print(f"\n{Colors.CYAN}Preview of extracted data (first {bytes_to_show} bytes):{Colors.RESET}")
    preview = data[:bytes_to_show]

    # Hex view
    hex_str = binascii.hexlify(preview).decode('ascii')
    hex_lines = [hex_str[i:i+48] for i in range(0, len(hex_str), 48)]

    print(f"{Colors.GREEN}{hex_lines[0]}{Colors.RESET}")
    if len(hex_lines) > 1:
        print(f"{Colors.YELLOW}... ({len(preview) - 48} more bytes hidden in preview){Colors.RESET}")

    # Try text view (if looks printable)
    try:
        text_preview = preview.decode('utf-8', errors='replace')
        print(f"\n{Colors.MAGENTA}As text (utf-8):{Colors.RESET}")
        print(text_preview[:300] + ("..." if len(text_preview) > 300 else ""))
    except:
        pass


def main():
    print_header()

    desktop = os.path.expanduser("~/Desktop")
    print(f"{Colors.CYAN}Detected Desktop path: {desktop}{Colors.RESET}\n")

    image_path = input(f"{Colors.YELLOW}Enter path to the image with hidden data: {Colors.RESET}").strip().strip('"').strip("'")

    if not os.path.isfile(image_path):
        print(f"{Colors.RED}Image not found.{Colors.RESET}")
        return

    extracted = extract_bits(image_path)
    if extracted is None:
        return

    # Preview
    preview_data(extracted)

    decrypt_choice = input(f"\n{Colors.YELLOW}Do you want to decrypt the extracted data? (y/n): {Colors.RESET}").strip().lower()

    final_data = extracted
    decrypted_path = ""

    if decrypt_choice == 'y':
        key_input = input(f"{Colors.YELLOW}Enter the AES-256 key:{Colors.RESET}\n"
                          f"  - Normal text key → exactly 32 characters\n"
                          f"  - Hex key → 64 hex characters (example: 459faa77...)\n"
                          f"Key: ").strip()

        try:
            if len(key_input) == 64 and all(c in '0123456789abcdefABCDEF' for c in key_input):
                AES_KEY = bytes.fromhex(key_input)
                print(f"{Colors.GREEN}Detected hex key (64 chars → 32 bytes).{Colors.RESET}")
            elif len(key_input.encode('utf-8')) == 32:
                AES_KEY = key_input.encode('utf-8')
                print(f"{Colors.GREEN}Using normal text key (32 bytes).{Colors.RESET}")
            else:
                raise ValueError("Invalid key length")

            decrypted = decrypt_aes(extracted, AES_KEY)
            if decrypted:
                final_data = decrypted
                # Save decrypted
                ts = time.strftime("%Y%m%d_%H%M%S")
                decrypted_name = f"decrypted_content_{ts}.bin"  # change extension later if needed
                decrypted_path = save_file(final_data, decrypted_name, desktop)

        except Exception as e:
            print(f"{Colors.RED}Key error: {e}{Colors.RESET}")

    # Save extracted (encrypted) data anyway
    ts = time.strftime("%Y%m%d_%H%M%S")
    extracted_name = f"extracted_hidden_{ts}.bin"
    extracted_path = save_file(extracted, extracted_name, desktop)

    print(f"\n{Colors.GREEN}{Colors.BOLD}Extraction complete!{Colors.RESET}")
    if decrypted_path:
        print(f"  Decrypted: {decrypted_path}")
    print(f"  Encrypted data: {extracted_path}")
    print(f"{Colors.YELLOW}Use responsibly – educational purposes only.{Colors.RESET}\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.RED}Cancelled.{Colors.RESET}")
    except Exception as e:
        print(f"{Colors.RED}Unexpected error: {e}{Colors.RESET}")