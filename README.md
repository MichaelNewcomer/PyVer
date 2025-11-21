<div align="center">

# PyVer

![Python](https://img.shields.io/badge/python-3.7.0+-blue?style=for-the-badge&logo=python.svg)
[![License](https://img.shields.io/badge/License-MIT-red?style=for-the-badge)](LICENSE)
![Platform](https://img.shields.io/badge/Platform-Windows-lightblue?style=for-the-badge)
![Version](https://img.shields.io/badge/version-1.0.0-lightyellow?style=for-the-badge&.svg)
![Status](https://img.shields.io/badge/development%20status-STABLE-lightgreen?style=for-the-badge&.svg)

*A lightweight Python version manager for Windows*

[Features](#-features) • [Installation](#-installation) • [Usage](#-usage) • [Examples](#-examples)

</div>

---

## 📖 Overview

**PyVer** is a simple yet powerful Python version manager designed specifically for Windows. It helps you discover, manage, and switch between multiple Python installations on your system with ease. Whether you're a developer working on multiple projects requiring different Python versions or just want better control over your Python environment, PyVer makes it effortless.

Unlike complex version managers that require manual compilation or third-party dependencies, PyVer is a single Python script that works out of the box on any Windows system with Python installed.

## ✨ Features

- 🔍 **Auto-Discovery**: Automatically finds all Python installations on your system
- ⚡ **Fast Caching**: Cache discovered versions for instant loading (configurable TTL)
- 🎯 **Easy Switching**: Interactive arrow-key UI to select and set default Python version
- 🛠️ **Shim System**: Creates lightweight batch file shims for seamless version switching
- 🎨 **Color Output**: Beautiful colored terminal output (can be toggled)
- ⚙️ **Highly Configurable**: JSON-based configuration with GUI editor
- 📁 **Custom Search Paths**: Add your own directories to search for Python installations
- 🚀 **Zero Dependencies**: Pure Python with stdlib only - no external packages required
- 💾 **Persistent Settings**: Remembers your preferences and default version
- 🖥️ **Native Windows**: Designed specifically for Windows with proper PATH integration

## 🚀 Installation

### Prerequisites

- **Windows 7 or later** (Windows 10/11 recommended)
- **Python 3.7+** already installed and accessible via `python` or `py` command
- **PowerShell 5.1+** (for `install.ps1`) or **cmd.exe** (for `install.bat`)

### Quick Install

1. **Download PyVer**
   ```powershell
   # Clone the repository
   git clone https://github.com/MichaelNewcomer/PyVer.git
   cd PyVer
   ```

2. **Run the installer** (choose one):
   
   **Option A: Batch Installer (recommended for most users)**
   ```cmd
   .\install.bat
   ```
   
   **Option B: PowerShell Installer**

   Just run `install.ps1` with **PowerShell**

3. **Follow the prompts**
   - The installer will create `%USERPROFILE%\.PyVer\shims` folder
   - It will generate `pyver.bat` shim
   - It will create an initial `config.json` with default settings
   - You'll be asked if you want to add the shims folder to your PATH

4. **Open a new terminal** and verify:
   ```powershell
   pyver --about
   ```

### Verify Installation

After installation, run:
```powershell
pyver --about
```

You should see the PyVer banner and version information. If not, ensure `%USERPROFILE%\.PyVer\shims` is in your PATH.

### Installation Notes

- **Pre-built Releases**: Check the [releases page](https://github.com/MichaelNewcomer/PyVer/releases) for the latest stable versions
- **Updates**: Simply pull the latest changes from the repository and re-run the installer
- **Uninstall**: 
  1. Remove `%USERPROFILE%\.PyVer` folder
  2. Remove `%USERPROFILE%\.PyVer\shims` from your PATH environment variable
  3. Delete the PyVer repository folder

## 📚 Usage

### Basic Commands

```powershell
# Show current Python version
pyver

# List all installed Python versions
pyver --all
pyver -a

# Interactively switch default Python version
pyver --switch
pyver -w

# Show all versions with verbose progress
pyver --all --verbose
pyver -a -v

# Save discovered versions to cache
pyver --all --save
pyver -a -s
```

### Configuration Management

```powershell
# Show config file location
pyver --config-path
pyver -p

# Open GUI configuration editor
pyver --edit-config-ui
pyver -e

# Enable/disable caching
pyver --use-cache      # Enable
pyver --no-cache       # Disable

# Set cache time-to-live (in seconds)
pyver --cache-ttl 3600
pyver -t 3600

# Toggle color output
pyver --use-color
pyver -o

# Clear cached versions
pyver --clear-cache
pyver -c
```

### Custom Search Paths

```powershell
# Add a custom directory to search for Python installations
pyver --add-dir "C:\Python\Custom"
pyver -d "C:\Python\Custom"

# Add directory via GUI dialog
pyver --add-dir-ui

# Remove a directory from search paths
pyver --remove-dir "C:\Python\Custom"
pyver -r "C:\Python\Custom"

# Remove directory via GUI dialog
pyver --remove-dir-ui

# List configured extra search directories
pyver --list-extra
pyver -l
```

### Setting Default Version

```powershell
# Set default version directly (without interactive UI)
pyver --set-default 3.11.5

# Set default interactively with arrow keys
pyver --switch
```

### Help and Information

```powershell
# Show help message with all options
pyver --help
pyver -h

# Show about information and version
pyver --about
pyver -i
```

## 💡 Examples

### Example 1: First-Time Setup

```powershell
# Run PyVer to see current Python version
PS C:\> pyver
Current Python version: 3.12.0

# Discover all installed Python versions and save to cache
PS C:\> pyver --all --save
All installed Python versions:
  Python 3.8.10 - C:\Python38\python.exe
  Python 3.9.13 - C:\Users\user\AppData\Local\Programs\Python\Python39\python.exe
  Python 3.11.5 - C:\Users\user\AppData\Local\Programs\Python\Python311\python.exe
  Python 3.12.0 - C:\Users\user\AppData\Local\Programs\Python\Python312\python.exe (current)
Saved version list to cache.

# Switch to Python 3.11.5
PS C:\> pyver --switch
# Use arrow keys to select Python 3.11.5, press Enter
Set default Python version to 3.11.5
Add this directory early in PATH to use it:
C:\Users\user\.PyVer\shims
```

### Example 2: Managing Custom Python Installations

```powershell
# You have Python installed in a custom location
PS C:\> pyver --add-dir "D:\DevTools\Python\3.10.8"
Added directory: D:\DevTools\Python\3.10.8

# Rescan with the new search path
PS C:\> pyver --all --verbose
Searching... [1 / 25]
  Python 3.10.8 - D:\DevTools\Python\3.10.8\python.exe
Searching... [2 / 25]
  ...
```

### Example 3: Working with Cache

```powershell
# First run - scans all directories (slow)
PS C:\> pyver --all
# Takes a few seconds...

# Save to cache
PS C:\> pyver --all --save
Saved version list to cache.

# Next run - uses cache (instant)
PS C:\> pyver --all
All installed Python versions:
  Python 3.9.13 - ...
  Python 3.11.5 - ...
# Returns instantly!

# Force a fresh scan (ignores cache)
PS C:\> pyver --all --verbose
# Scans again with progress display

# Clear cache when you install new Python versions
PS C:\> pyver --clear-cache
Cache cleared.
```

### Example 4: GUI Configuration

```powershell
# Open the configuration editor GUI
PS C:\> pyver --edit-config-ui
```

This opens a graphical window where you can:
- Toggle cache on/off
- Toggle color output
- Set cache TTL
- Add/remove/reorder custom search directories
- Clear the cache

### Example 5: Switching Between Projects

```powershell
# Project A requires Python 3.9
PS C:\ProjectA> pyver --set-default 3.9.13
Default Python version set to 3.9.13

PS C:\ProjectA> python --version
Python 3.9.13

# Project B requires Python 3.11
PS C:\ProjectB> pyver --set-default 3.11.5
Default Python version set to 3.11.5

PS C:\ProjectB> python --version
Python 3.11.5
```

## 🔧 Configuration

PyVer stores its configuration in `%USERPROFILE%\.PyVer\config.json`. Here's the structure:

```json
{
  "extra_search_paths": [
    "D:\\CustomPython",
    "C:\\Dev\\Python38"
  ],
  "cached_versions": [
    {
      "version": "3.11.5",
      "path": "C:\\Python311\\python.exe"
    }
  ],
  "cache_timestamp": 1700000000,
  "default_version": {
    "version": "3.11.5",
    "path": "C:\\Python311\\python.exe"
  },
  "settings": {
    "use_cache": true,
    "cache_ttl_seconds": 86400,
    "use_color": true
  }
}
```

### Configuration Options

- **`extra_search_paths`**: Additional directories to search for Python installations
- **`cached_versions`**: Cached list of discovered Python versions
- **`cache_timestamp`**: Unix timestamp of when cache was last updated
- **`default_version`**: The default Python version set by `--switch` or `--set-default`
- **`settings.use_cache`**: Enable/disable caching system
- **`settings.cache_ttl_seconds`**: How long cache is valid (default: 86400 = 1 day)
- **`settings.use_color`**: Enable/disable colored terminal output

## 🛠️ How It Works

1. **Discovery**: PyVer searches common Windows locations for Python installations:
   - `%USERPROFILE%\AppData\Local\Programs\Python`
   - `C:\Python*`
   - `C:\Program Files\Python*`
   - `C:\Program Files (x86)\Python*`
   - All directories in your PATH
   - Custom directories you've added

2. **Version Detection**: For each `python.exe` found, PyVer runs `python --version` to get the exact version

3. **Caching**: Results are cached in `config.json` with a timestamp for fast subsequent lookups

4. **Shims**: When you set a default version, PyVer creates `python.bat` and `python3.bat` in `%USERPROFILE%\.PyVer\shims` that point to your chosen Python

5. **PATH Integration**: Add the shims folder early in your PATH so they take precedence over other Python installations

## ⚠️ Troubleshooting

### PyVer command not found
- Ensure `%USERPROFILE%\.PyVer\shims` is in your PATH
- Open a new terminal window for PATH changes to take effect
- Try running from the PyVer directory: `python PyVer.py --about`

### No Python versions found
- Run with `--verbose` to see search progress: `pyver --all --verbose`
- Add custom search directories: `pyver --add-dir "C:\Your\Python\Path"`
- Ensure Python is actually installed and `python.exe` exists

### Switching doesn't work
- Verify shims folder is **early** in PATH (before other Python paths)
- Check that `python.bat` exists in `%USERPROFILE%\.PyVer\shims`
- Open a new terminal after switching versions

### Cache is stale
- Clear cache: `pyver --clear-cache`
- Rescan: `pyver --all --save`
- Adjust TTL: `pyver --cache-ttl 3600` (1 hour)

## 👨‍💻 Author

**Michael Newcomer**
- GitHub: [@MichaelNewcomer](https://github.com/MichaelNewcomer)
- Repository: [PyVer](https://github.com/MichaelNewcomer/PyVer)
- Portfolio: [michaelnewcomer.dev](https://michaelnewcomer.dev)

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs by opening an issue
- Suggest new features
- Submit pull requests
- Improve documentation

## 📦 Release History

### v1.0.0 (2025-11-21)
- Initial stable release
- Auto-discovery of Python installations
- Interactive version switching
- Caching system with configurable TTL
- GUI configuration editor
- Custom search paths
- Color output support
- Comprehensive CLI with short-form arguments
- Batch and PowerShell installers

---

<div align="center">
Made with ❤️ for the Windows Python community
</div>



## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔗 Links

- [GitHub Repository](https://github.com/MichaelNewcomer/PyVer)
- [Latest Releases](https://github.com/MichaelNewcomer/PyVer/releases)
- [Report Issues](https://github.com/MichaelNewcomer/PyVer/issues)

---

<div align="center">

*Star ⭐ this repository if you find my tool helpful!*

</div>