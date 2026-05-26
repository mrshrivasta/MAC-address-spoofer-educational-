"""
╔══════════════════════════════════════════════════════════════════╗
║         MAC ADDRESS SPOOFER — EDUCATIONAL TOOL                  ║
║         Made by Karanam Shrivasta                                ║
║         LinkedIn : https://www.linkedin.com/in/karanam-shrivasta/║
║         GitHub   : https://github.com/mrshrivasta               ║
╠══════════════════════════════════════════════════════════════════╣
║  ⚠  LEGAL DISCLAIMER — READ BEFORE USE                          ║
║  This tool is strictly for EDUCATIONAL, RESEARCH, and           ║
║  PRIVACY purposes on networks you OWN or have EXPLICIT          ║
║  WRITTEN PERMISSION to test.                                     ║
║                                                                  ║
║  Unauthorised MAC spoofing may violate:                          ║
║    • Computer Fraud and Abuse Act (CFAA) — United States        ║
║    • Computer Misuse Act 1990 — United Kingdom                  ║
║    • Information Technology Act 2000 — India                    ║
║    • Similar laws in your jurisdiction                           ║
║                                                                  ║
║  The author and contributors assume ZERO LIABILITY for misuse.  ║
╚══════════════════════════════════════════════════════════════════╝

Usage:
  CLI  : python mac_spoofer.py [options]
  Web  : python mac_spoofer.py --web          → http://localhost:5000

Requirements:
  pip install flask
  Linux/macOS: run with sudo for real spoofing
  Windows    : use --simulate flag (real spoof needs netsh / registry)
"""

import re
import sys
import random
import secrets
import platform
import subprocess
import argparse
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("mac_spoofer")

# ── Known OUI vendor prefixes ─────────────────────────────────────────────────
OUI_VENDORS = {
    "00:1A:2B": "Apple",
    "DC:A6:32": "Raspberry Pi Foundation",
    "00:50:56": "VMware",
    "B8:27:EB": "Raspberry Pi 2",
    "3C:5A:B4": "Google",
    "00:0C:29": "VMware Workstation",
    "08:00:27": "VirtualBox",
    "00:16:3E": "Xen Hypervisor",
    "00:1B:44": "SanDisk",
    "00:26:B9": "Dell",
    "00:25:90": "Super Micro",
    "F4:CE:46": "Cisco Meraki",
    "00:17:F2": "Apple (AirPort)",
    "44:65:0D": "Amazon (Echo)",
    "B4:7C:9C": "Asus",
}


# ── Core MAC utilities ────────────────────────────────────────────────────────
def generate_random_mac(locally_administered: bool = True) -> str:
    """
    Generate a cryptographically random MAC address.
    Sets bit 1 of byte 0 = locally administered (signals spoofed).
    Clears bit 0 (unicast).
    """
    b = [secrets.randbits(8) for _ in range(6)]
    if locally_administered:
        b[0] = (b[0] & 0xFE) | 0x02   # unicast + locally administered
    else:
        b[0] = b[0] & 0xFC             # globally unique unicast
    return ":".join(f"{x:02X}" for x in b)


def generate_vendor_mac(oui: str) -> str:
    """Generate a MAC using a real vendor OUI prefix."""
    oui = oui.upper().strip()
    suffix = ":".join(f"{secrets.randbits(8):02X}" for _ in range(3))
    return f"{oui}:{suffix}"


def is_valid_mac(mac: str) -> bool:
    """Validate MAC address format XX:XX:XX:XX:XX:XX."""
    return bool(re.fullmatch(
        r"([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}", mac.strip()
    ))


def normalise_mac(mac: str) -> str:
    """Normalise MAC to uppercase colon-separated format."""
    clean = mac.upper().replace("-", ":").replace(".", ":")
    if not is_valid_mac(clean):
        raise ValueError(f"Invalid MAC address: {mac}")
    return clean


def analyse_mac(mac: str) -> dict:
    """Dissect a MAC address into its semantic fields."""
    mac = normalise_mac(mac)
    parts = mac.split(":")
    b0 = int(parts[0], 16)
    oui = ":".join(parts[:3])
    return {
        "mac":              mac,
        "oui":              oui,
        "vendor":           OUI_VENDORS.get(oui, "Unknown"),
        "nic_specific":     ":".join(parts[3:]),
        "multicast":        bool(b0 & 0x01),
        "locally_admin":    bool(b0 & 0x02),
        "broadcast":        mac == "FF:FF:FF:FF:FF:FF",
        "type":             "Multicast" if (b0 & 0x01) else "Unicast",
        "scope":            "Locally administered (spoofed)" if (b0 & 0x02)
                            else "Globally unique (burned-in)",
    }


