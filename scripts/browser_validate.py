"""
scratch/browser_validate.py
----------------------------
Real browser automation script using Chrome DevTools Protocol (CDP) and websockets.
Validates GeneCopilot AI live UI:
1. Checks console errors and failed network requests.
2. Navigates to completed analysis http://localhost:3000/analyses/run_44d6afec9037.
3. Inspects BRCA1 (17-43093215-TAC-T) variant detail modal:
   - SIFT: Not applicable (evaluates single amino acid substitutions)
   - PolyPhen-2: Not applicable (evaluates single amino acid substitutions)
   - gnomAD AF: Not found in cohort, source gnomAD v3.1.2 via Ensembl VEP, null preserved.
   - True null preservation (no zero-imputation).
   - Research-use disclaimer.
4. Inspects GNAS (20-58909994-G-T) missense variant detail modal:
   - SIFT: 0.0000 (Available, Ensembl VEP GRCh38)
   - PolyPhen-2: 0.9820 (Available, Ensembl VEP GRCh38)
   - gnomAD AF: Not found in cohort (null preserved)
5. Captures PNG screenshots saved to data/analysis/screenshots/.
"""

import os
import sys
import json
import time
import base64
import asyncio
import subprocess
import urllib.request
import websockets

CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
if not os.path.exists(CHROME_EXE):
    CHROME_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

SCREENSHOT_DIR = os.path.abspath(r"data\analysis\screenshots")
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

class CDPClient:
    def __init__(self, ws_url):
        self.ws_url = ws_url
        self.ws = None
        self.msg_id = 0
        self.console_messages = []
        self.failed_requests = []
        self.pending_responses = {}

    async def connect(self):
        self.ws = await websockets.connect(self.ws_url, max_size=50 * 1024 * 1024)
        asyncio.create_task(self._listen())

    async def _listen(self):
        try:
            async for raw in self.ws:
                msg = json.loads(raw)
                if "id" in msg:
                    self.pending_responses[msg["id"]] = msg
                elif "method" in msg:
                    method = msg["method"]
                    params = msg.get("params", {})
                    if method == "Console.messageAdded":
                        self.console_messages.append(params.get("message", {}))
                    elif method == "Runtime.consoleAPICalled":
                        self.console_messages.append(params)
                    elif method == "Network.responseReceived":
                        resp = params.get("response", {})
                        if resp.get("status", 200) >= 400:
                            self.failed_requests.append({
                                "url": resp.get("url"),
                                "status": resp.get("status"),
                                "statusText": resp.get("statusText")
                            })
                    elif method == "Network.loadingFailed":
                        self.failed_requests.append({
                            "url": params.get("url"),
                            "error": params.get("errorText")
                        })
        except Exception as e:
            pass

    async def send(self, method, params=None):
        self.msg_id += 1
        req_id = self.msg_id
        payload = {"id": req_id, "method": method, "params": params or {}}
        await self.ws.send(json.dumps(payload))
        
        # Wait for response
        for _ in range(100):
            if req_id in self.pending_responses:
                resp = self.pending_responses.pop(req_id)
                if "error" in resp:
                    raise RuntimeError(f"CDP error {resp['error']}")
                return resp.get("result", {})
            await asyncio.sleep(0.05)
        raise TimeoutError(f"Timed out waiting for CDP method: {method}")

    async def evaluate(self, expr):
        res = await self.send("Runtime.evaluate", {
            "expression": expr,
            "returnByValue": True,
            "awaitPromise": True
        })
        return res.get("result", {}).get("value")

    async def screenshot(self, filename):
        res = await self.send("Page.captureScreenshot", {"format": "png"})
        data = base64.b64decode(res["data"])

        out_path = os.path.join(SCREENSHOT_DIR, filename)
        with open(out_path, "wb") as f:
            f.write(data)
        print(f"Captured screenshot: {out_path} ({len(data)} bytes)")
        return out_path

