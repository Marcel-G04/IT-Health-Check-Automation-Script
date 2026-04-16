# IT Health Check & Automation Script

## 📌 Project Overview

**IT Health Check** is a comprehensive system diagnostic tool designed to perform a complete health check of a Windows computer with just one click. This script provides IT support teams and system administrators with a quick way to assess computer hardware status, network connectivity, and system performance without requiring manual investigation.

The tool generates detailed reports in both human-readable (.txt) and machine-readable (.json) formats, making it easy to track system health over time or integrate with monitoring systems.

## 🎯 Key Features

✅ **Disk Space Monitoring**
   - Scans all available disk partitions
   - Reports total, used, and free space in GB
   - Calculates usage percentage with status indicators (OK/WARNING)

✅ **Memory Usage Analysis**
   - Tracks RAM consumption and availability
   - Monitors SWAP usage
   - Identifies memory pressure issues

✅ **Network Connectivity Testing**
   - Pings default gateway to verify local network
   - Tests DNS resolution (Google DNS - 8.8.8.8)
   - Verifies internet connectivity via DNS lookup

✅ **Process Management**
   - Lists top 10 CPU-consuming processes
   - Lists top 10 memory-consuming processes
   - Helps identify performance bottlenecks

✅ **Automatic Temp Cleanup**
   - Cleans Windows temporary files
   - Removes files from multiple temp locations
   - Reports locked vs. successfully deleted files

✅ **Report Generation**
   - Exports results to .txt format (human-readable)
   - Exports results to .json format (machine-readable)
   - Timestamps all reports for version history

✅ **Multiple Interfaces**
   - Command-line interface for scripting
   - GUI launcher with live output
   - Advanced CLI with parameter control

## 📋 Requirements

- **Python**: 3.6 or higher
- **OS**: Windows 7+ (Linux/macOS compatible with modifications)
- **Disk Space**: ~50MB available
- **Dependencies**: psutil (auto-installed)

## 🚀 Installation

### Method 1: Quick Start (Recommended)