# ── OS-level spoofing commands ────────────────────────────────────────────────
def get_current_mac(iface: str) -> str | None:
    """Read the current MAC from the OS."""
    os_name = platform.system()
    try:
        if os_name in ("Linux", "Darwin"):
            result = subprocess.check_output(
                ["ip", "link", "show", iface], stderr=subprocess.DEVNULL,
                text=True
            )
            match = re.search(r"link/ether\s+([0-9a-f:]{17})", result)
            if match:
                return match.group(1).upper()
        elif os_name == "Windows":
            result = subprocess.check_output(
                ["getmac", "/v", "/fo", "csv"], text=True
            )
            for line in result.splitlines():
                if iface.lower() in line.lower():
                    m = re.search(r"([0-9A-Fa-f]{2}-){5}[0-9A-Fa-f]{2}", line)
                    if m:
                        return m.group(0).replace("-", ":").upper()
    except Exception as e:
        log.warning(f"Could not read MAC for {iface}: {e}")
    return None


def spoof_mac_linux(iface: str, new_mac: str, simulate: bool = False) -> dict:
    cmds = [
        ["ip", "link", "set", iface, "down"],
        ["ip", "link", "set", iface, "address", new_mac],
        ["ip", "link", "set", iface, "up"],
    ]
    results = []
    for cmd in cmds:
        cmd_str = " ".join(cmd)
        if simulate:
            results.append({"cmd": cmd_str, "status": "simulated", "output": ""})
            log.info(f"[SIM] {cmd_str}")
        else:
            try:
                out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True)
                results.append({"cmd": cmd_str, "status": "ok", "output": out})
                log.info(f"[OK] {cmd_str}")
            except subprocess.CalledProcessError as e:
                results.append({"cmd": cmd_str, "status": "error", "output": e.output})
                log.error(f"[ERR] {cmd_str}: {e.output}")
                return {"success": False, "steps": results, "error": str(e)}
    return {"success": True, "steps": results, "new_mac": new_mac, "iface": iface}


def spoof_mac_macos(iface: str, new_mac: str, simulate: bool = False) -> dict:
    cmd = ["sudo", "ifconfig", iface, "ether", new_mac]
    cmd_str = " ".join(cmd)
    if simulate:
        log.info(f"[SIM] {cmd_str}")
        return {"success": True, "steps": [{"cmd": cmd_str, "status": "simulated"}],
                "new_mac": new_mac, "iface": iface}
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True)
        return {"success": True, "steps": [{"cmd": cmd_str, "status": "ok", "output": out}],
                "new_mac": new_mac, "iface": iface}
    except subprocess.CalledProcessError as e:
        return {"success": False, "steps": [{"cmd": cmd_str, "status": "error"}],
                "error": e.output}


def spoof_mac(iface: str, new_mac: str, simulate: bool = False) -> dict:
    """Cross-platform spoof dispatcher."""
    new_mac = normalise_mac(new_mac)
    os_name = platform.system()
    if os_name == "Linux":
        return spoof_mac_linux(iface, new_mac, simulate)
    elif os_name == "Darwin":
        return spoof_mac_macos(iface, new_mac, simulate)
    elif os_name == "Windows":
        log.warning("Windows spoofing requires admin + netsh or registry edits.")
        cmd = f"netsh interface set interface name=\"{iface}\" newmac={new_mac.replace(':','')}"
        if simulate:
            return {"success": True, "steps": [{"cmd": cmd, "status": "simulated"}],
                    "new_mac": new_mac, "iface": iface}
        return {"success": False, "error": "Use --simulate on Windows or run as admin.",
                "cmd_hint": cmd}
    return {"success": False, "error": f"Unsupported OS: {os_name}"}


