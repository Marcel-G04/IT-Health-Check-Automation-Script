# IT Health Check Advanced Configuration & CLI Parameters
# Copyright (c) 2026 Marcel Górski
# Licensed under the MIT License - see LICENSE file for details
"""
IT Health Check Advanced Configuration & CLI Parameters
Advanced command-line interface for IT health diagnostics
"""

import argparse
import sys
import os
from health_check import ITHealthCheck


def run_cli():
    """Command-line interface"""
    
    parser = argparse.ArgumentParser(
        description="IT Health Check & Automation Script",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Usage examples:
  
  # Standard full check
  python advanced_cli.py

  # Network check only
  python advanced_cli.py --skip-disk --skip-ram --skip-processes

  # Skip temp cleanup
  python advanced_cli.py --no-cleanup
  
  # JSON reports only
  python advanced_cli.py --format json
  
  # Text reports only
  python advanced_cli.py --format txt
  
  # Both JSON and TXT
  python advanced_cli.py --format all
  
  # No report files
  python advanced_cli.py --format none
  
  # Custom report directory
  python advanced_cli.py --report-dir C:\\Reports\\
  
  # Quiet mode
  python advanced_cli.py --quiet
  
  # Top 20 processes only
  python advanced_cli.py --skip-disk --skip-ram --skip-network --processes 20
        """
    )
    
    # Check options
    parser.add_argument('--skip-disk', action='store_true',
                       help='Skip disk space check')
    parser.add_argument('--skip-ram', action='store_true',
                       help='Skip RAM usage check')
    parser.add_argument('--skip-network', action='store_true',
                       help='Skip network connectivity check')
    parser.add_argument('--skip-processes', action='store_true',
                       help='Skip process monitoring check')
    parser.add_argument('--no-cleanup', action='store_true',
                       help='Skip temp file cleanup')
    
    parser.add_argument('--processes', type=int, default=10,
                       help='Number of processes to display (default: 10)')
    
    # Report options
    parser.add_argument('--format', choices=['txt', 'json', 'all', 'none'],
                       default='all',
                       help='Report format (default: all)')
    
    parser.add_argument('--report-dir',
                       help='Directory to save reports')
    
    # Display options
    parser.add_argument('--quiet', action='store_true',
                       help='Quiet mode (no colors)')
    
    parser.add_argument('--version', action='version',
                       version='IT Health Check v1.0')
    
    args = parser.parse_args()
    
    # Create checker instance
    checker = ITHealthCheck(report_dir=args.report_dir)
    
    # Prepare report
    report = {}
    
    # System info (always included)
    report["system"] = checker.get_system_info()
    
    # Checks
    if not args.skip_disk:
        report["disk_space"] = checker.check_disk_space()
    
    if not args.skip_ram:
        report["ram_usage"] = checker.check_ram_usage()
    
    if not args.skip_network:
        report["network"] = checker.check_network_connectivity()
    
    if not args.skip_processes:
        report["processes"] = checker.check_running_processes(top_n=args.processes)
    
    # Cleanup (if not skipped)
    if not args.no_cleanup and not args.skip_processes:
        report["cleanup"] = checker.cleanup_temp_files()
    
    print("\n" + "="*60)
    print("Check completed successfully")
    print("="*60)
    
    # Save reports
    if args.format != 'none':
        if args.format in ['txt', 'all']:
            checker.save_report_txt(report)
        
        if args.format in ['json', 'all']:
            checker.save_report_json(report)
    
        print(f"\nReports saved to: {checker.report_dir}")
    else:
        print("\nNo reports saved (all formats disabled)")


if __name__ == "__main__":
    try:
        run_cli()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)
