# 🛡️ MAC Address Spoofer — Educational Tool

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python)
![Flask](https://img.shields.io/badge/Flask-Web%20Dashboard-black?style=for-the-badge&logo=flask)
![Cybersecurity](https://img.shields.io/badge/Cybersecurity-Educational-red?style=for-the-badge)
![Networking](https://img.shields.io/badge/Networking-MAC%20Spoofing-success?style=for-the-badge)
![Privacy](https://img.shields.io/badge/Privacy-Network%20Research-green?style=for-the-badge)
![Open Source](https://img.shields.io/badge/Open%20Source-GitHub-181717?style=for-the-badge&logo=github)

<img src="https://readme-typing-svg.herokuapp.com?font=Fira+Code&size=24&pause=1000&color=1A6FD4&center=true&vCenter=true&width=1100&lines=MAC+Address+Spoofer+%7C+Educational+Tool;Network+Privacy+%2B+MAC+Analysis;Python+%2B+Flask+Cybersecurity+Project;Generate+%2B+Analyse+%2B+Simulate+MAC+Addresses;Ethical+Hacking+Learning+Dashboard" />

### ⚡ Educational MAC Address Spoofing & Analysis Tool

### 🔥 Random MAC Generation • Vendor OUI Analysis • Flask Dashboard • Simulation Mode

</div>

---

# 📌 Overview

MAC Address Spoofer is a modern cybersecurity-inspired educational tool built using:

- Python
- Flask
- cryptographic randomness
- networking utilities
- MAC address analysis

The project provides both:

✅ CLI mode  
✅ Web dashboard mode  

and allows users to:

- generate random MAC addresses
- generate vendor-based MAC addresses
- analyse MAC addresses
- simulate spoofing commands
- learn MAC address structure
- understand network privacy concepts

---

# ⚠️ LEGAL DISCLAIMER

```txt
This project is STRICTLY for:

- educational purposes
- privacy research
- authorised security testing
- owned networks only

Unauthorized MAC spoofing may violate:

• CFAA (United States)
• Computer Misuse Act 1990 (United Kingdom)
• Information Technology Act 2000 (India)

The author assumes ZERO liability for misuse.
```

---

# 🚀 Features

# 🛡️ MAC Address Generation

- Random MAC generation
- Vendor-based MAC generation
- Custom MAC support
- Locally administered MAC support
- Unicast MAC generation
- OUI-aware generation

---

# 🔍 MAC Address Analysis

Analyse:

- vendor OUI
- multicast/unicast
- locally administered bit
- globally unique bit
- NIC-specific bytes
- broadcast detection

---

# 🌐 Web Dashboard

- Modern Flask dashboard
- Interactive UI
- Responsive design
- Real-time MAC generation
- Live analysis
- Copy-to-clipboard support
- Animated interface

---

# 🧠 Educational Features

- MAC structure explanation
- OSI Layer 2 learning
- Network privacy concepts
- OUI vendor analysis
- Spoofing simulation mode
- Command examples

---

# ⚡ CLI Support

Generate MACs directly from terminal:

```bash
python mac_spoofer.py
```

---

# 🔥 Simulation System

Safe spoof simulation mode:

```bash
--simulate
```

Prevents accidental real network modification.

---

# 📊 Vendor OUI Database

Includes known vendors such as:

- Apple
- VMware
- Raspberry Pi
- Cisco
- Amazon
- Google
- Dell
- Asus
- VirtualBox

---

# 🎨 UI Features

- Cybersecurity-style dashboard
- Dark-inspired UI
- Animated progress indicators
- Real-time logs
- Live status updates
- Mobile responsive interface

---

# 🧠 Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend |
| Flask | Web server |
| secrets | Cryptographic randomness |
| subprocess | System commands |
| argparse | CLI parsing |
| HTML5 | Frontend |
| CSS3 | Styling |
| JavaScript | Interactive dashboard |

---

# 📥 Installation Guide

# 🐍 Step 1 — Install Python

Download Python:

🔗 https://www.python.org/downloads/

### IMPORTANT

During installation:

✅ Enable:

```txt
Add Python to PATH
```

---

# 📦 Step 2 — Install Flask

Open:

```txt
Command Prompt
```

Run:

```bash
pip install flask
```

---

# 📂 Step 3 — Clone Repository

```bash
git clone https://github.com/mrshrivasta/MAC-address-spoofer-educational-.git
```

---

# 📁 Step 4 — Open Folder

```bash
cd MAC-address-spoofer-educational-
```

---

# 🚀 Step 5 — Run CLI Mode

```bash
python mac_spoofer.py
```

---

# 🌐 Step 6 — Run Web Dashboard

```bash
python mac_spoofer.py --web
```

---

# 🌍 Step 7 — Open Browser

Open:

```txt
http://localhost:5000
```

---

# ⚡ Quick Start

```bash
pip install flask
python mac_spoofer.py --web
```

---

# 🖥️ CLI Usage

# Generate Random MAC

```bash
python mac_spoofer.py --mode random
```

---

# Generate Vendor-Based MAC

```bash
python mac_spoofer.py --mode vendor --oui 00:1A:2B
```

---

# Custom MAC

```bash
python mac_spoofer.py --mode custom --mac 02:42:AC:11:00:02
```

---

# Analyse MAC Address

```bash
python mac_spoofer.py --analyse 00:1A:2B:44:55:66
```

---

# Simulate Spoofing

```bash
python mac_spoofer.py --simulate
```

---

# List Known Vendors

```bash
python mac_spoofer.py --list-oui
```

---

# Full Example

```bash
python mac_spoofer.py --iface wlan0 --mode vendor --oui 00:50:56 --simulate
```

---

# 🌐 Web Dashboard Features

# 🛡️ Current MAC Viewer

Displays:

- current MAC
- interface
- spoofed/original state

---

# 🔥 MAC Generator

Supports:

- random mode
- vendor mode
- custom mode
- restore mode

---

# 📊 MAC Analysis

Displays:

- OUI prefix
- vendor name
- multicast/unicast
- local/global scope
- NIC-specific bytes

---

# 📜 Activity Logs

Real-time logs for:

- MAC generation
- spoof simulation
- interface changes
- analysis events

---

# 🧠 Educational Explanation Panel

Explains:

- MAC structure
- Layer 2 networking
- spoofing concepts
- Linux/macOS commands
- privacy implications

---

# 🔒 Security Architecture

# 🎲 Cryptographically Secure MAC Generation

Uses Python's:

```python
secrets
```

module for randomness.

Benefits:

✅ secure random bytes  
✅ unpredictable MAC generation  
✅ safer spoof simulation  

---

# 🔥 Locally Administered MAC Support

Generated MACs automatically:

- set locally administered bit
- clear multicast bit

This follows proper spoofing conventions.

---

# 🌐 Cross-Platform Support

Supports:

- Linux
- macOS
- Windows (simulation mode)

---

# 📡 API Endpoints

# `/api/current`

Returns:

- current MAC
- selected interface

---

# `/api/generate`

Generates MAC addresses.

Supports:

- random
- vendor
- custom

---

# `/api/spoof`

Simulates spoofing commands. :contentReference[oaicite:0]{index=0}

---

# `/api/analyse`

Returns MAC analysis information.

---

# `/api/oui`

Returns known OUI vendor database.

---

# 🌐 SEO Keywords

MAC Address Spoofer, MAC Spoofing Tool, Educational MAC Spoofer, Python MAC Address Tool, Flask Cybersecurity Project, MAC Address Generator, Network Privacy Tool, MAC Analysis Utility, Ethical Hacking Educational Tool, OUI Vendor Generator, Networking Security Project, Python Networking Tool

---

# 📂 Project Architecture

```txt
mac_spoofer.py
│
├── Flask Dashboard
├── CLI Engine
├── MAC Generator
├── Vendor OUI Database
├── MAC Analysis Engine
├── Spoof Simulation System
├── API Endpoints
├── Logging System
└── Educational Dashboard
```

---

# ⚡ Why This Project?

Most beginner projects are:

- calculator
- to-do app
- weather app

This project demonstrates:

✅ networking concepts  
✅ MAC address analysis  
✅ cybersecurity learning  
✅ Flask dashboard development  
✅ system command handling  
✅ cryptographic randomness  
✅ CLI engineering  
✅ real-time UI development  

---

# 🧠 Learning Concepts

This project helps learn:

- networking basics
- MAC addresses
- Layer 2 networking
- OSI model
- OUI vendor prefixes
- network privacy
- Flask development
- cybersecurity concepts

---

# ⚠️ Educational Purpose

This project is intended for:

- network education
- cybersecurity learning
- privacy research
- ethical hacking education
- networking experiments

---

# 🔒 Security Notice

```txt
DO NOT:
- spoof on unauthorized networks
- bypass network restrictions illegally
- impersonate devices maliciously
- misuse this project

ONLY use on:
- owned networks
- lab environments
- educational setups
- authorized systems
```

---

# 🛠️ Troubleshooting

# ❌ pip not recognized

Run:

```bash
python -m pip install flask
```

---

# ❌ Python not recognized

Reinstall Python and enable:

```txt
Add Python to PATH
```

---

# ❌ Flask module not found

Run:

```bash
pip install flask
```

---

# ❌ Permission denied

Linux/macOS may require:

```bash
sudo
```

---

# ❌ Windows spoofing limitations

Windows often requires:

- Administrator privileges
- Device Manager edits
- Registry changes
- netsh commands

Simulation mode is recommended.

---

# ❌ Port 5000 already in use

Change:

```python
app.run(port=5000)
```

to:

```python
app.run(port=5050)
```

---

# 📈 Performance Notes

- Lightweight Flask backend
- Fast MAC generation
- Efficient analysis engine
- Low memory usage
- Minimal dependencies

---

# 🚀 Future Improvements

- Dark mode
- Better vendor database
- Docker support
- Wi-Fi adapter detection
- Network interface scanning
- Async APIs
- Better Windows support
- Packet analysis integration

---

# 🤝 Contributing

Pull requests are welcome.

Steps:

1. Fork repository
2. Create branch
3. Commit changes
4. Push updates
5. Open pull request

---

# ⭐ Support

If you like this project:

⭐ Star the repository  
🍴 Fork the repository  
📢 Share the project  

---

# 👨‍💻 Author

# Karanam Shrivasta

### 🌐 GitHub

:contentReference[oaicite:1]{index=1}

### 💼 LinkedIn

:contentReference[oaicite:2]{index=2}

---

# 📜 License

MIT License

---

# 🔥 Fun Fact

This complete networking education dashboard runs from:

```txt
One Python file.
```

---

<div align="center">

# 🛡️ MAC Address Spoofer

### ⚡ Educational Networking Security Tool

### 🚀 Built With Python + Flask

<img src="https://readme-typing-svg.herokuapp.com?font=Fira+Code&size=20&pause=1000&color=1A6FD4&center=true&vCenter=true&width=1000&lines=Made+By+Karanam+Shrivasta;Educational+Cybersecurity+Project;MAC+Address+Analysis+Dashboard;Python+%2B+Flask+Networking+Tool" />

</div>
