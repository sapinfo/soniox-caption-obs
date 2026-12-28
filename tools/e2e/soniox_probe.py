"""Soniox protocol probe: stream a WAV in real time and log token order.

Usage: python soniox_probe.py <env_file> <wav> [--translate LANG] [--bad-key] [--idle SECONDS]
                              [--model NAME] [--auth header|message] [--auth-only] [--config JSON]
                              [--ping]
The API key is read from env_file and never printed.
"""
import argparse
import asyncio
import json
import sys
import time
import wave

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

import websockets

URL = "wss://stt-rt.soniox.com/transcribe-websocket"


def load_key(env_path):
    for line in open(env_path, encoding="utf-8"):
        line = line.strip()
        if line.startswith("SONIOX_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("SONIOX_API_KEY not found")


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("env")
    ap.add_argument("wav")
    ap.add_argument("--translate")
    ap.add_argument("--bad-key", action="store_true")
    ap.add_argument("--idle", type=float, default=0, help="seconds of keepalive-only after audio")
    ap.add_argument("--no-keepalive", action="store_true")
    ap.add_argument("--model", default="stt-rt-v6")
    ap.add_argument("--auth", choices=["header", "message"], default="header",
                    help="message = api_key in the start message (Soniox refuses it from 2027-01-15)")
    ap.add_argument("--auth-only", action="store_true",
                    help="connect, send no start message, report whether the key is rejected")
    ap.add_argument("--ping", action="store_true",
                    help="measure WebSocket ping round trips every second; print only the summary and <end> lines")
    ap.add_argument("--config", type=json.loads, default={}, help="extra start-message fields (JSON)")
    a = ap.parse_args()

    key = "invalid_key_for_test" if a.bad_key else load_key(a.env)
    w = wave.open(a.wav, "rb")
    assert w.getframerate() == 16000 and w.getnchannels() == 1 and w.getsampwidth() == 2
    pcm = w.readframes(w.getnframes())
    print(f"audio: {len(pcm) / 32000:.1f}s")

    cfg = {
        "model": a.model,
        "audio_format": "pcm_s16le",
        "sample_rate": 16000,
        "num_channels": 1,
        "language_hints": ["ko"],
        "enable_language_identification": True,
        "enable_endpoint_detection": True,
        "max_endpoint_delay_ms": 500,
    }
    if a.translate:
        cfg["translation"] = {"type": "one_way", "target_language": a.translate}
    cfg.update(a.config)
    headers = {}
    if a.auth == "header":
        headers["Authorization"] = f"Bearer {key}"
    else:
        cfg["api_key"] = key

    t0 = time.monotonic()
    ts = lambda: f"{time.monotonic() - t0:6.2f}s"

    async with websockets.connect(URL, additional_headers=headers, ping_interval=None) as ws:
        print(f"[{ts()}] connected (auth={a.auth}, model={a.model})")
        if a.auth_only:
            try:
                msg = json.loads(await asyncio.wait_for(ws.recv(), 5))
                print(f"[{ts()}] ERROR code={msg.get('error_code')} msg={msg.get('error_message')}")
            except asyncio.TimeoutError:
                print(f"[{ts()}] no error in 5s: key accepted")
            return
        await ws.send(json.dumps(cfg))

        async def sender():
            chunk = 3200  # 100 ms
            start = time.monotonic()
            for n, i in enumerate(range(0, len(pcm), chunk), 1):
                await ws.send(pcm[i:i + chunk])
                await asyncio.sleep(max(0, start + n * 0.1 - time.monotonic()))
            print(f"[{ts()}] audio done")
            end = time.monotonic() + a.idle
            while time.monotonic() < end:
                await asyncio.sleep(5)
                if not a.no_keepalive:
                    await ws.send(json.dumps({"type": "keepalive"}))
                    print(f"[{ts()}] keepalive sent")
            await ws.send("")  # end of stream (must be a text frame; an empty binary frame is ignored)
            print(f"[{ts()}] EOS sent")

        rtts = []

        async def pinger():
            async def one():
                sent = time.monotonic()
                try:
                    await (await ws.ping())
                except websockets.ConnectionClosed:
                    return
                rtts.append(time.monotonic() - sent)
                if rtts[-1] > 1:
                    print(f"[{ts()}] slow pong: {rtts[-1]:.2f}s")
            tasks = []
            while True:
                tasks.append(asyncio.create_task(one()))
                await asyncio.sleep(1)

        ping_task = asyncio.create_task(pinger()) if a.ping else None
        send_task = asyncio.create_task(sender())
        try:
            async for raw in ws:
                msg = json.loads(raw)
                if "error_message" in msg:
                    print(f"[{ts()}] ERROR code={msg.get('error_code')} msg={msg['error_message']}")
                    continue
                parts = []
                for t in msg.get("tokens", []):
                    kind = "T" if t.get("translation_status") == "translation" else "O"
                    fin = "F" if t.get("is_final") else "p"
                    parts.append(f"{kind}{fin}:{t.get('text')!r}")
                if parts and (not a.ping or "'<end>'" in parts[-1]):
                    print(f"[{ts()}] " + " ".join(parts))
                if msg.get("finished"):
                    print(f"[{ts()}] finished")
        except websockets.ConnectionClosed as e:
            print(f"[{ts()}] closed code={e.code} reason={e.reason!r}")
        send_task.cancel()
        if ping_task:
            ping_task.cancel()
            rtts.sort()
            print(f"ping RTT: n={len(rtts)} median={rtts[len(rtts) // 2] * 1000:.0f}ms max={rtts[-1]:.2f}s")
    print(f"[{ts()}] connection ended")


asyncio.run(main())
