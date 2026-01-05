#!/usr/bin/env python3
"""
Network Monitor - A lightweight network monitoring tool
Demonstrates: Python scripting, networking concepts, web interfaces
"""

import subprocess
import socket
import platform
import time
import json
import threading
from datetime import datetime
from flask import Flask, render_template, jsonify
import os

app = Flask(__name__)

# ============================================================================
# CONFIGURATION - Edit this section to match your network
# ============================================================================

MONITORED_HOSTS = [
    # Format: {"name": "Display Name", "host": "IP or hostname", "type": "device type"}
    # Network Infrastructure
    {"name": "pfSense Firewall", "host": "192.168.1.1", "type": "firewall"},
    {"name": "Core Switch", "host": "192.168.10.2", "type": "switch"},
    
    # Servers
    {"name": "DC01 - Primary DC", "host": "192.168.20.10", "type": "server"},
    {"name": "DC02 - Secondary DC", "host": "192.168.20.11", "type": "server"},
    {"name": "File Server", "host": "192.168.20.30", "type": "server"},
    
    # External (for WAN connectivity check)
    {"name": "Google DNS", "host": "8.8.8.8", "type": "external"},
    {"name": "Cloudflare DNS", "host": "1.1.1.1", "type": "external"},
]

MONITORED_SERVICES = [
    # Format: {"name": "Service Name", "host": "IP", "port": port_number, "type": "service type"}
    {"name": "DNS (DC01)", "host": "192.168.20.10", "port": 53, "type": "dns"},
    {"name": "LDAP (DC01)", "host": "192.168.20.10", "port": 389, "type": "directory"},
    {"name": "HTTP (External)", "host": "8.8.8.8", "port": 443, "type": "web"},
    {"name": "SMB (File Server)", "host": "192.168.20.30", "port": 445, "type": "file"},
]

# How often to refresh (seconds)
REFRESH_INTERVAL = 30

# ============================================================================
# MONITORING FUNCTIONS
# ============================================================================

# Global storage for results
monitor_data = {
    "hosts": [],
    "services": [],
    "last_update": None,
    "stats": {"hosts_up": 0, "hosts_down": 0, "services_up": 0, "services_down": 0}
}

def ping_host(host, timeout=2):
    """
    Ping a host and return (status, latency_ms)
    Works on both Windows and Linux
    """
    param = "-n" if platform.system().lower() == "windows" else "-c"
    timeout_param = "-w" if platform.system().lower() == "windows" else "-W"
    
    try:
        start_time = time.time()
        result = subprocess.run(
            ["ping", param, "1", timeout_param, str(timeout * 1000 if platform.system().lower() == "windows" else timeout), host],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout + 1
        )
        latency = round((time.time() - start_time) * 1000, 2)
        
        if result.returncode == 0:
            # Try to extract actual latency from ping output
            output = result.stdout.decode()
            if "time=" in output:
                try:
                    time_part = output.split("time=")[1].split()[0]
                    latency = float(time_part.replace("ms", ""))
                except:
                    pass
            return True, latency
        else:
            return False, None
    except subprocess.TimeoutExpired:
        return False, None
    except Exception as e:
        return False, None

def check_port(host, port, timeout=3):
    """
    Check if a TCP port is open
    Returns (status, response_time_ms)
    """
    try:
        start_time = time.time()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        response_time = round((time.time() - start_time) * 1000, 2)
        sock.close()
        
        if result == 0:
            return True, response_time
        else:
            return False, None
    except Exception as e:
        return False, None

def get_status_class(status):
    """Return CSS class based on status"""
    return "status-up" if status else "status-down"

def run_monitoring_cycle():
    """Run one complete monitoring cycle"""
    global monitor_data
    
    hosts_results = []
    services_results = []
    hosts_up = 0
    hosts_down = 0
    services_up = 0
    services_down = 0
    
    # Check all hosts
    for host_config in MONITORED_HOSTS:
        status, latency = ping_host(host_config["host"])
        
        if status:
            hosts_up += 1
        else:
            hosts_down += 1
            
        hosts_results.append({
            "name": host_config["name"],
            "host": host_config["host"],
            "type": host_config["type"],
            "status": status,
            "latency": latency,
            "status_text": "UP" if status else "DOWN",
            "status_class": get_status_class(status)
        })
    
    # Check all services
    for service_config in MONITORED_SERVICES:
        status, response_time = check_port(service_config["host"], service_config["port"])
        
        if status:
            services_up += 1
        else:
            services_down += 1
            
        services_results.append({
            "name": service_config["name"],
            "host": service_config["host"],
            "port": service_config["port"],
            "type": service_config["type"],
            "status": status,
            "response_time": response_time,
            "status_text": "UP" if status else "DOWN",
            "status_class": get_status_class(status)
        })
    
    # Update global data
    monitor_data = {
        "hosts": hosts_results,
        "services": services_results,
        "last_update": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "stats": {
            "hosts_up": hosts_up,
            "hosts_down": hosts_down,
            "services_up": services_up,
            "services_down": services_down,
            "total_hosts": len(MONITORED_HOSTS),
            "total_services": len(MONITORED_SERVICES)
        }
    }

def background_monitor():
    """Background thread that continuously monitors"""
    while True:
        run_monitoring_cycle()
        time.sleep(REFRESH_INTERVAL)

# ============================================================================
# WEB ROUTES
# ============================================================================

@app.route("/")
def dashboard():
    """Main dashboard page"""
    return render_template("dashboard.html")

@app.route("/api/status")
def api_status():
    """API endpoint for current status"""
    return jsonify(monitor_data)

@app.route("/api/refresh")
def api_refresh():
    """Force a refresh of monitoring data"""
    run_monitoring_cycle()
    return jsonify({"status": "refreshed", "data": monitor_data})

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("  Network Monitor Dashboard")
    print("=" * 60)
    print(f"  Monitoring {len(MONITORED_HOSTS)} hosts and {len(MONITORED_SERVICES)} services")
    print(f"  Refresh interval: {REFRESH_INTERVAL} seconds")
    print("=" * 60)
    print("\n  Starting initial scan...")
    
    # Run initial scan
    run_monitoring_cycle()
    print("  Initial scan complete!")
    
    # Start background monitoring thread
    monitor_thread = threading.Thread(target=background_monitor, daemon=True)
    monitor_thread.start()
    
    print("\n  Dashboard available at: http://localhost:5000")
    print("  Press Ctrl+C to stop\n")
    
    # Start web server
    app.run(host="0.0.0.0", port=5000, debug=False)
