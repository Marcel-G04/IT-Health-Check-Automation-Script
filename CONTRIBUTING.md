# Contributing to IT Health Check & Automation Script

Thank you for considering contributing to this project! Here are some guidelines to help you get started.

## How to Contribute

### Reporting Bugs

If you find a bug, please open an issue with:
- Clear description of the problem
- Steps to reproduce
- Expected behavior
- Actual behavior
- Your environment (Windows version, Python version, etc.)
- Relevant error messages or logs

### Suggesting Features

Have an idea for a new feature? Open an issue describing:
- What the feature would do
- Why it would be useful
- Any alternative approaches you've considered

### Submitting Changes

1. **Fork the repository**
2. **Create a branch** for your feature or bugfix:
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes** following the code style
4. **Test your changes**:
   ```bash
   python health_check.py
   python gui_launcher.py
   ```
5. **Commit with a clear message**:
   ```bash
   git commit -m "Add feature: clear description"
   ```
6. **Push to your fork** and **create a Pull Request**

## Code Style Guidelines

- Use Python 3.6+ syntax
- Follow PEP 8 conventions
- Add docstrings to functions and classes
- Keep functions focused and modular
- Include error handling where appropriate
- Use type hints where applicable

## Testing

Before submitting a PR:
- Test on Windows 7+ (primary target)
- Verify all existing features still work
- Check for encoding issues with UTF-8
- Run syntax check: `python -m py_compile *.py`

## Development Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Run the script
python health_check.py

# Run GUI launcher
python gui_launcher.py

# Run with advanced options
python advanced_cli.py --help
```

## Commit Guidelines

- Use descriptive commit messages
- Reference issues when applicable: "Fixes #123"
- Keep commits focused on a single change
- Update CHANGELOG.md with your changes

## Questions?

Feel free to open an issue for questions or discussions about the project.

## Code of Conduct

- Be respectful to all contributors
- Welcome to diverse perspectives
- Focus on constructive feedback
- No harassment or discrimination

---

**Thank you for your contributions!** 🚀
