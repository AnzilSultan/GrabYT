# Contributing to GrabYT

Thank you for your interest in contributing to GrabYT!

## How to Contribute

### Reporting Bugs
- Check if the bug has already been reported in Issues
- Include OS version, Python version, and steps to reproduce
- Attach relevant log files from `~/.grabyt/grabyt.log`

### Feature Requests
- Open an issue with the "enhancement" label
- Describe the feature and its use case clearly

### Pull Requests
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Test thoroughly
5. Commit with clear messages (`git commit -m 'Add amazing feature'`)
6. Push to your branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## Development Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/GrabYT.git
cd GrabYT

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

## Code Style
- Follow PEP 8 guidelines
- Use type hints where appropriate
- Keep functions focused and documented
- Maintain existing code structure

## Building
```bash
# Install PyInstaller
pip install pyinstaller

# Build executable
pyinstaller grabyt.spec
```

## License
By contributing, you agree that your contributions will be licensed under the MIT License.
