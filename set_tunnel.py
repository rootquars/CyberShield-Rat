import os
import subprocess

print("====================================================")
print("             CYBERSHIELD TUNNEL CONFIGURATOR        ")
print("====================================================")
print("Bu betik, istemci (client.py) dosyasındaki sunucu adresini")
print("güncelleyip exe dosyasını otomatik olarak yeniden derler.")
print("----------------------------------------------------")
print("Örnek Ngrok Adresi: xxxx-xx-xx-xx.ngrok-free.app")
print("----------------------------------------------------")

tunnel_address = input("Lütfen tünel veya dış IP adresinizi girin (örn. xxxx.ngrok-free.app): ").strip()

if not tunnel_address:
    print("[-] Geçersiz adres!")
    exit(1)

# Clean up protocol prefixes if user pasted them
if "://" in tunnel_address:
    tunnel_address = tunnel_address.split("://")[1]
if "/" in tunnel_address:
    tunnel_address = tunnel_address.split("/")[0]

# Determine protocol (wss for ngrok/ssl, ws for raw IP)
protocol = "wss" if "ngrok" in tunnel_address or "localtunnel" in tunnel_address else "ws"
target_url = f"{protocol}://{tunnel_address}/ws/client/"

print(f"[*] Hedef URL belirlendi: {target_url}")

# Read client.py
with open("client.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

# Update SERVER_URL line
updated = False
for i, line in enumerate(lines):
    if line.strip().startswith("SERVER_URL ="):
        lines[i] = f'SERVER_URL = "{target_url}" + client_id\n'
        updated = True
        break

if updated:
    with open("client.py", "w", encoding="utf-8") as f:
        f.writelines(lines)
    print("[+] client.py başarıyla güncellendi!")
    
    print("[*] Yeni client.exe derleniyor (lütfen bekleyin)...")
    try:
        subprocess.run(["python", "-m", "PyInstaller", "--onefile", "--noconsole", "client.py"], check=True)
        print("[+] Derleme tamamlandı! Yeni dosya: dist/client.exe")
        print("[!] Bu dosyayı arkadaşınıza gönderebilirsiniz.")
    except Exception as e:
        print(f"[-] Derleme hatası oluştu: {e}")
else:
    print("[-] client.py dosyasında 'SERVER_URL =' satırı bulunamadı!")
