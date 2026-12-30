import os
import json
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import Dict

app = FastAPI()

# In-memory storage for active client connections and dashboard connections
# client_id -> {"websocket": WebSocket, "ip": str}
active_clients: Dict[str, dict] = {}
# dashboard_session -> WebSocket
active_dashboards: Dict[str, WebSocket] = {}

# Set up templates directory
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def get_dashboard(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")

@app.websocket("/ws/client/{client_id}")
async def client_endpoint(websocket: WebSocket, client_id: str):
    await websocket.accept()
    
    # Get remote IP address (Check X-Forwarded-For header in case of Ngrok/Reverse Proxy)
    forwarded_for = websocket.headers.get("x-forwarded-for")
    if forwarded_for:
        ip_address = forwarded_for.split(",")[0].strip()
    else:
        ip_address = websocket.client.host if websocket.client else "Bilinmiyor"
        
    active_clients[client_id] = {
        "websocket": websocket,
        "ip": ip_address
    }
    print(f"[+] HEDEF BAĞLANDI: {client_id} (IP: {ip_address})")
    
    # Notify dashboard(s) that a new client connected
    await broadcast_to_dashboards({
        "type": "client_connected",
        "client_id": client_id,
        "ip": ip_address
    })

    try:
        while True:
            # Receive data from client
            message = await websocket.receive_text()
            data = json.loads(message)
            
            # Forward the message to active dashboard(s)
            await broadcast_to_dashboards({
                "client_id": client_id,
                **data
            })
    except WebSocketDisconnect:
        print(f"[-] HEDEF BAĞLANTISI KESİLDİ: {client_id}")
    except Exception as e:
        print(f"[!] İstemci bağlantı hatası ({client_id}): {e}")
    finally:
        active_clients.pop(client_id, None)
        await broadcast_to_dashboards({
            "type": "client_disconnected",
            "client_id": client_id
        })

@app.websocket("/ws/dashboard")
async def dashboard_endpoint(websocket: WebSocket):
    await websocket.accept()
    session_id = str(id(websocket))
    active_dashboards[session_id] = websocket
    print(f"[+] Yönetici Paneli Bağlandı: {session_id}")

    # Send initial list of connected clients with their IPs
    client_list = [{"id": cid, "ip": info["ip"]} for cid, info in active_clients.items()]
    await websocket.send_json({
        "type": "client_list",
        "clients": client_list
    })

    try:
        while True:
            # Receive control commands from dashboard
            message = await websocket.receive_text()
            data = json.loads(message)
            target_client = data.get("target_client")
            
            if target_client and target_client in active_clients:
                # Forward command to target client
                await active_clients[target_client]["websocket"].send_json(data)
            else:
                print(f"[!] Panel komut göndermek istedi ama istemci bulunamadı: {target_client}")
    except WebSocketDisconnect:
        print(f"[-] Yönetici Paneli Ayrıldı: {session_id}")
    except Exception as e:
        print(f"[!] Yönetici paneli hatası: {e}")
    finally:
        active_dashboards.pop(session_id, None)

async def broadcast_to_dashboards(message: dict):
    # Send message to all connected dashboards
    disconnected = []
    for session_id, ws in active_dashboards.items():
        try:
            await ws.send_json(message)
        except Exception:
            disconnected.append(session_id)
            
    for session_id in disconnected:
        active_dashboards.pop(session_id, None)

if __name__ == "__main__":
    # Start the server on port BURAYI DOLDUR
    uvicorn.run("server:app", host="BURAYI DOLDUR", port="BURAYI DOLDUR", log_level="info")
