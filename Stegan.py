# =====================================================
# Steganography Tool - Hide any file inside image
# =====================================================
# pip install cryptography pillow secrets

import os
import time
import sys
import secrets
import warnings
from pathlib import Path

os.system('cls' if os.name == 'nt' else 'clear')

from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from PIL import Image

# Ignore the specific deprecation warning from Pillow
warnings.filterwarnings(
    "ignore",
    category=DeprecationWarning,
    message=".*Image.Image.getdata is deprecated.*"
)


class Colors:
    CYAN = "\033[36m"
    MAGENTA = "\033[35m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    RED = "\033[31m"
    BOLD = "\033[1m"
    RESET = "\033[0m"


def print_welcome():
    c = Colors()
    lines = [
        "",
        f"{c.CYAN}╔════════════════════════════════════════════════════════════╗{c.RESET}",
        f"{c.CYAN}║                                                            ║{c.RESET}",
        f"{c.MAGENTA}║     ███████╗████████╗███████╗ ██████╗  █████╗ ███╗   ██╗║{c.RESET}",
        f"{c.MAGENTA}║     ██╔════╝╚══██╔══╝██╔════╝██╔════╝ ██╔══██╗████╗  ██║║{c.RESET}",
        f"{c.YELLOW}║     ███████╗   ██║   █████╗  ██║  ███╗███████║██╔██╗ ██║║{c.RESET}",
        f"{c.YELLOW}║     ╚════██║   ██║   ██╔══╝  ██║   ██║██╔══██║██║╚██╗██║║{c.RESET}",
        f"{c.GREEN}║     ███████║   ██║   ███████╗╚██████╔╝██║  ██║██║ ╚████║║{c.RESET}",
        f"{c.GREEN}║     ╚══════╝   ╚═╝   ╚══════╝ ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═══╝║{c.RESET}",
        f"{c.CYAN}║                                                            ║{c.RESET}",
        f"{c.CYAN}║      Hidden in Plain Sight - Steganography Tool v1.4      ║{c.RESET}",
        f"{c.CYAN}║     (Hide any file inside image - LSB + AES-256)          ║{c.RESET}",
        f"{c.CYAN}╚════════════════════════════════════════════════════════════╝{c.RESET}",
        "",
        f"  {c.MAGENTA}{c.BOLD}Made with secrecy & style{c.RESET}  •  {c.YELLOW}by Ali{c.RESET}",
        ""
    ]
    for line in lines:
        print(line)
        time.sleep(0.015)
    print("\n" + "═"*70 + "\n")


def get_image_capacity(image_path: str) -> tuple[float, str] | None:
    try:
        with Image.open(image_path) as img:
            img.load()
            width, height = img.size
            pixels = width * height

            if img.mode in ('RGB', 'RGBA'):
                channels = 3 if img.mode == 'RGB' else 4
            elif img.mode in ('L', 'LA'):
                channels = 1
            else:
                channels = 3

            capacity_bytes = (pixels * channels) // 8
            safe_bytes = max(0, capacity_bytes - 64)

            if safe_bytes >= 1024**3:
                return round(safe_bytes / 1024**3, 2), "GB"
            elif safe_bytes >= 1024**2:
                return round(safe_bytes / 1024**2, 3), "MB"
            else:
                return round(safe_bytes / 1024, 1), "KB"

    except Exception:
        return None


def scan_folder_for_images(folder_path: str):
    folder = Path(folder_path)
    if not folder.is_dir():
        print(f"{Colors.RED}Invalid folder path: {folder_path}{Colors.RESET}")
        return

    print(f"\n{Colors.CYAN}{Colors.BOLD}Scanning folder:{Colors.RESET} {folder.resolve()}\n")

    header = f"{'Filename':<48} {'Capacity':>15} {'Resolution':>17} {'Format':<10}"
    print(header)
    print("-" * len(header))

    exts = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.webp', '.heic'}
    found_any = False
    valid_count = 0

    for file in sorted(folder.iterdir()):
        if not file.is_file() or file.suffix.lower() not in exts:
            continue

        found_any = True
        cap_info = get_image_capacity(str(file))

        if cap_info is None:
            print(f"{Colors.RED}{file.name:<48} {'ERROR':>15} {'-':>17} {'-':<10}{Colors.RESET}")
            continue

        capacity, unit = cap_info
        valid_count += 1

        try:
            with Image.open(file) as img:
                res = f"{img.width}×{img.height}"
                fmt = img.format or file.suffix[1:].upper()
        except:
            res = "?"
            fmt = "?"

        display_name = file.name
        if len(display_name) > 45:
            display_name = display_name[:42] + "..."

        if capacity >= 10 and unit in ("MB", "GB"):
            color = Colors.GREEN
        elif capacity >= 1 and unit == "MB":
            color = Colors.YELLOW
        else:
            color = f"{Colors.RED}{Colors.BOLD}"

        cap_str = f"{capacity} {unit}"
        print(f"{display_name:<48} {color}{cap_str:>15}{Colors.RESET} {res:>17} {fmt:<10}")

    print("-" * len(header))

    if not found_any:
        print(f"{Colors.YELLOW}No images found in this folder.{Colors.RESET}\n")
    elif valid_count == 0:
        print(f"{Colors.RED}No readable/valid images found.{Colors.RESET}\n")
    else:
        print(f"{Colors.CYAN}→ Found {valid_count} readable image{'s' if valid_count > 1 else ''}.{Colors.RESET}\n")


def encrypt_aes(data: bytes, key: bytes) -> bytes:
    if not data: return b''
    padder = padding.PKCS7(128).padder()
    padded = padder.update(data) + padder.finalize()
    iv = os.urandom(16)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    return iv + encryptor.update(padded) + encryptor.finalize()


def hide_in_image(data_bytes: bytes, carrier_path: str, output_path: str) -> bool:
    try:
        img = Image.open(carrier_path).convert("RGB")
        width, height = img.size
        pixels = img.load()   # pixel access object - no deprecation warning

        length_bytes = len(data_bytes).to_bytes(4, 'big')
        full_data = length_bytes + data_bytes
        bit_string = ''.join(f'{b:08b}' for b in full_data)

        needed_bits = len(bit_string)
        available_bits = width * height * 3

        if needed_bits > available_bits:
            needed_mb = needed_bits / 8 / 1024 / 1024
            avail_mb = available_bits / 8 / 1024 / 1024
            print(f"{Colors.RED}Not enough space!{Colors.RESET}")
            print(f"  Required   : ~{needed_mb:.3f} MB")
            print(f"  Available  : ~{avail_mb:.3f} MB")
            print(f"  Short by   : ~{needed_mb - avail_mb:.3f} MB")
            return False

        print(f"{Colors.CYAN}Processing... ({len(full_data):,} bytes to hide){Colors.RESET}")

        bit_index = 0
        for y in range(height):
            for x in range(width):
                r, g, b = pixels[x, y]

                nr = r
                ng = g
                nb = b

                if bit_index < needed_bits:
                    nr = (r & ~1) | int(bit_string[bit_index])
                    bit_index += 1
                if bit_index < needed_bits:
                    ng = (g & ~1) | int(bit_string[bit_index])
                    bit_index += 1
                if bit_index < needed_bits:
                    nb = (b & ~1) | int(bit_string[bit_index])
                    bit_index += 1

                pixels[x, y] = (nr, ng, nb)

        print(f"{Colors.GREEN}Finishing... saving image{Colors.RESET}")
        img.save(output_path, quality=95)
        print(f"{Colors.GREEN}✓ Hidden image saved: {output_path}{Colors.RESET}")
        return True

    except Exception as e:
        print(f"{Colors.RED}Image processing error: {e}{Colors.RESET}")
        return False


def save_extraction_guide(image_path: str, txt_path: str, aes_key: bytes = None):
    content = f"""# How to extract hidden data

from PIL import Image

def extract(image_path):
    img = Image.open(image_path).convert("RGB")
    bits = ''.join(str(c & 1) for px in img.getdata() for c in px)
    length = int(bits[:32], 2)
    data_bits = bits[32:32 + length * 8]
    data = bytes(int(data_bits[i:i+8], 2) for i in range(0, len(data_bits), 8))
    return data

# hidden = extract(r"{image_path}")
# with open("extracted_file", "wb") as f: f.write(hidden)


=== IMPORTANT - DECRYPTION INFO ===
"""

    if aes_key:
        content += f"""AES-256 Key used (hex): {aes_key.hex()}
SAVE THIS KEY SECURELY - You will need it to decrypt the extracted file later.

WARNING: Do NOT share this file if it contains the key!
"""

    content += """
=== DECRYPTION EXAMPLE (after extraction) ===
# Assuming you extracted the encrypted bytes to 'encrypted.bin'
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend

def decrypt_aes(encrypted_data: bytes, key: bytes) -> bytes:
    iv = encrypted_data[:16]
    ciphertext = encrypted_data[16:]
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    padded = decryptor.update(ciphertext) + decryptor.finalize()
    unpadder = padding.PKCS7(128).unpadder()
    return unpadder.update(padded) + unpadder.finalize()

# key = bytes.fromhex("your_key_here")
# with open("encrypted.bin", "rb") as f: enc = f.read()
# decrypted = decrypt_aes(enc, key)
# with open("final_output.file", "wb") as f: f.write(decrypted)
"""

    try:
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"{Colors.YELLOW}→ Extraction guide saved: {txt_path}{Colors.RESET}")
        if aes_key:
            print(f"{Colors.GREEN}→ AES Key has been added to the guide file.{Colors.RESET}")
    except Exception as e:
        print(f"{Colors.RED}Error saving guide: {e}{Colors.RESET}")


