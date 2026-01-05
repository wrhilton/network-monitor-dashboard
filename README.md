# Network Monitor Dashboard

A lightweight, self-hosted network monitoring tool with a real-time web dashboard. Built to monitor host availability and service status across a home lab or small business network.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-2.0+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## Features

- **Real-time Host Monitoring** - ICMP ping checks with latency tracking
- **Service Port Monitoring** - TCP port availability checks for critical services
- **Web Dashboard** - Modern, responsive interface with auto-refresh
- **Zero Dependencies on External Services** - Runs entirely on your local network
- **Easy Configuration** - Simple Python list to define monitored hosts/services
- **REST API** - JSON endpoints for integration with other tools
- **Cross-Platform** - Works on Windows, Linux, and macOS

## Screenshots

*Dashboard showing host and service status with latency metrics*

```
┌─────────────────────────────────────────────────────────────┐
│                    Network Monitor                          │
├─────────────┬─────────────┬─────────────┬─────────────────── │
│  5 Hosts    │  0 Hosts    │  4 Services │  0 Services       │
│  Online     │  Offline    │  Up         │  Down             │
├─────────────┴─────────────┴─────────────┴─────────────────── │
│                                                             │
│  🖥️ Host Status                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ [FIREWALL] pfSense Firewall     192.168.1.1   ● UP  │   │
│  │ [SWITCH]   Core Switch          192.168.10.2  ● UP  │   │
│  │ [SERVER]   DC01 - Primary DC    192.168.20.10 ● UP  │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  ⚡ Service Status                                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ [DNS]  DNS (DC01)      192.168.20.10:53       ● UP  │   │
│  │ [LDAP] LDAP (DC01)     192.168.20.10:389      ● UP  │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Network access to hosts you want to monitor

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/network-monitor.git
cd network-monitor

# Install dependencies
pip install -r requirements.txt

# Run the monitor
python network_monitor.py
```

### Access the Dashboard

Open your browser and navigate to:
```
http://localhost:5000
```

## Configuration

Edit the `MONITORED_HOSTS` and `MONITORED_SERVICES` lists in `network_monitor.py`:

### Adding Hosts

```python
MONITORED_HOSTS = [
    {"name": "pfSense Firewall", "host": "192.168.1.1", "type": "firewall"},
    {"name": "Core Switch", "host": "192.168.10.2", "type": "switch"},
    {"name": "Domain Controller", "host": "192.168.20.10", "type": "server"},
    {"name": "Google DNS", "host": "8.8.8.8", "type": "external"},
]
```

### Adding Services

```python
MONITORED_SERVICES = [
    {"name": "DNS", "host": "192.168.20.10", "port": 53, "type": "dns"},
    {"name": "LDAP", "host": "192.168.20.10", "port": 389, "type": "directory"},
    {"name": "SMB", "host": "192.168.20.30", "port": 445, "type": "file"},
    {"name": "HTTPS", "host": "192.168.20.40", "port": 443, "type": "web"},
]
```

### Supported Device/Service Types

| Type | Description | Color |
|------|-------------|-------|
| `firewall` | Firewall/Router | Red |
| `switch` | Network Switch | Blue |
| `server` | Server | Purple |
| `external` | External/Internet | Green |
| `dns` | DNS Service | Yellow |
| `directory` | LDAP/AD Service | Pink |
| `web` | HTTP/HTTPS Service | Cyan |
| `file` | File Share (SMB/NFS) | Orange |

### Adjusting Refresh Interval

```python
REFRESH_INTERVAL = 30  # seconds
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Web dashboard |
| `/api/status` | GET | Current status of all hosts and services (JSON) |
| `/api/refresh` | GET | Force immediate refresh and return updated status |

### Example API Response

```json
{
  "hosts": [
    {
      "name": "pfSense Firewall",
      "host": "192.168.1.1",
      "type": "firewall",
      "status": true,
      "latency": 1.23,
      "status_text": "UP"
    }
  ],
  "services": [
    {
      "name": "DNS (DC01)",
      "host": "192.168.20.10",
      "port": 53,
      "status": true,
      "response_time": 2.45
    }
  ],
  "last_update": "2025-01-04 14:30:00",
  "stats": {
    "hosts_up": 5,
    "hosts_down": 0,
    "services_up": 4,
    "services_down": 0
  }
}
```

## Running as a Service

### Linux (systemd)

Create `/etc/systemd/system/network-monitor.service`:

```ini
[Unit]
Description=Network Monitor Dashboard
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/network-monitor
ExecStart=/usr/bin/python3 network_monitor.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable network-monitor
sudo systemctl start network-monitor
```

### Windows (Task Scheduler)

1. Open Task Scheduler
2. Create Basic Task → "Network Monitor"
3. Trigger: "When the computer starts"
4. Action: Start a program
   - Program: `python`
   - Arguments: `C:\path\to\network_monitor.py`
   - Start in: `C:\path\to\network-monitor`

## Project Structure

```
network-monitor/
├── network_monitor.py      # Main application
├── requirements.txt        # Python dependencies
├── README.md              # This file
└── templates/
    └── dashboard.html     # Web dashboard template
```

## Technical Details

### How It Works

1. **Host Monitoring**: Uses ICMP ping to check host availability and measure latency
2. **Service Monitoring**: Attempts TCP connection to specified ports
3. **Background Thread**: Continuously monitors at configured interval
4. **Web Server**: Flask serves the dashboard and API endpoints
5. **Real-time Updates**: JavaScript fetches status via API every 30 seconds

### Network Concepts Demonstrated

- ICMP (Ping) for reachability testing
- TCP port scanning for service availability
- Network segmentation awareness (monitoring across VLANs)
- Service dependency mapping (DNS, LDAP, SMB)
- Latency measurement and thresholds

## Troubleshooting

### "Permission denied" on Linux when pinging

Ping requires raw socket access. Either:
```bash
# Run as root (not recommended for production)
sudo python network_monitor.py

# Or grant capability to Python
sudo setcap cap_net_raw+ep $(which python3)
```

### Dashboard not loading

1. Check if port 5000 is available: `netstat -an | grep 5000`
2. Try a different port: Change `app.run(port=5000)` to another port

### Hosts showing as DOWN but are reachable

1. Check firewall rules - ICMP may be blocked
2. Verify IP addresses are correct
3. Test manually: `ping <ip_address>`

## Future Enhancements

- [ ] Email/Slack alerting on status changes
- [ ] Historical uptime tracking with graphs
- [ ] SNMP support for detailed device metrics
- [ ] Docker containerization
- [ ] Configuration file (YAML/JSON) instead of editing Python

## License

MIT License - Feel free to use and modify for your own projects.

## Author

Wesley - [GitHub](https://github.com/YOUR_USERNAME)

---

*Built as a portfolio project demonstrating network administration and Python scripting skills.*