1. **Install Python 3.6+** from [python.org](https://www.python.org/)
   - Make sure to select "Add Python to PATH" during installation

2. **Run the batch file** (double-click)
   ```
   run_script.bat
   ```
   
   This automatically installs dependencies (psutil) and runs the health check. Results display in the console with status indicators (OK/WARNING).

3. **Reports are saved to:** `C:\Users\[YourUsername]\ITHealthCheck_Reports\`

### Method 2: Manual Installation

1. **Install Python 3.6+** from [python.org](https://www.python.org/)
   - Make sure to select "Add Python to PATH" during installation

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the script**
   ```bash
   python health_check.py
   ```

### Method 3: GUI Interface

1. **Double-click** `gui_launcher.bat`
2. Configure your preferred options
3. Click "Run Check"

## 🔧 Usage

### Basic Usage

```bash
# Standard full health check
python health_check.py

# With GUI
python gui_launcher.py
```

### Advanced Options

```bash
# Skip certain checks
python advanced_cli.py --skip-disk --skip-ram

# Disable automatic cleanup
python advanced_cli.py --no-cleanup

# Change report directory
python advanced_cli.py --report-dir "C:\Reports\"

# Show only specific number of processes
python advanced_cli.py --processes 20

# Export only JSON format
python advanced_cli.py --format json

# Get help
python advanced_cli.py --help
```

## 📊 Output & Reports

### Console Output

The script displays results in real-time:
- System information and uptime
- Disk usage for each partition with status (OK if < 80%, WARNING if >= 80%)
- Available memory and SWAP status
- Network connectivity status with resolved addresses
- Resource-consuming processes (top 10 by CPU and RAM)
- Cleanup operations summary
- Overall system health verdict with identified issues

### Report Location

Reports are saved to:
```
C:\Users\[YourUsername]\ITHealthCheck_Reports\
```

### Report Formats

**Text Report** (`IT_HealthCheck_YYYYMMDD_HHMMSS.txt`)
```
======================================================================
IT HEALTH CHECK & AUTOMATION SCRIPT - REPORT
======================================================================

Timestamp: 2026-04-16 14:30:45
Computer: LAPTOP-XYZ
Operating System: Windows 11
Uptime: 45.32 days

----------------------------------------------------------------------
DISK SPACE
----------------------------------------------------------------------
C:\:
  Total: 1024.00GB
  Used: 512.00GB (50.0%)
  Free: 512.00GB

----------------------------------------------------------------------
RAM USAGE
----------------------------------------------------------------------
Total: 32.00GB
Used: 11.20GB (35.0%)
Available: 20.80GB
Swap: 16.00GB (25% used)

----------------------------------------------------------------------
NETWORK CONNECTIVITY
----------------------------------------------------------------------
Gateway: 192.168.1.1 - OK
DNS: 8.8.8.8 - OK
Internet: Connected - OK

----------------------------------------------------------------------
PROCESSES
----------------------------------------------------------------------
Top 10 by CPU:
  chrome.exe: 12.5% CPU, 5.23% RAM
  python.exe: 8.3% CPU, 2.10% RAM

----------------------------------------------------------------------
TEMPORARY FILES CLEANUP
----------------------------------------------------------------------
Deleted files: 847
Space freed: 256.50MB
Total found: 889 files
Locked files (in use): 42

======================================================================
End of report
======================================================================
```

**JSON Report** (`IT_HealthCheck_YYYYMMDD_HHMMSS.json`)
```json
{
  "system": {
    "timestamp": "2026-04-16 14:30:45",
    "computer_name": "LAPTOP-XYZ",
    "os": "Windows 11"
  },
  "disk_space": {
    "C:\\": {
      "total_gb": 1024,
      "used_gb": 512,
      "free_gb": 512,
      "percent_used": 50
    }
  }
}
```

## 📈 Interpreting Results

### Status Indicators

**OK**: Status is healthy, no action required
- Disk usage: < 80%
- RAM usage: < 80%
- Network: All connectivity tests pass

**WARNING**: Status needs attention
- Disk usage: >= 80% (consider cleanup)
- RAM usage: >= 80% (close unnecessary apps)
- Network: One or more connectivity tests failed

### Monitoring Guidelines

**Disk Space Interpretation**
- **< 50% used**: Excellent, plenty of free space
- **50-80% used**: Normal operation, no action needed
- **80-90% used**: Monitor closely, consider cleanup
- **> 90% used**: CRITICAL, delete files immediately to prevent system issues

**Network Connectivity**
- **Gateway reachable**: Local network is working
- **DNS reachable**: DNS resolution is working
- **Internet connected**: WAN connectivity is available

If any network test fails, check your network settings and connectivity

## ⚙️ Detailed Features

### Disk Space Analysis
- Scans all partitions (C:, D:, etc.)
- Calculates free/used ratio
- Provides GB and percentage metrics
- Identifies full drives that need attention

### Memory Monitoring
- Shows total installed RAM
- Reports current usage in GB and percentage
- Monitors virtual memory (SWAP)
- Warns if RAM pressure is high

### Network Testing
- Attempts to reach default gateway (checks LAN)
- Tests Google DNS (checks DNS resolution)
- Verifies internet connectivity (checks WAN)
- Each test has a 2-second timeout

### Process Analysis
- Iterates through all running processes
- Calculates CPU and memory usage per process
- Ranks processes by resource consumption
- Identifies resource hogs affecting performance

### Cleanup Operations
- Finds files in Windows temp directories
- Attempts to delete unreferenced files
- Reports locked files (in use by system)
- Distinguishes between deleted and skipped files

## 🔐 Security & Safety

- ✅ **No external communication** except network tests
- ✅ **No data sent anywhere** - all processing local
- ✅ **Safe cleanup** - only removes temporary files
- ✅ **Respects file locks** - won't force-delete active files
- ✅ **Reports public data only** - no sensitive information

## 🛠️ Extending the Script

The modular design makes it easy to add new checks:

```python
def check_services(self) -> Dict[str, Any]:
    """Check if critical services are running"""
    print("Checking Windows services...")
    # Your code here
    return {"services": [...]}

# Add to generate_report():
report["services"] = self.check_services()
```

## ⚠️ Common Issues

### "Python not found"
- Install Python 3.6+ from python.org
- Select "Add Python to PATH"
- Restart your computer

### "psutil module not found"
- Run: `pip install psutil`
- Or double-click `run_script.bat` to auto-install

### "Permission Denied" errors
- Run Command Prompt as Administrator
- Re-run the health check script

### Locked temp files
- These are in-use by Windows processes
- Run as Administrator to remove
- Restart often clears these automatically

## 📝 License

Free for internal use.

## 👨‍💼 Support & Troubleshooting

**For issues:**
1. Ensure Python 3.6+ is installed
2. Run `pip install -r requirements.txt`
3. Try running as Administrator
4. Check generated reports in `ITHealthCheck_Reports/`

---

**Created**: April 2026  
**Version**: 1.0  
**Compatibility**: Windows 7+

## �‍💻 Author

**Marcel Górski**  
GitHub: [@Marcel-G04](https://github.com/Marcel-G04)

## �📝 License & Copyright

**Copyright © 2026 Marcel Górski**

This software is provided for internal use only. All rights reserved.

**Unauthorized copying, distribution, modification, or use of this software is strictly prohibited.**

For licensing inquiries or usage permissions, contact the copyright holder.

---