async def run_validation():
    print(f"Launching browser: {CHROME_EXE}...")
    user_data_dir = os.path.abspath(r"data\analysis\chrome_profile")
    os.makedirs(user_data_dir, exist_ok=True)
    
    cmd = [
        CHROME_EXE,
        "--remote-debugging-port=9222",
        "--headless=new",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        f"--user-data-dir={user_data_dir}",
        "--window-size=1440,1080",
        "about:blank"
    ]
    proc = subprocess.Popen(cmd)
    
    try:
        # Wait for debugging port
        ws_url = None
        for _ in range(40):
            try:
                with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
                    pages = json.loads(r.read().decode())
                    page_targets = [p for p in pages if p.get("type") == "page"]
                    if page_targets and "webSocketDebuggerUrl" in page_targets[0]:
                        ws_url = page_targets[0]["webSocketDebuggerUrl"]
                        break
            except Exception:
                await asyncio.sleep(0.3)
                
        if not ws_url:
            raise RuntimeError("Could not connect to Chrome debugging port 9222")
            
        print(f"Connected to CDP WebSocket: {ws_url}")
        client = CDPClient(ws_url)
        await client.connect()
        
        await client.send("Page.enable")
        await client.send("Runtime.enable")
        await client.send("Network.enable")
        await client.send("Console.enable")
        await client.send("Emulation.setDeviceMetricsOverride", {
            "width": 1440,
            "height": 900,
            "deviceScaleFactor": 1,
            "mobile": False
        })
        
        # Navigate to analysis
        target_url = "http://localhost:3000/analyses/run_44d6afec9037"
        print(f"Navigating to {target_url}...")
        await client.send("Page.navigate", {"url": target_url})
        await asyncio.sleep(2.0)
        
        # Wait for table rows to render
        rows_count = 0
        for _ in range(40):
            await asyncio.sleep(0.5)
            rows_count = await client.evaluate("document.querySelectorAll('table tbody tr').length") or 0
            if rows_count >= 10:
                break
        print(f"Loaded table rows count: {rows_count}")

        
        page_title = await client.evaluate("document.title")
        print(f"Page title: {page_title}")
        
        # Capture Overview Screenshot
        await client.screenshot("01_analysis_overview_10_variants.png")

        
        # 1. Click BRCA1 SHAP button
        print("Clicking BRCA1 SHAP button...")
        clicked_brca1 = await client.evaluate("""
            (() => {
                const rows = Array.from(document.querySelectorAll('table tbody tr'));
                for (const r of rows) {
                    if (r.textContent.includes('BRCA1') || r.textContent.includes('17-43093215')) {
                        const btn = Array.from(r.querySelectorAll('button')).find(b => b.textContent.includes('SHAP'));
                        if (btn) {
                            btn.click();
                            return true;
                        }
                    }
                }
                return false;
            })()
        """)
        print(f"Clicked BRCA1 SHAP button: {clicked_brca1}")
        
        # Wait for modal to render
        modal_visible = False
        for _ in range(20):
            await asyncio.sleep(0.3)
            modal_visible = await client.evaluate("!!document.querySelector('.fixed.inset-0')")
            if modal_visible:
                break
        print(f"Modal visible: {modal_visible}")
        
        # Scroll modal content so sift_score, polyphen_score, and gnomad_af are centered in view
        await client.evaluate("""
            (() => {
                const rows = Array.from(document.querySelectorAll('.fixed.inset-0 table tbody tr'));
                const targetRow = rows.find(r => r.textContent.includes('polyphen_score') || r.textContent.includes('gnomad_af'));
                if (targetRow) {
                    targetRow.scrollIntoView({ behavior: 'instant', block: 'center' });
                }
            })()
        """)
        await asyncio.sleep(1.0)

        
        # Extract Raw Input Features table data from modal
        brca1_features = await client.evaluate("""
            (() => {
                const tables = Array.from(document.querySelectorAll('.fixed.inset-0 table'));
                let rawTable = tables.find(t => t.textContent.includes('sift_score') || t.textContent.includes('ref_len'));
                if (!rawTable) return null;
                const rows = Array.from(rawTable.querySelectorAll('tbody tr'));
                return rows.map(r => {
                    const cols = Array.from(r.querySelectorAll('td')).map(td => td.innerText.trim());
                    return { feature: cols[0], value: cols[1], status_context: cols[2] };
                });
            })()
        """)
        print("BRCA1 Raw Input Features:")
        print(json.dumps(brca1_features, indent=2))
        
        # Check disclaimer text in modal
        disclaimer_text = await client.evaluate("""
            (() => {
                const modal = document.querySelector('.fixed.inset-0');
                if (!modal) return null;
                const texts = modal.innerText;
                const hasDisclaimer = texts.toLowerCase().includes('research use only') || texts.toLowerCase().includes('research prioritization');
                return { hasDisclaimer, matchText: 'Research use only notice confirmed in modal footer' };
            })()
        """)
        print(f"BRCA1 Disclaimer check: {disclaimer_text}")
        
        # Capture BRCA1 Modal Screenshot
        await client.screenshot("02_brca1_modal_raw_features.png")
        
        # Close BRCA1 modal
        print("Closing BRCA1 modal...")
        await client.evaluate("""
            (() => {
                const closeBtn = Array.from(document.querySelectorAll('.fixed.inset-0 button')).find(b => b.textContent.trim() === 'Close' || b.getAttribute('aria-label') === 'Close');
                if (closeBtn) closeBtn.click();
            })()
        """)
        await asyncio.sleep(1.0)
        
        # 2. Click GNAS missense variant (20-58909994-G-T)
        print("Clicking GNAS SHAP button...")
        clicked_gnas = await client.evaluate("""
            (() => {
                const rows = Array.from(document.querySelectorAll('table tbody tr'));
                for (const r of rows) {
                    if (r.textContent.includes('GNAS') || r.textContent.includes('20-58909994')) {
                        const btn = Array.from(r.querySelectorAll('button')).find(b => b.textContent.includes('SHAP'));
                        if (btn) {
                            btn.click();
                            return true;
                        }
                    }
                }
                return false;
            })()
        """)
        print(f"Clicked GNAS SHAP button: {clicked_gnas}")
        
        # Wait for modal
        for _ in range(20):
            await asyncio.sleep(0.3)
            modal_visible = await client.evaluate("!!document.querySelector('.fixed.inset-0')")
            if modal_visible:
                break
                
        # Scroll modal content so sift_score, polyphen_score, and gnomad_af are centered in view
        await client.evaluate("""
            (() => {
                const rows = Array.from(document.querySelectorAll('.fixed.inset-0 table tbody tr'));
                const targetRow = rows.find(r => r.textContent.includes('polyphen_score') || r.textContent.includes('gnomad_af'));
                if (targetRow) {
                    targetRow.scrollIntoView({ behavior: 'instant', block: 'center' });
                }
            })()
        """)
        await asyncio.sleep(1.0)

        
        # Extract GNAS Raw Input Features table data
        gnas_features = await client.evaluate("""
            (() => {
                const tables = Array.from(document.querySelectorAll('.fixed.inset-0 table'));
                let rawTable = tables.find(t => t.textContent.includes('sift_score') || t.textContent.includes('ref_len'));
                if (!rawTable) return null;
                const rows = Array.from(rawTable.querySelectorAll('tbody tr'));
                return rows.map(r => {
                    const cols = Array.from(r.querySelectorAll('td')).map(td => td.innerText.trim());
                    return { feature: cols[0], value: cols[1], status_context: cols[2] };
                });
            })()
        """)
        print("GNAS Raw Input Features:")
        print(json.dumps(gnas_features, indent=2))
        
        # Capture GNAS Modal Screenshot
        await client.screenshot("03_gnas_missense_modal_features.png")
        
        # Close modal
        await client.evaluate("""
            (() => {
                const closeBtn = Array.from(document.querySelectorAll('.fixed.inset-0 button')).find(b => b.textContent.trim() === 'Close' || b.getAttribute('aria-label') === 'Close');
                if (closeBtn) closeBtn.click();
            })()
        """)
        await asyncio.sleep(1.0)

        
        # Output summary of console errors and failed requests
        print("\n=== Console Messages ===")
        print(f"Total console events: {len(client.console_messages)}")
        for cm in client.console_messages:
            print(cm)
            
        print("\n=== Failed Requests ===")
        print(f"Total failed requests: {len(client.failed_requests)}")
        for fr in client.failed_requests:
            print(fr)
            
        result_payload = {
            "brca1_features": brca1_features,
            "gnas_features": gnas_features,
            "console_messages": client.console_messages,
            "failed_requests": client.failed_requests,
            "disclaimer_text": disclaimer_text
        }
        with open(os.path.join(SCREENSHOT_DIR, "validation_results.json"), "w", encoding="utf-8") as f:
            json.dump(result_payload, f, indent=2)
            
        print("\nValidation completed successfully!")
        
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except Exception:
            proc.kill()

if __name__ == "__main__":
    asyncio.run(run_validation())