# ── CLI mode ──────────────────────────────────────────────────────────────────
def cli_mode():
    parser = argparse.ArgumentParser(
        description="MAC Address Spoofer — Educational Tool by Karanam Shrivasta",
        epilog="GitHub: https://github.com/mrshrivasta  |  LinkedIn: /in/karanam-shrivasta"
    )
    parser.add_argument("--web",       action="store_true", help="Launch Flask web UI")
    parser.add_argument("--iface",     default="eth0",      help="Network interface (default: eth0)")
    parser.add_argument("--mode",      choices=["random","vendor","custom","restore"],
                        default="random", help="Spoof mode")
    parser.add_argument("--oui",       default="00:1A:2B",  help="Vendor OUI prefix (vendor mode)")
    parser.add_argument("--mac",       default=None,        help="Custom MAC address (custom mode)")
    parser.add_argument("--simulate",  action="store_true", help="Simulate only — no real changes")
    parser.add_argument("--analyse",   default=None,        help="Analyse a MAC address")
    parser.add_argument("--list-oui",  action="store_true", help="List known vendor OUIs")
    args = parser.parse_args()

    if args.web:
        web_mode()
        return

    print(f"\n{'═'*60}")
    print(f"  MAC Address Spoofer — Educational Tool")
    print(f"  Made by Karanam Shrivasta")
    print(f"  ⚠  For authorised/owned networks only")
    print(f"{'═'*60}")

    if args.list_oui:
        print("\n  Known vendor OUIs:")
        for oui, vendor in OUI_VENDORS.items():
            print(f"    {oui}  →  {vendor}")
        print()
        return

    if args.analyse:
        try:
            info = analyse_mac(args.analyse)
            print(f"\n  MAC Analysis: {info['mac']}")
            for k, v in info.items():
                if k != 'mac':
                    print(f"    {k:<20} {v}")
            print()
        except ValueError as e:
            print(f"  [ERROR] {e}")
        return

    if args.mode == "random":
        new_mac = generate_random_mac()
    elif args.mode == "vendor":
        new_mac = generate_vendor_mac(args.oui)
    elif args.mode == "custom":
        if not args.mac:
            print("  [ERROR] --mac required in custom mode")
            sys.exit(1)
        if not is_valid_mac(args.mac):
            print(f"  [ERROR] Invalid MAC: {args.mac}")
            sys.exit(1)
        new_mac = normalise_mac(args.mac)
    else:
        print("  [INFO] Restore mode — use --mac <original> with your original MAC")
        sys.exit(0)

    current = get_current_mac(args.iface)
    print(f"\n  Interface  : {args.iface}")
    print(f"  Current MAC: {current or 'unknown'}")
    print(f"  New MAC    : {new_mac}")
    print(f"  Mode       : {args.mode}")
    print(f"  Simulate   : {args.simulate}")
    print(f"  OS         : {platform.system()}")

    info = analyse_mac(new_mac)
    print(f"\n  New MAC analysis:")
    for k, v in info.items():
        if k != 'mac':
            print(f"    {k:<20} {v}")

    if args.simulate:
        print(f"\n  [SIM] Would run spoof on {args.iface}")
    else:
        print(f"\n  Applying spoof...")
        result = spoof_mac(args.iface, new_mac, simulate=False)
        if result["success"]:
            print(f"  [OK] MAC successfully changed to {new_mac} on {args.iface}")
        else:
            print(f"  [ERR] {result.get('error', 'Unknown error')}")
    print(f"\n{'═'*60}\n")


# ── Flask web app ─────────────────────────────────────────────────────────────
HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">

<title>MAC Address Spoofer — Educational Tool | Karanam Shrivasta</title>

<!-- SEO / GEO / AEO / AIO / SXO Meta Tags -->
<meta name="description" content="Free educational MAC address spoofer tool. Learn how MAC spoofing works, generate random/vendor-based MAC addresses, and understand network privacy. Built by Karanam Shrivasta.">
<meta name="keywords" content="MAC address spoofer, MAC spoofing tool, network privacy, change MAC address, random MAC generator, OUI vendor MAC, ethical hacking education, network security learning, Karanam Shrivasta">
<meta name="author" content="Karanam Shrivasta">
<meta name="robots" content="index, follow">
<meta name="geo.region" content="IN">
<meta name="geo.placename" content="India">
<meta name="revisit-after" content="7 days">

<!-- Open Graph (AIO / Social sharing) -->
<meta property="og:title" content="MAC Address Spoofer — Educational Tool">
<meta property="og:description" content="Learn MAC spoofing safely. Generate, analyse, and simulate MAC address changes for educational network research.">
<meta property="og:type" content="website">
<meta property="og:url" content="https://github.com/mrshrivasta">

