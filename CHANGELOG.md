# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-04-16

### Added
- Initial release of IT Health Check & Automation Script
- Disk space monitoring for all partitions
- RAM and SWAP memory analysis
- Network connectivity testing (Gateway, DNS, Internet)
- Running processes analysis (Top 10 by CPU and RAM)
- Automatic temporary files cleanup
- Report generation in both TXT and JSON formats
- GUI launcher with Tkinter interface
- Advanced CLI with parameter control
- Batch and PowerShell runner scripts
- Automatic Python package installation
- UTF-8 encoding support across all interfaces

### Features
- System information gathering (Computer name, OS, Uptime)
- Health status indicators (OK/WARNING based on thresholds)
- Multi-format report export
- Real-time console output
- Cross-platform Python code structure
- Safe temporary file deletion with permission handling
- Detailed error reporting
- Locked file detection and reporting

### Fixed
- Unicode decode errors in network connectivity tests
- Temporary file reporting precision
- GUI subprocess output handling
- Apostrophe syntax parsing in docstrings
- Console window appearance on batch execution

### Documentation
- Comprehensive README.md with usage instructions
- MIT License for open source distribution
- .gitignore for repository management
- Requirements.txt with pinned dependencies (psutil==5.9.5)

## Before 1.0.0

### Development History
- Console-based health check functionality
- GUI interface development
- Report generation implementation
- CLI parameter support
- Code internationalization (English translation)
- Copyright and legal protection
