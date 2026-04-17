#!/usr/bin/env python3
# IT Health Check & Automation Script
# Copyright (c) 2026 Marcel Górski
# Licensed under the MIT License - see LICENSE file for details
"""
IT Health Check & Automation Script
Computer health diagnostics and automation tool
"""

import os
import sys
import json
import socket
import subprocess
import psutil
import platform
from datetime import datetime
from typing import Dict, List, Any


class ITHealthCheck:
    """Main class for IT health diagnostics"""
    
    def __init__(self, report_dir: str = None):
        """Initialize report directory"""
        self.report_dir = report_dir or os.path.expanduser("~\\ITHealthCheck_Reports")
        os.makedirs(self.report_dir, exist_ok=True)
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
    def check_disk_space(self) -> Dict[str, Any]:
        """Check free disk space on all partitions"""
        print("\nChecking disk space...")
        disk_info = {}
        
        try:
            for partition in psutil.disk_partitions():
                drive = partition.device
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    disk_info[drive] = {
                        "total_gb": round(usage.total / (1024**3), 2),
                        "used_gb": round(usage.used / (1024**3), 2),
                        "free_gb": round(usage.free / (1024**3), 2),
                        "percent_used": usage.percent
                    }
                    status = "OK" if usage.percent < 80 else "WARNING"
                    print(f"{status} {drive}: {disk_info[drive]['free_gb']}GB free ({usage.percent}% used)")
                except PermissionError:
                    pass
                    
        except Exception as e:
            print(f"Error checking disk space: {e}")
            disk_info["error"] = str(e)
            
        return disk_info
    
    def check_ram_usage(self) -> Dict[str, Any]:
        """Check RAM and swap memory usage"""
        print("\nChecking RAM usage...")
        
        try:
            ram = psutil.virtual_memory()
            ram_info = {
                "total_gb": round(ram.total / (1024**3), 2),
                "used_gb": round(ram.used / (1024**3), 2),
                "available_gb": round(ram.available / (1024**3), 2),
                "percent_used": ram.percent
            }
            
            status = "OK" if ram.percent < 80 else "WARNING"
            print(f"{status} RAM: {ram_info['available_gb']}GB available ({ram.percent}% used)")
            
            swap = psutil.swap_memory()
            ram_info["swap_gb"] = round(swap.total / (1024**3), 2)
            ram_info["swap_used_gb"] = round(swap.used / (1024**3), 2)
            ram_info["swap_percent"] = swap.percent
            
            return ram_info
            
        except Exception as e:
            print(f"Error checking RAM: {e}")
            return {"error": str(e)}
    
    def check_network_connectivity(self) -> Dict[str, Any]:
        """Test network connectivity (gateway, DNS, internet)"""
        print("\nChecking network connectivity...")
        network_info = {}
        
        try:
            gateway = self._get_default_gateway()
            if gateway:
                result = self._ping_host(gateway)
                network_info["gateway"] = {
                    "address": gateway,
                    "reachable": result,
                    "status": "Reachable" if result else "Unreachable"
                }
                print(f"Gateway {network_info['gateway']['status']}: {gateway}")
            else:
                network_info["gateway"] = {"address": "Unknown", "reachable": False}
                print("Warning: Default gateway not found")
        except Exception as e:
            print(f"Error checking gateway: {e}")
            network_info["gateway"] = {"error": str(e)}
        
        try:
            result = self._ping_host("8.8.8.8")
            network_info["dns"] = {
                "address": "8.8.8.8 (Google DNS)",
                "reachable": result,
                "status": "Reachable" if result else "Unreachable"
            }
            print(f"DNS {network_info['dns']['status']}: Google")
        except Exception as e:
            print(f"Error checking DNS: {e}")
            network_info["dns"] = {"error": str(e)}
        
        try:
            socket.gethostbyname("www.google.com")
            network_info["internet"] = {
                "status": "Internet connected",
                "reachable": True
            }
            print("Internet: Connected")
        except socket.gaierror:
            network_info["internet"] = {
                "status": "No internet connection",
                "reachable": False
            }
            print("Internet: No connection")
        except Exception as e:
            print(f"Error: {e}")
            network_info["internet"] = {"error": str(e)}
        
        return network_info
    
    def check_running_processes(self, top_n: int = 10) -> Dict[str, Any]:
        """List top processes sorted by CPU and memory usage"""
        print(f"\nChecking top {top_n} processes by CPU and RAM...")
        processes_info = {}
        
        try:
            cpu_processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    cpu_processes.append(proc.info)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            cpu_processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
            processes_info["cpu_heavy"] = cpu_processes[:top_n]
            
            print(f"\nTop {top_n} processes (CPU):")
            for p in processes_info["cpu_heavy"]:
                print(f"  * {p['name']}: {p['cpu_percent']}% CPU, {p['memory_percent']:.2f}% RAM")
            
            ram_processes = []
            for proc in psutil.process_iter(['pid', 'name', 'memory_percent', 'memory_info']):
                try:
                    info = proc.info
                    info['memory_mb'] = info['memory_info'].rss / (1024**2)
                    ram_processes.append(info)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            ram_processes.sort(key=lambda x: x['memory_percent'], reverse=True)
            processes_info["memory_heavy"] = [{
                'pid': p['pid'],
                'name': p['name'],
                'memory_percent': p['memory_percent'],
                'memory_mb': round(p['memory_mb'], 2)
            } for p in ram_processes[:top_n]]
            
            print(f"\nTop {top_n} processes (RAM):")
            for p in processes_info["memory_heavy"]:
                print(f"  * {p['name']}: {p['memory_percent']:.2f}% RAM ({p['memory_mb']}MB)")
            
        except Exception as e:
            print(f"Error checking processes: {e}")
            processes_info["error"] = str(e)
        
        return processes_info
    
    def cleanup_temp_files(self) -> Dict[str, Any]:
        """Delete temporary files and track deleted vs locked files"""
        print("\nCleaning temporary files...")
        cleanup_info = {
            "deleted_files": 0,
            "deleted_size_mb": 0,
            "locked_files": 0,
            "locked_size_mb": 0,
            "total_found": 0,
            "total_found_size_mb": 0,
            "errors": []
        }
        
        temp_paths = [
            os.path.expandvars(r"%TEMP%"),
            os.path.expandvars(r"%WINDIR%\Temp"),
            os.path.expandvars(r"%LOCALAPPDATA%\Temp"),
        ]
        
        for temp_path in temp_paths:
            if not os.path.exists(temp_path):
                continue
                
            try:
                for root, dirs, files in os.walk(temp_path, topdown=False):
                    for file in files:
                        file_path = os.path.join(root, file)
                        try:
                            file_size = os.path.getsize(file_path)
                            cleanup_info["total_found"] += 1
                            cleanup_info["total_found_size_mb"] += file_size / (1024**2)
                            
                            try:
                                os.remove(file_path)
                                cleanup_info["deleted_files"] += 1
                                cleanup_info["deleted_size_mb"] += file_size / (1024**2)
                            except PermissionError:
                                cleanup_info["locked_files"] += 1
                                cleanup_info["locked_size_mb"] += file_size / (1024**2)
                                
                        except Exception as e:
                            cleanup_info["errors"].append(str(e))
                    
                    for dir_name in dirs:
                        dir_path = os.path.join(root, dir_name)
                        try:
                            os.rmdir(dir_path)
                        except (PermissionError, OSError):
                            pass
                            
            except Exception as e:
                cleanup_info["errors"].append(f"{temp_path}: {str(e)}")
        
        cleanup_info["deleted_size_mb"] = round(cleanup_info["deleted_size_mb"], 2)
        cleanup_info["locked_size_mb"] = round(cleanup_info["locked_size_mb"], 2)
        cleanup_info["total_found_size_mb"] = round(cleanup_info["total_found_size_mb"], 2)
        
        print(f"Deleted: {cleanup_info['deleted_files']} files ({cleanup_info['deleted_size_mb']}MB)")
        
        if cleanup_info["locked_files"] > 0:
            print(f"Locked (in use): {cleanup_info['locked_files']} files ({cleanup_info['locked_size_mb']}MB)")
            print(f"   Run as Administrator to delete these")
        
        print(f"Total found: {cleanup_info['total_found']} files ({cleanup_info['total_found_size_mb']}MB)")
        
        if cleanup_info["errors"]:
            print(f"Errors: {len(cleanup_info['errors'])}")
        
        return cleanup_info
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get system metadata and uptime information"""
        print("\nGathering system information...")
        
        system_info = {
            "timestamp": self.timestamp,
            "computer_name": socket.gethostname(),
            "os": f"{platform.system()} {platform.release()}",
            "os_version": platform.version(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
            "uptime_days": round(datetime.now().timestamp() - psutil.boot_time(), 2) / 86400
        }
        
        print(f"Computer: {system_info['computer_name']}")
        print(f"OS: {system_info['os']}")
        print(f"Uptime: {round(system_info['uptime_days'])} days")
        
        return system_info
    
    def generate_report(self, full_check: bool = True) -> Dict[str, Any]:
        """Generate full health check report"""
        print("\n" + "="*60)
        print("IT HEALTH CHECK & AUTOMATION SCRIPT")
        print("="*60)
        
        report = {}
        
        report["system"] = self.get_system_info()
        
        if full_check:
            report["disk_space"] = self.check_disk_space()
            report["ram_usage"] = self.check_ram_usage()
            report["network"] = self.check_network_connectivity()
            report["processes"] = self.check_running_processes()
            report["cleanup"] = self.cleanup_temp_files()
        
        self._print_summary(report)
        
        return report
    
    def save_report_txt(self, report: Dict[str, Any]) -> str:
        """Save report as human-readable text file"""
        filename = os.path.join(
            self.report_dir,
            f"IT_HealthCheck_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("="*70 + "\n")
                f.write("IT HEALTH CHECK & AUTOMATION SCRIPT - REPORT\n")
                f.write("="*70 + "\n\n")
                
                f.write(f"Timestamp: {report['system']['timestamp']}\n")
                f.write(f"Computer: {report['system']['computer_name']}\n")
                f.write(f"Operating System: {report['system']['os']}\n")
                f.write(f"Uptime: {report['system']['uptime_days']:.2f} days\n\n")
                
                if "disk_space" in report and isinstance(report["disk_space"], dict):
                    has_error = "error" in report["disk_space"]
                    if not has_error:
                        f.write("-"*70 + "\n")
                        f.write("DISK SPACE\n")
                        f.write("-"*70 + "\n")
                        for drive, info in report["disk_space"].items():
                            if isinstance(info, dict) and "total_gb" in info:
                                f.write(f"{drive}:\n")
                                f.write(f"  Total: {info['total_gb']}GB\n")
                                f.write(f"  Used: {info['used_gb']}GB ({info['percent_used']}%)\n")
                                f.write(f"  Free: {info['free_gb']}GB\n\n")
                
                if "ram_usage" in report and isinstance(report["ram_usage"], dict):
                    if "error" not in report["ram_usage"]:
                        f.write("-"*70 + "\n")
                        f.write("RAM USAGE\n")
                        f.write("-"*70 + "\n")
                        ram = report["ram_usage"]
                        f.write(f"Total: {ram['total_gb']}GB\n")
                        f.write(f"Used: {ram['used_gb']}GB ({ram['percent_used']}%)\n")
                        f.write(f"Available: {ram['available_gb']}GB\n")
                        f.write(f"Swap: {ram['swap_gb']}GB ({ram['swap_percent']}% used)\n\n")
                
                if "network" in report and isinstance(report["network"], dict):
                    f.write("-"*70 + "\n")
                    f.write("NETWORK CONNECTIVITY\n")
                    f.write("-"*70 + "\n")
                    net = report["network"]
                    if "gateway" in net and isinstance(net["gateway"], dict) and "address" in net["gateway"]:
                        f.write(f"Gateway: {net['gateway']['address']} - {net['gateway'].get('status', 'Unknown')}\n")
                    if "dns" in net and isinstance(net["dns"], dict) and "address" in net["dns"]:
                        f.write(f"DNS: {net['dns']['address']} - {net['dns'].get('status', 'Unknown')}\n")
                    if "internet" in net and isinstance(net["internet"], dict):
                        f.write(f"Internet: {net['internet'].get('status', 'Unknown')}\n")
                    f.write("\n")
                
                if "processes" in report and isinstance(report["processes"], dict):
                    if "error" not in report["processes"]:
                        f.write("-"*70 + "\n")
                        f.write("PROCESSES\n")
                        f.write("-"*70 + "\n")
                        
                        processes = report["processes"]
                        if "cpu_heavy" in processes:
                            f.write("\nTop 10 by CPU:\n")
                            for p in processes["cpu_heavy"]:
                                f.write(f"  {p['name']}: {p['cpu_percent']}% CPU, {p['memory_percent']:.2f}% RAM\n")
                        
                        if "memory_heavy" in processes:
                            f.write("\nTop 10 by RAM:\n")
                            for p in processes["memory_heavy"]:
                                f.write(f"  {p['name']}: {p['memory_percent']:.2f}% RAM ({p['memory_mb']}MB)\n")
                        f.write("\n")
                
                if "cleanup" in report:
                    f.write("-"*70 + "\n")
                    f.write("TEMPORARY FILES CLEANUP\n")
                    f.write("-"*70 + "\n")
                    cleanup = report["cleanup"]
                    f.write(f"Deleted files: {cleanup['deleted_files']}\n")
                    f.write(f"Space freed: {cleanup['deleted_size_mb']}MB\n")
                    
                    if cleanup.get("total_found", 0) > 0:
                        f.write(f"\nTotal found: {cleanup['total_found']} files\n")
                        f.write(f"Total size: {cleanup.get('total_found_size_mb', 0)}MB\n")
                    
                    if cleanup.get("locked_files", 0) > 0:
                        f.write(f"\nLocked files (in use): {cleanup['locked_files']}\n")
                        f.write(f"Size of locked files: {cleanup.get('locked_size_mb', 0)}MB\n")
                        f.write(f"To delete: Run as Administrator\n")
                    
                    if cleanup.get("errors"):
                        f.write(f"\nErrors: {len(cleanup['errors'])}\n")
                    f.write("\n")
                
                f.write("="*70 + "\n")
                f.write("End of report\n")
                f.write("="*70 + "\n")
            
            print(f"\nTXT report saved: {filename}")
            return filename
            
        except Exception as e:
            print(f"Error saving TXT report: {e}")
            return None
    
    def save_report_json(self, report: Dict[str, Any]) -> str:
        """Save report as machine-readable JSON"""
        filename = os.path.join(
            self.report_dir,
            f"IT_HealthCheck_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
            
            print(f"JSON report saved: {filename}")
            return filename
            
        except Exception as e:
            print(f"Error saving JSON report: {e}")
            return None
    
    def _get_default_gateway(self) -> str:
        """Extract default gateway address from ipconfig output"""
        try:
            if platform.system() == "Windows":
                # Hide cmd window on Windows
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
                
                result = subprocess.run(
                    ["ipconfig"],
                    capture_output=True,
                    text=True,
                    timeout=5,
                    encoding="utf-8",
                    errors="ignore",
                    startupinfo=startupinfo
                )
                
                for line in result.stdout.split('\n'):
                    if "Default Gateway" in line:
                        parts = line.split(':')
                        if len(parts) > 1:
                            return parts[1].strip().split()[0]
            
            return None
        except Exception:
            return None
    
    def _ping_host(self, host: str, timeout: int = 2) -> bool:
        """Send ICMP ping to check if host is reachable"""
        try:
            # Hide cmd window on Windows
            startupinfo = None
            if platform.system() == "Windows":
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
            
            if platform.system() == "Windows":
                result = subprocess.run(
                    ["ping", "-n", "1", "-w", str(timeout*1000), host],
                    capture_output=True,
                    timeout=timeout + 1,
                    encoding="utf-8",
                    errors="ignore",
                    startupinfo=startupinfo
                )
            else:
                result = subprocess.run(
                    ["ping", "-c", "1", "-W", str(timeout*1000), host],
                    capture_output=True,
                    timeout=timeout + 1,
                    encoding="utf-8",
                    errors="ignore",
                    startupinfo=startupinfo
                )
            
            return result.returncode == 0
        except Exception:
            return False
    
    def _print_summary(self, report: Dict[str, Any]):
        """Print summary of identified issues at the end"""
        print("\n" + "="*60)
        print("SUMMARY")
        print("="*60)
        
        issues = []
        
        if "disk_space" in report and isinstance(report["disk_space"], dict):
            for drive, info in report["disk_space"].items():
                if isinstance(info, dict) and "percent_used" in info and drive != "error":
                    if info["percent_used"] > 90:
                        issues.append(f"CRITICAL: {drive}: Almost full ({info['percent_used']}%)")
                    elif info["percent_used"] > 80:
                        issues.append(f"WARNING: {drive}: Low space ({info['percent_used']}%)")
        
        if "ram_usage" in report and isinstance(report["ram_usage"], dict):
            ram = report["ram_usage"]
            if "percent_used" in ram:
                if ram["percent_used"] > 90:
                    issues.append(f"CRITICAL: RAM almost full ({ram['percent_used']}%)")
                elif ram["percent_used"] > 80:
                    issues.append(f"WARNING: Low available RAM ({ram['percent_used']}%)")
        
        if "network" in report:
            net = report["network"]
            if isinstance(net.get("internet"), dict) and not net["internet"].get("reachable", False):
                issues.append("CRITICAL: No internet connection")
        
        if issues:
            print("\nIssues found:")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print("\nComputer is in good condition!")
        
        print("\n" + "="*60)


def main():
    """Main entry point"""
    try:
        checker = ITHealthCheck()
        report = checker.generate_report(full_check=True)
        
        checker.save_report_txt(report)
        checker.save_report_json(report)
        
        print("\n" + "="*60)
        print("Check completed successfully!")
        print(f"Reports saved to: {checker.report_dir}")
        print("="*60)
        
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