<!-- Twitter Card -->
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="MAC Address Spoofer — Educational Tool">
<meta name="twitter:description" content="Learn MAC spoofing safely. Built by Karanam Shrivasta.">
<meta name="twitter:creator" content="@mrshrivasta">

<!-- AEO / Answer Engine Optimisation: Structured Data -->
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "SoftwareApplication",
  "name": "MAC Address Spoofer",
  "description": "Educational MAC address spoofing tool for network privacy and security learning.",
  "applicationCategory": "SecurityApplication",
  "operatingSystem": "Linux, macOS, Windows",
  "author": {
    "@type": "Person",
    "name": "Karanam Shrivasta",
    "url": "https://www.linkedin.com/in/karanam-shrivasta/",
    "sameAs": ["https://github.com/mrshrivasta"]
  },
  "offers": { "@type": "Offer", "price": "0", "priceCurrency": "USD" },
  "keywords": "MAC spoofing, network privacy, ethical hacking education"
}
</script>

<style>
:root{--blue:#1A6FD4;--green:#1D9E75;--purple:#534AB7;--red:#E24B4A;--amber:#EF9F27;--bg:#f5f7fa;--card:#ffffff;--bdr:rgba(0,0,0,0.1);--text:#1a1a1a;--muted:#6b7280;--mono:'Courier New',monospace}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:system-ui,sans-serif;background:var(--bg);color:var(--text);min-height:100vh;padding:2rem 1rem}
.container{max-width:720px;margin:0 auto}
h1{font-size:24px;font-weight:700;margin-bottom:4px}
.subtitle{font-size:14px;color:var(--muted);margin-bottom:1.5rem}
.disclaimer{background:#FCEBEB;border:1px solid #F09595;border-radius:12px;padding:1.25rem;margin-bottom:1.5rem}
.disclaimer h2{font-size:14px;font-weight:700;color:#791F1F;margin-bottom:8px}
.disclaimer p{font-size:13px;color:#A32D2D;line-height:1.7;margin-bottom:6px}
.disclaimer p:last-child{margin:0}
.card{background:var(--card);border-radius:14px;border:1px solid var(--bdr);padding:1.5rem;margin-bottom:1rem}
.card h3{font-size:15px;font-weight:600;margin-bottom:1rem;color:var(--text)}
.mac-row{display:flex;align-items:center;gap:10px;margin-bottom:8px}
.mac-display{flex:1;background:#f9fafb;border:1px solid var(--bdr);border-radius:50px;padding:10px 18px;font-family:var(--mono);font-size:15px;letter-spacing:1.5px;word-break:break-all}
.badge{font-size:11px;font-weight:700;padding:4px 12px;border-radius:50px;white-space:nowrap}
.b-random{background:#E6F1FB;color:#0C447C}
.b-vendor{background:#E1F5EE;color:#085041}
.b-custom{background:#EEEDFE;color:#3C3489}
.b-orig{background:#F1EFE8;color:#444441}
.b-spoofed{background:#FCEBEB;color:#791F1F}
.bar-wrap{height:5px;background:#e5e7eb;border-radius:3px;margin:10px 0 1.25rem;overflow:hidden}
.bar{height:5px;background:var(--green);border-radius:3px;width:0%;transition:width .4s}
label{font-size:13px;color:var(--muted);display:block;margin-bottom:6px}
.tabs{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:1rem}
.tab{padding:7px 16px;border-radius:50px;border:1px solid var(--bdr);font-size:13px;cursor:pointer;background:white;color:var(--muted);transition:all .15s;user-select:none}
.tab:hover{background:#f3f4f6}
.tab.active{background:var(--blue);color:white;border-color:var(--blue)}
input[type=text]{width:100%;padding:9px 14px;border:1px solid var(--bdr);border-radius:8px;font-family:var(--mono);font-size:14px;color:var(--text);background:white;margin-bottom:8px}
input[type=text]:focus{outline:2px solid var(--blue);border-color:transparent}
.btns{display:flex;gap:8px;flex-wrap:wrap;margin-top:1rem}
.btn{padding:10px 22px;border-radius:50px;border:none;font-size:14px;font-weight:600;cursor:pointer;transition:opacity .15s}
.btn:hover{opacity:.85}
.btn-blue{background:var(--blue);color:white}
.btn-purple{background:var(--purple);color:white}
.btn-green{background:var(--green);color:white}
.btn-red{background:var(--red);color:white}
.btn-gray{background:#f3f4f6;color:var(--text);border:1px solid var(--bdr)}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin-bottom:1rem}
.stat{background:#f9fafb;border-radius:10px;padding:12px 14px}
.stat-val{font-size:15px;font-weight:700;font-family:var(--mono);color:var(--text)}
.stat-lbl{font-size:11px;color:var(--muted);margin-top:3px}
.log-box{background:#1a1a2e;border-radius:10px;padding:1rem;font-family:var(--mono);font-size:12px;max-height:180px;overflow-y:auto;line-height:2}
.log-ok{color:#4ade80}
.log-warn{color:#fbbf24}
.log-err{color:#f87171}
.log-info{color:#93c5fd}
.howto{font-size:13px;color:var(--muted);line-height:1.9;background:#f9fafb;border-radius:10px;padding:1rem}
.howto code{background:#e5e7eb;padding:1px 6px;border-radius:4px;font-family:var(--mono);font-size:12px}
.watermark{border-top:1px solid var(--bdr);padding-top:1.25rem;margin-top:1rem;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px}
.wm-left .name{font-size:14px;font-weight:700;color:var(--text)}
.wm-left .role{font-size:12px;color:var(--muted);margin-top:2px}
.wm-links{display:flex;gap:12px}
.wm-links a{font-size:13px;color:var(--blue);text-decoration:none;font-weight:500}
.wm-links a:hover{text-decoration:underline}
.copy-ok{background:var(--green)!important}
@media(max-width:480px){.mac-display{font-size:13px;letter-spacing:.5px}}
</style>
</head>
<body>
<div class="container">

  <h1>🛡️ MAC Address Spoofer</h1>
  <p class="subtitle">Educational network security tool — understand MAC spoofing safely</p>

  <div class="disclaimer" role="alert" aria-label="Legal disclaimer">
    <h2>⚠️ Legal disclaimer — read before use</h2>
    <p>This tool is provided <strong>strictly for educational, research, and legitimate privacy purposes</strong> on networks you own or have <strong>explicit written permission</strong> to test.</p>
    <p>Unauthorised MAC spoofing may violate: <strong>CFAA</strong> (United States) · <strong>Computer Misuse Act 1990</strong> (UK) · <strong>IT Act 2000</strong> (India) · and equivalent laws in your jurisdiction.</p>
    <p>The author <strong>Karanam Shrivasta</strong> and all contributors assume <strong>zero liability</strong> for any misuse, damage, or legal consequences arising from the use of this tool.</p>
    <p><strong>By using this tool you confirm you understand and accept these terms.</strong></p>
  </div>

  <div class="card">
    <h3>Current MAC address</h3>
    <div class="mac-row">
      <div class="mac-display" id="cur-mac">Loading...</div>
      <span class="badge b-orig" id="cur-badge">Original</span>
      <button class="btn btn-gray" onclick="copyCur()" id="copy-cur-btn" style="padding:8px 14px;font-size:12px">Copy</button>
    </div>
    <div style="font-size:12px;color:var(--muted)">Interface: <strong id="cur-iface">eth0</strong></div>
  </div>

  <div class="card">
    <h3>Configuration</h3>

    <label>Target interface</label>
    <div class="tabs" id="iface-tabs">
      <div class="tab active" data-val="eth0">eth0</div>
      <div class="tab" data-val="wlan0">wlan0</div>
      <div class="tab" data-val="wlan1">wlan1</div>
      <div class="tab" data-val="en0">en0 (macOS)</div>
      <div class="tab" data-val="ens33">ens33 (VM)</div>
    </div>

    <label>Spoof mode</label>
    <div class="tabs" id="mode-tabs">
      <div class="tab active" data-val="random">Random</div>
      <div class="tab" data-val="vendor">Vendor-based</div>
      <div class="tab" data-val="custom">Custom MAC</div>
      <div class="tab" data-val="restore">Restore original</div>
    </div>

    <div id="vendor-section" style="display:none">
      <label>Vendor OUI</label>
      <div class="tabs" id="vendor-tabs">
        <div class="tab active" data-oui="00:1A:2B">Apple</div>
        <div class="tab" data-oui="DC:A6:32">Raspberry Pi</div>
        <div class="tab" data-oui="00:50:56">VMware</div>
        <div class="tab" data-oui="B8:27:EB">RPi 2</div>
        <div class="tab" data-oui="3C:5A:B4">Google</div>
        <div class="tab" data-oui="00:0C:29">VMware WS</div>
        <div class="tab" data-oui="08:00:27">VirtualBox</div>
        <div class="tab" data-oui="44:65:0D">Amazon</div>
      </div>
    </div>

    <div id="custom-section" style="display:none">
      <label>Custom MAC address (XX:XX:XX:XX:XX:XX)</label>
      <input type="text" id="custom-input" placeholder="02:42:AC:11:00:02" maxlength="17">
      <div id="custom-valid" style="font-size:12px;margin-bottom:8px"></div>
    </div>

    <label>Generated / preview MAC</label>
    <div class="mac-row">
      <div class="mac-display" id="new-mac">—</div>
      <span class="badge b-random" id="new-badge">Random</span>
    </div>
    <div class="bar-wrap"><div class="bar" id="prog-bar"></div></div>

    <div class="btns">
      <button class="btn btn-blue" onclick="generate()">Generate MAC</button>
      <button class="btn btn-purple" onclick="simulateSpoof()">Simulate spoof</button>
      <button class="btn btn-red" onclick="doRestore()">Restore original</button>
      <button class="btn btn-green" onclick="copyNew()" id="copy-new-btn">Copy new MAC</button>
    </div>
  </div>

  <div class="card">
    <h3>MAC analysis</h3>
    <div class="stats">
      <div class="stat"><div class="stat-val" id="a-oui">—</div><div class="stat-lbl">OUI prefix</div></div>
      <div class="stat"><div class="stat-val" id="a-vendor">—</div><div class="stat-lbl">vendor</div></div>
      <div class="stat"><div class="stat-val" id="a-type">—</div><div class="stat-lbl">cast type</div></div>
      <div class="stat"><div class="stat-val" id="a-local">—</div><div class="stat-lbl">locally administered</div></div>
      <div class="stat"><div class="stat-val" id="a-scope">—</div><div class="stat-lbl">scope</div></div>
      <div class="stat"><div class="stat-val" id="a-nic">—</div><div class="stat-lbl">NIC-specific bytes</div></div>
    </div>
  </div>

  <div class="card">
    <h3>Activity log</h3>
    <div class="log-box" id="log"></div>
  </div>

  <div class="card">
    <h3>How MAC spoofing works</h3>
    <div class="howto">
      <p>A <strong>MAC address</strong> (Media Access Control) is a 48-bit hardware identifier assigned to every network interface card (NIC). It operates at Layer 2 of the OSI model.</p><br>
      <p><strong>Structure:</strong> <code>OO:OO:OO:DD:DD:DD</code> — first 3 bytes = OUI (manufacturer), last 3 = device-specific NIC portion.</p><br>
      <p><strong>Key bits in byte 0:</strong></p>
      <p>• Bit 0 (LSB): <code>0</code> = Unicast, <code>1</code> = Multicast</p>
      <p>• Bit 1: <code>0</code> = Globally unique (burned-in), <code>1</code> = Locally administered (spoofed)</p><br>
      <p><strong>Linux command:</strong> <code>ip link set eth0 address 02:xx:xx:xx:xx:xx</code></p>
      <p><strong>macOS command:</strong> <code>sudo ifconfig en0 ether 02:xx:xx:xx:xx:xx</code></p>
      <p><strong>Windows:</strong> Requires admin + netsh or Device Manager registry edits.</p><br>
      <p><strong>Privacy note:</strong> Always set bit 1 = 1 (locally administered) so your spoofed MAC is distinguishable from real OUI assignments.</p>
    </div>
  </div>

  <div class="watermark">
    <div class="wm-left">
      <div class="name">Made by Karanam Shrivasta</div>
      <div class="role">Network Security Educator · Ethical Hacking Researcher · Open Source Developer</div>
    </div>
    <div class="wm-links">
      <a href="https://www.linkedin.com/in/karanam-shrivasta/" target="_blank" rel="noopener">LinkedIn</a>
      <a href="https://github.com/mrshrivasta" target="_blank" rel="noopener">GitHub</a>
    </div>
  </div>

</div>

<script>
let state={iface:'eth0',mode:'random',oui:'00:1A:2B',originalMAC:null,currentMAC:null,spoofed:false};

function ts(){return new Date().toLocaleTimeString();}
function addLog(msg,type='info'){
  const el=document.getElementById('log');
  el.innerHTML+=`<span class="log-${type}">[${ts()}]</span> ${msg}\n`;
  el.scrollTop=el.scrollHeight;
}

async function loadCurrentMAC(){
  try{
    const r=await fetch(`/api/current?iface=${state.iface}`);
    const d=await r.json();
    state.originalMAC=state.originalMAC||d.mac||'Unknown';
    state.currentMAC=d.mac||'Unknown';
    document.getElementById('cur-mac').textContent=state.currentMAC;
    document.getElementById('cur-iface').textContent=state.iface;
    addLog(`Current MAC loaded: ${state.currentMAC} on ${state.iface}`,'info');
  }catch(e){
    document.getElementById('cur-mac').textContent='Could not read (run as root)';
    addLog('Could not read system MAC — try sudo','warn');
  }
}

async function generate(){
  const payload={mode:state.mode,oui:state.oui};
  if(state.mode==='custom'){
    const v=document.getElementById('custom-input').value.trim();
    payload.mac=v;
  }
  const r=await fetch('/api/generate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  const d=await r.json();
  if(d.error){addLog(d.error,'err');return;}
  document.getElementById('new-mac').textContent=d.mac;
  const nb=document.getElementById('new-badge');
  nb.textContent=d.mode_label; nb.className='badge '+d.badge_cls;
  updateAnalysis(d.analysis);
  addLog(`Generated MAC: ${d.mac} [${state.mode}]`,'ok');
}

function updateAnalysis(a){
  if(!a)return;
  document.getElementById('a-oui').textContent=a.oui||'—';
  document.getElementById('a-vendor').textContent=a.vendor||'Unknown';
  document.getElementById('a-type').textContent=a.type||'—';
  document.getElementById('a-local').textContent=a.locally_admin?'Yes':'No';
  document.getElementById('a-scope').textContent=a.scope||'—';
  document.getElementById('a-nic').textContent=a.nic_specific||'—';
}

async function simulateSpoof(){
  const mac=document.getElementById('new-mac').textContent;
  if(mac==='—'){addLog('Generate a MAC first','warn');return;}
  const bar=document.getElementById('prog-bar');
  bar.style.width='0%';
  addLog(`Simulating: ip link set ${state.iface} down`,'warn');
  setTimeout(()=>{bar.style.width='33%';addLog(`Simulating: ip link set ${state.iface} address ${mac}`,'warn');},400);
  setTimeout(()=>{bar.style.width='66%';addLog(`Simulating: ip link set ${state.iface} up`,'warn');},800);
  setTimeout(async()=>{
    bar.style.width='100%';
    const r=await fetch('/api/spoof',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({iface:state.iface,mac,simulate:true})});
    const d=await r.json();
    state.currentMAC=mac;state.spoofed=true;
    document.getElementById('cur-mac').textContent=mac;
    const cb=document.getElementById('cur-badge');
    cb.textContent='Spoofed';cb.className='badge b-spoofed';
    addLog(`[SIM] MAC changed → ${mac} on ${state.iface}`,'ok');
    setTimeout(()=>bar.style.width='0%',1000);
  },1300);
}

async function doRestore(){
  if(!state.originalMAC){addLog('Original MAC not recorded','warn');return;}
  document.getElementById('new-mac').textContent=state.originalMAC;
  document.getElementById('cur-mac').textContent=state.originalMAC;
  state.currentMAC=state.originalMAC;state.spoofed=false;
  const cb=document.getElementById('cur-badge');
  cb.textContent='Original';cb.className='badge b-orig';
  addLog(`Restored original MAC: ${state.originalMAC}`,'ok');
}

function copyCur(){
  navigator.clipboard.writeText(state.currentMAC||'');
  const b=document.getElementById('copy-cur-btn');
  b.textContent='Copied!';b.classList.add('copy-ok');
  setTimeout(()=>{b.textContent='Copy';b.classList.remove('copy-ok');},2000);
}

function copyNew(){
  const m=document.getElementById('new-mac').textContent;
  if(m==='—')return;
  navigator.clipboard.writeText(m);
  const b=document.getElementById('copy-new-btn');
  b.textContent='Copied!';b.classList.add('copy-ok');
  setTimeout(()=>{b.textContent='Copy new MAC';b.classList.remove('copy-ok');},2000);
}

document.querySelectorAll('#iface-tabs .tab').forEach(t=>t.addEventListener('click',function(){
  document.querySelectorAll('#iface-tabs .tab').forEach(x=>x.classList.remove('active'));
  this.classList.add('active');state.iface=this.dataset.val;loadCurrentMAC();
}));
document.querySelectorAll('#mode-tabs .tab').forEach(t=>t.addEventListener('click',function(){
  document.querySelectorAll('#mode-tabs .tab').forEach(x=>x.classList.remove('active'));
  this.classList.add('active');state.mode=this.dataset.val;
  document.getElementById('vendor-section').style.display=state.mode==='vendor'?'block':'none';
  document.getElementById('custom-section').style.display=state.mode==='custom'?'block':'none';
  addLog(`Mode: ${state.mode}`,'info');
}));
document.querySelectorAll('#vendor-tabs .tab').forEach(t=>t.addEventListener('click',function(){
  document.querySelectorAll('#vendor-tabs .tab').forEach(x=>x.classList.remove('active'));
  this.classList.add('active');state.oui=this.dataset.oui;
}));
document.getElementById('custom-input').addEventListener('input',function(){
  const v=this.value.trim();
  const el=document.getElementById('custom-valid');
  const ok=/^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$/.test(v);
  el.style.color=ok?'#1D9E75':'#E24B4A';
  el.textContent=v?ok?'✓ Valid MAC format':'✗ Invalid — use XX:XX:XX:XX:XX:XX':'';
});

loadCurrentMAC();
addLog('MAC Spoofer initialised — educational mode','ok');
addLog('Made by Karanam Shrivasta | github.com/mrshrivasta','info');
</script>
</body>
</html>
"""


def web_mode():
    try:
        from flask import Flask, request, jsonify
    except ImportError:
        print("Flask not installed. Run: pip install flask")
        sys.exit(1)

    app = Flask(__name__)
    app.config["JSONIFY_PRETTYPRINT_REGULAR"] = True

    @app.route("/")
    def index():
        return HTML

    @app.route("/api/current")
    def api_current():
        iface = request.args.get("iface", "eth0")
        mac = get_current_mac(iface)
        return jsonify({"mac": mac, "iface": iface})

    @app.route("/api/generate", methods=["POST"])
    def api_generate():
        data  = request.get_json(force=True)
        mode  = data.get("mode", "random")
        oui   = data.get("oui", "00:1A:2B")
        custom = data.get("mac", "")

        badge_map = {
            "random": ("b-random", "Random"),
            "vendor": ("b-vendor", OUI_VENDORS.get(oui, "Vendor")),
            "custom": ("b-custom", "Custom"),
            "restore": ("b-orig", "Original"),
        }

        if mode == "random":
            mac = generate_random_mac()
        elif mode == "vendor":
            mac = generate_vendor_mac(oui)
        elif mode == "custom":
            if not is_valid_mac(custom):
                return jsonify({"error": f"Invalid MAC: {custom}"}), 400
            mac = normalise_mac(custom)
        else:
            return jsonify({"error": "Use restore button instead"}), 400

        bc, bl = badge_map.get(mode, ("b-random", "Random"))
        analysis = analyse_mac(mac)
        return jsonify({
            "mac": mac,
            "mode": mode,
            "badge_cls": bc,
            "mode_label": bl,
            "analysis": analysis,
        })

    @app.route("/api/spoof", methods=["POST"])
    def api_spoof():
        data     = request.get_json(force=True)
        iface    = data.get("iface", "eth0")
        mac      = data.get("mac", "")
        simulate = data.get("simulate", True)   # Always simulate by default for safety

        if not is_valid_mac(mac):
            return jsonify({"success": False, "error": "Invalid MAC"}), 400

        result = spoof_mac(iface, mac, simulate=simulate)
        result["timestamp"] = datetime.now().isoformat()
        return jsonify(result)

    @app.route("/api/oui")
    def api_oui():
        return jsonify(OUI_VENDORS)

    @app.route("/api/analyse")
    def api_analyse():
        mac = request.args.get("mac", "")
        if not is_valid_mac(mac):
            return jsonify({"error": "Invalid MAC"}), 400
        return jsonify(analyse_mac(mac))

    print("\n" + "═"*58)
    print("  🛡  MAC Address Spoofer — Educational Tool")
    print("  Made by Karanam Shrivasta")
    print("  LinkedIn: linkedin.com/in/karanam-shrivasta")
    print("  GitHub  : github.com/mrshrivasta")
    print("  ⚠  Educational use only — authorised networks only")
    print("═"*58)
    print(f"\n  Running at http://localhost:5000\n")
    app.run(debug=False, port=5000)


if __name__ == "__main__":
    cli_mode()