def main():
    print_welcome()

    while True:
        print(f"{Colors.YELLOW}{Colors.BOLD}Select operation:{Colors.RESET}")
        print("  1 → Steganography (hide any file in image)")
        print("  2 → Scan folder (check image capacities)")
        print("  0 → Exit")
        choice = input(f"\n{Colors.CYAN}Your choice → {Colors.RESET}").strip()

        if choice == "0":
            print(f"{Colors.GREEN}Thanks for using the tool. Goodbye!{Colors.RESET}")
            break

        elif choice == "1":
            key1 = secrets.token_bytes(32)
            key2 = secrets.token_bytes(32)

            print(f"\n{Colors.YELLOW}Generated two random keys:{Colors.RESET}")
            print(f"Key 1: {key1.hex()}")
            print(f"Key 2: {key2.hex()}")
            print(f"{Colors.RED}SAVE THEM NOW! Needed later to decrypt.{Colors.RESET}\n")

            k_choice = input(f"{Colors.YELLOW}Choose (1 / 2 / or paste 64-char hex key): {Colors.RESET}").strip()

            if k_choice == "1":
                AES_KEY = key1
            elif k_choice == "2":
                AES_KEY = key2
            else:
                try:
                    AES_KEY = bytes.fromhex(k_choice)
                    if len(AES_KEY) != 32: raise ValueError
                except:
                    print(f"{Colors.RED}Invalid key — must be 64 hex characters{Colors.RESET}")
                    continue

            carrier = input(f"\n{Colors.YELLOW}Path to carrier image: {Colors.RESET}").strip().strip('"').strip("'")
            if not os.path.isfile(carrier):
                print(f"{Colors.RED}Image not found.{Colors.RESET}")
                continue

            cap_info = get_image_capacity(carrier)
            if cap_info:
                cap_val, unit = cap_info
                print(f"{Colors.CYAN}→ Can hide approx: {cap_val} {unit}{Colors.RESET}")
            else:
                print(f"{Colors.RED}Cannot read image capacity{Colors.RESET}")

            file_path = input(f"{Colors.YELLOW}Path to file to hide (any type): {Colors.RESET}").strip().strip('"').strip("'")

            if not os.path.isfile(file_path):
                print(f"{Colors.RED}File not found.{Colors.RESET}")
                continue

            try:
                with open(file_path, 'rb') as f:
                    raw_data = f.read()
            except Exception as e:
                print(f"{Colors.RED}Cannot read file: {e}{Colors.RESET}")
                continue

            file_size_mb = len(raw_data) / (1024 * 1024)
            print(f"{Colors.CYAN}→ File size: {file_size_mb:.3f} MB{Colors.RESET}")

            data = raw_data
            encrypted = encrypt_aes(data, AES_KEY)

            desktop = os.path.expanduser("~/Desktop")
            ts = time.strftime("%Y%m%d_%H%M%S")
            out_img = os.path.join(desktop, f"hidden_{ts}.png")
            guide = os.path.join(desktop, f"guide_{ts}.txt")

            input(f"\n{Colors.YELLOW}Press Enter to start hiding...{Colors.RESET}")

            if hide_in_image(encrypted, carrier, out_img):
                # Save key in guide only if it was randomly generated (1 or 2)
                if k_choice in ("1", "2"):
                    save_extraction_guide(out_img, guide, AES_KEY)
                else:
                    save_extraction_guide(out_img, guide)

                print(f"\n{Colors.GREEN}{Colors.BOLD}Success! Files saved on Desktop:{Colors.RESET}")
                print(f"  → {out_img}")
                print(f"  → {guide}")
                print(f"  Original hidden file was: {file_path}\n")
            else:
                print(f"{Colors.RED}Hiding failed — try larger image.{Colors.RESET}\n")

        elif choice == "2":
            path = input(f"{Colors.YELLOW}Enter folder path to scan: {Colors.RESET}").strip().strip('"').strip("'")
            if not path:
                path = str(Path.cwd())
            scan_folder_for_images(path)

        else:
            print(f"{Colors.RED}Invalid choice — use 1, 2 or 0{Colors.RESET}\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.RED}Cancelled.{Colors.RESET}")
    except Exception as e:
        print(f"{Colors.RED}Unexpected error: {e}{Colors.RESET}")