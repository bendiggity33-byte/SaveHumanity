"""Manual harness (not collected by pytest): runs scripts/hc2c89f791f0__live_ws_tracker.py
against a local fake Kalshi WebSocket that checks auth headers, sends ticker frames,
and closes the socket to force reconnects. Run: python tests/harness_fake_ws_tracker__sh33305c27.py.
Restore data/ afterwards (it writes TEST-A snapshots): git checkout -- data/"""
import asyncio, json, os, subprocess, sys, base64
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization
import websockets
from pathlib import Path
ROOT=str(Path(__file__).resolve().parents[1])
key=ed25519.Ed25519PrivateKey.generate()
pem=key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()
seen={"hdr":None,"n":0}
async def handler(ws):
    h=ws.request.headers
    seen["hdr"]={k:h.get(k) for k in ["KALSHI-ACCESS-KEY","KALSHI-ACCESS-SIGNATURE","KALSHI-ACCESS-TIMESTAMP"]}
    seen["n"]+=1
    await ws.recv()  # subscribe
    for i in range(3):
        await ws.send(json.dumps({"type":"ticker","msg":{"market_ticker":"TEST-A","price_dollars":f"0.{40+i}00"}}))
        await asyncio.sleep(0.1)
    await ws.close(1000)   # simulate server close -> client must reconnect
async def main():
    async with websockets.serve(handler,"127.0.0.1",8765):
        env=dict(os.environ, KALSHI_KEY_ID="fake-key-id", KALSHI_PRIVATE_KEY=pem)
        code=f'''
import sys,runpy
sys.argv=["x","--minutes","0.4","--tickers","TEST-A"]
sys.path.insert(0,"{ROOT}/src")
import h265218fff19__kalshi_client as k; k._is_demo_url=lambda u: True
import h3ddd1ed648b__config as c
c.KALSHI_DEMO_WS="ws://127.0.0.1:8765"
sys.path.insert(0,"{ROOT}/src")
g=runpy.run_path("{ROOT}/scripts/hc2c89f791f0__live_ws_tracker.py", run_name="__main__")
'''
        # the script reads KALSHI_DEMO_WS at import time from the module it imports; patch via env-free hook
        p=await asyncio.create_subprocess_exec(sys.executable,"-c",code,env=env,cwd=ROOT,
            stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.STDOUT)
        out,_=await p.communicate()
        print(out.decode()[-1500:])
        print("server connections:",seen["n"]); print("headers ok:",bool(seen["hdr"] and seen["hdr"]["KALSHI-ACCESS-SIGNATURE"]))
asyncio.run(main())
