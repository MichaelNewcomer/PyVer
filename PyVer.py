# Copyright 2025 Michael Newcomer
# Licensed under the MIT License

import argparse
import os
import subprocess
import sys
import json
import time
import msvcrt

# Pyver: A Python version manager for Windows

DEFAULT_CONFIG = {
    'extra_search_paths': [],
    'cached_versions': [],
    'cache_timestamp': None,
    'default_version': None,
    'settings': {
        'use_cache': True,
        'cache_ttl_seconds': 86400,  # 1 day
        'use_color': True
    }
}

def about():
    print(
    r"""
.-----------------------------.
|  _____    __      __        |
| |  __ \   \ \    / /        |
| | |__) |   \ \  / /__ _ __  |
| |  ___/ | | \ \/ / _ \ '__| |
| | |   | |_| |\  /  __/ |    |
| |_|    \__, | \/ \___|_|    |
|         __/ |               |
|        |___/                |
'-----------------------------'
    """
    )
    print("Author: Michael Newcomer")
    print("Github: https://github.com/MichaelNewcomer/PyVer")
    print("Version: 1.0.0")
    print("You can check for updates at the GitHub repository.")
    print("// Copyright 2025 Michael Newcomer\n// Licensed under the MIT License")
    return

def get_current_python_version():
    """
    Get the currently selected Python version in PATH.
    
    Returns:
        str: Python version string (e.g., "3.9.7") or None if unable to determine
    """
    try:
        # Run python --version command
        result = subprocess.run(['python', '--version'], 
                                capture_output=True, 
                                text=True, 
                                check=True)
        
        # Parse version from output (format: "Python X.Y.Z")
        version_output = result.stdout.strip()
        if version_output.startswith('Python '):
            return version_output.split(' ')[1]
        else:
            return None
            
    except (subprocess.CalledProcessError, FileNotFoundError, IndexError):
        # Try with python3 if python command fails
        try:
            result = subprocess.run(['python3', '--version'], 
                                    capture_output=True, 
                                    text=True, 
                                    check=True)
            
            version_output = result.stdout.strip()
            if version_output.startswith('Python '):
                return version_output.split(' ')[1]
            else:
                return None
                
        except (subprocess.CalledProcessError, FileNotFoundError, IndexError):
            return None

def _get_config_file():
    """Return path to config file, ensuring directory exists."""
    base = os.path.join(os.path.expanduser('~'), '.pyver')
    try:
        os.makedirs(base, exist_ok=True)
    except OSError:
        pass
    return os.path.join(base, 'config.json')

def _load_config():
    cfg_path = _get_config_file()
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))  # deep copy via JSON
    if os.path.isfile(cfg_path):
        try:
            with open(cfg_path, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
            if isinstance(loaded, dict):
                # merge top-level
                for k, v in DEFAULT_CONFIG.items():
                    if k not in loaded:
                        loaded[k] = v
                    else:
                        # shallow merge for nested dicts
                        if isinstance(v, dict) and isinstance(loaded[k], dict):
                            for sk, sv in v.items():
                                if sk not in loaded[k]:
                                    loaded[k][sk] = sv
                cfg = loaded
        except (OSError, json.JSONDecodeError):
            pass
    return cfg

def _save_config(data):
    # ensure defaults present before save
    for k, v in DEFAULT_CONFIG.items():
        if k not in data:
            data[k] = v
        elif isinstance(v, dict) and isinstance(data[k], dict):
            for sk, sv in v.items():
                if sk not in data[k]:
                    data[k][sk] = sv
    cfg_path = _get_config_file()
    try:
        with open(cfg_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
    except OSError:
        pass

def add_search_directory(directory):
    """Add a directory to extra search paths in config."""
    if not directory:
        print('No directory provided.')
        return
    directory = os.path.abspath(os.path.expanduser(directory))
    if not os.path.isdir(directory):
        print(f'Not a directory: {directory}')
        return
    cfg = _load_config()
    extra = cfg.get('extra_search_paths', [])
    if directory in extra:
        print('Directory already present in config.')
    else:
        extra.append(directory)
        cfg['extra_search_paths'] = extra
        _save_config(cfg)
        print(f'Added directory: {directory}')

def add_search_directory_ui():
    """Open a Windows directory selection dialog to add a directory."""
    try:
        import tkinter as tk
        from tkinter import filedialog
    except ImportError:
        print('tkinter not available.')
        return
    root = tk.Tk()
    root.withdraw()
    selected = filedialog.askdirectory(title='Select Python Install Directory')
    root.destroy()
    if selected:
        add_search_directory(selected)
    else:
        print('No directory selected.')

def remove_search_directory(directory):
    """Remove a directory from extra search paths in config."""
    if not directory:
        print('No directory provided.')
        return
    directory = os.path.abspath(os.path.expanduser(directory))
    cfg = _load_config()
    extra = cfg.get('extra_search_paths', [])
    if directory not in extra:
        print('Directory not found in config.')
        return
    extra = [p for p in extra if p != directory]
    cfg['extra_search_paths'] = extra
    _save_config(cfg)
    print(f'Removed directory: {directory}')

def remove_search_directory_ui():
    """UI flow to pick a directory from current extra paths and remove it."""
    cfg = _load_config()
    extra = cfg.get('extra_search_paths', [])
    if not extra:
        print('No extra directories to remove.')
        return
    try:
        import tkinter as tk
        from tkinter import simpledialog
    except ImportError:
        print('tkinter not available.')
        return
    root = tk.Tk(); root.withdraw()
    # Build a numbered list for user selection
    listing = '\n'.join(f"{i+1}. {p}" for i, p in enumerate(extra))
    prompt = 'Enter number of directory to remove:\n' + listing
    choice = simpledialog.askstring('Remove Directory', prompt)
    root.destroy()
    if not choice:
        print('No selection made.')
        return
    try:
        idx = int(choice) - 1
        if idx < 0 or idx >= len(extra):
            print('Invalid selection index.')
            return
    except ValueError:
        print('Invalid input.')
        return
    remove_search_directory(extra[idx])

def clear_cache():
    cfg = _load_config()
    cfg['cached_versions'] = []
    cfg['cache_timestamp'] = None
    _save_config(cfg)
    print('Cache cleared.')

def set_default_version(version_str):
    versions = get_all_python_versions(use_cache=False)
    chosen = None
    for v in versions:
        if v['version'] == version_str:
            chosen = v; break
    if not chosen:
        print(f'No installed Python with version {version_str}')
        return
    cfg = _load_config()
    cfg['default_version'] = {'version': chosen['version'], 'path': chosen['path']}
    _save_config(cfg)
    print(f"Default Python version set to {chosen['version']}")

def get_all_python_versions(use_cache=True, show_progress=False, cache_only=False):
    """
    Get all installed Python versions on the system (optionally using cache and showing progress).
    Returns list of dicts: { 'version': str, 'path': str }
    """
    cfg = _load_config()
    # New: return only cached values without scanning
    if cache_only:
        cached = cfg.get('cached_versions')
        if isinstance(cached, list) and cached:
            valid = [c for c in cached if isinstance(c, dict) and 'version' in c and 'path' in c]
            if valid:
                unique_cached = {v['version']: v for v in valid}
                return sorted(unique_cached.values(), key=lambda x: x['version'])
        return []

    settings = cfg.get('settings', {})
    effective_use_cache = settings.get('use_cache', True) and use_cache and not show_progress
    ttl = settings.get('cache_ttl_seconds', 86400) or 0
    now = int(time.time())
    if effective_use_cache:
        cached = cfg.get('cached_versions')
        ts = cfg.get('cache_timestamp')
        if ts and ttl > 0 and (now - ts) > ttl:
            cached = None
        if isinstance(cached, list) and cached:
            valid = [c for c in cached if isinstance(c, dict) and 'version' in c and 'path' in c]
            if valid:
                unique_cached = {v['version']: v for v in valid}
                return sorted(unique_cached.values(), key=lambda x: x['version'])

    # Build search directories
    common_paths = [
        os.path.expanduser("~\\AppData\\Local\\Programs\\Python"),
        "C:\\Python*",
        "C:\\Program Files\\Python*",
        "C:\\Program Files (x86)\\Python*",
        os.path.expanduser("~\\AppData\\Local\\Microsoft\\WindowsApps"),
    ]
    extra_paths = cfg.get('extra_search_paths', [])
    common_paths.extend(extra_paths)
    path_dirs = os.environ.get('PATH', '').split(os.pathsep)
    all_search_paths = path_dirs + common_paths

    # Expand wildcards first to know total count
    to_scan = []
    seen_dirs = set()
    import glob
    for p in all_search_paths:
        if '*' in p:
            for ep in glob.glob(p):
                if os.path.isdir(ep) and ep not in seen_dirs:
                    seen_dirs.add(ep); to_scan.append(ep)
        else:
            if os.path.isdir(p) and p not in seen_dirs:
                seen_dirs.add(p); to_scan.append(p)

    total = len(to_scan)
    found_executables = set()
    version_map = {}  # version -> path

    for idx, directory in enumerate(to_scan, start=1):
        _find_python_in_directory(directory, found_executables)
        for exe in list(found_executables):
            if all(exe != vinfo for vinfo in version_map.values()):
                v = _get_version_from_executable(exe)
                if v and v not in version_map:
                    version_map[v] = exe
        if show_progress:
            print(f"Searching... [{idx} / {total}]")
            if version_map:
                for v in sorted(version_map.keys()):
                    print(f"  Python {v} - {version_map[v]}")
            else:
                print("  (no versions found yet)")
            print()
        else:
            # single-line updating progress (no list of versions until done)
            found_count = len(version_map)
            print(f"Searching... [{idx} / {total}] Found: {found_count}", end='\r', flush=True)
    if not show_progress and total:
        print()  # finalize line

    python_versions = [{'version': v, 'path': version_map[v]} for v in sorted(version_map.keys())]
    return python_versions

def _find_python_in_directory(directory, found_executables):
    """Helper function to find Python executables in a directory."""
    try:
        for root, dirs, files in os.walk(directory):
            for file in files:
                if file.lower() in ['python.exe', 'python3.exe']:
                    full_path = os.path.join(root, file)
                    found_executables.add(full_path)
    except (OSError, PermissionError):
        pass

def _get_version_from_executable(exe_path):
    """Helper function to get version from a Python executable."""
    try:
        result = subprocess.run([exe_path, '--version'], 
                                capture_output=True, 
                                text=True, 
                                check=True,
                                timeout=5)
        
        version_output = result.stdout.strip()
        if version_output.startswith('Python '):
            return version_output.split(' ')[1]
        else:
            return None
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        return None    

def select_and_set_python_version(use_cache=True, show_progress=False):
    """Interactive arrow-key UI to select and set default Python version."""
    # Use cache-only when enabled and not showing progress; otherwise scan
    versions = []
    if use_cache and not show_progress:
        versions = get_all_python_versions(use_cache=True, show_progress=False, cache_only=True)
        if not versions:
            print('No cached versions found. Scanning for installed Pythons...')
            versions = get_all_python_versions(use_cache=False, show_progress=show_progress)
    else:
        versions = get_all_python_versions(use_cache=False, show_progress=show_progress)

    if not versions:
        print('No Python versions found.')
        return
    current_version_str = get_current_python_version()
    # Find current by matching version string AND executable path if possible
    current_exec = os.path.abspath(sys.executable)
    cursor = 0
    # Use same color rules as --all
    cfg_view = _load_config()
    settings = cfg_view.get('settings', {})
    color_enabled = settings.get('use_color', True) and sys.stdout.isatty() and 'NO_COLOR' not in os.environ
    GREEN = '\033[32m' if color_enabled else ''
    CYAN  = '\033[36m' if color_enabled else ''
    RESET = '\033[0m'  if color_enabled else ''
    default = (cfg_view.get('default_version') or {})

    def render():
        os.system('cls')
        print('Select Python version (Up/Down, Enter to confirm, q to quit)')
        for i, item in enumerate(versions):
            tag = ''
            line = f"Python {item['version']} - {item['path']}"
            # Mark default (cyan) and/or current (green), merge markers if both
            if default.get('version') == item['version']:
                line = f"{CYAN}{line} (default){RESET}" if color_enabled else f"{line} (default)"
            if item['version'] == current_version_str:
                if '(default)' not in line:
                    line = f"{GREEN}{line} (current){RESET}" if color_enabled else f"{line} (current)"
                else:
                    line = line.replace('(default)', '(default,current)')
            if i == cursor:
                tag = ' <'
            print(line + tag)

    render()
    while True:
        ch = msvcrt.getch()
        if ch in (b'\r', b'\n'):  # Enter
            break
        if ch in (b'q', b'Q'):
            print('Cancelled.')
            return
        if ch == b'\xe0':  # Arrow prefix
            ch2 = msvcrt.getch()
            if ch2 == b'H':  # Up
                cursor = (cursor - 1) % len(versions)
                render()
            elif ch2 == b'P':  # Down
                cursor = (cursor + 1) % len(versions)
                render()
        elif ch == b'k':  # vim-style up
            cursor = (cursor - 1) % len(versions); render()
        elif ch == b'j':  # vim-style down
            cursor = (cursor + 1) % len(versions); render()
    chosen = versions[cursor]
    cfg = _load_config()
    cfg['default_version'] = {'version': chosen['version'], 'path': chosen['path']}
    _save_config(cfg)

    # Create shim batch file so user can add to PATH
    shims_dir = os.path.join(os.path.expanduser('~'), '.pyver', 'shims')
    try:
        os.makedirs(shims_dir, exist_ok=True)
        shim_path = os.path.join(shims_dir, 'python.bat')
        with open(shim_path, 'w', encoding='utf-8') as f:
            f.write(f'@echo off\n"{chosen["path"]}" %*')
        # python3 shim
        shim3_path = os.path.join(shims_dir, 'python3.bat')
        with open(shim3_path, 'w', encoding='utf-8') as f:
            f.write(f'@echo off\n"{chosen["path"]}" %*')
    except OSError:
        print('Warning: could not create shim files.')
    print(f"Set default Python version to {chosen['version']}")
    print('Add this directory early in PATH to use it:')
    print(shims_dir)

def edit_config_ui():
    """Open a GUI to edit PyVer configuration."""
    try:
        import tkinter as tk
        from tkinter import ttk, filedialog, messagebox
    except ImportError:
        print('tkinter not available.')
        return

    cfg = _load_config()
    settings = cfg.get('settings', {}) or {}
    extra = list(cfg.get('extra_search_paths', []))

    root = tk.Tk()
    root.title('PyVer Config Editor')
    root.geometry('700x420')

    # Vars
    use_cache_var = tk.BooleanVar(value=settings.get('use_cache', True))
    use_color_var = tk.BooleanVar(value=settings.get('use_color', True))
    ttl_var = tk.StringVar(value=str(settings.get('cache_ttl_seconds', 86400) or 0))

    # Layout
    pad = {'padx': 8, 'pady': 6}

    settings_frame = ttk.LabelFrame(root, text='Settings')
    settings_frame.pack(fill='x', **pad)

    ttk.Checkbutton(settings_frame, text='Use cache', variable=use_cache_var).grid(row=0, column=0, sticky='w', **pad)
    ttk.Checkbutton(settings_frame, text='Use color output', variable=use_color_var).grid(row=0, column=1, sticky='w', **pad)
    ttk.Label(settings_frame, text='Cache TTL (seconds):').grid(row=1, column=0, sticky='w', **pad)
    ttl_entry = ttk.Entry(settings_frame, textvariable=ttl_var, width=12)
    ttl_entry.grid(row=1, column=1, sticky='w', **pad)

    # Extra paths
    paths_frame = ttk.LabelFrame(root, text='Extra search directories')
    paths_frame.pack(fill='both', expand=True, **pad)

    listbox = tk.Listbox(paths_frame, selectmode=tk.SINGLE)
    listbox.grid(row=0, column=0, rowspan=6, sticky='nsew', padx=(8, 4), pady=8)
    scrollbar = ttk.Scrollbar(paths_frame, orient='vertical', command=listbox.yview)
    scrollbar.grid(row=0, column=1, rowspan=6, sticky='ns', padx=(0, 8), pady=8)
    listbox.config(yscrollcommand=scrollbar.set)

    def refresh_list():
        listbox.delete(0, tk.END)
        for p in extra:
            listbox.insert(tk.END, p)

    def add_dir():
        d = filedialog.askdirectory(title='Select directory to add')
        if d:
            d = os.path.abspath(os.path.expanduser(d))
            if d not in extra:
                extra.append(d)
                refresh_list()
            else:
                messagebox.showinfo('PyVer', 'Directory already in list.')

    def remove_selected():
        sel = listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        del extra[idx]
        refresh_list()

    def move_up():
        sel = listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        if idx > 0:
            extra[idx-1], extra[idx] = extra[idx], extra[idx-1]
            refresh_list()
            listbox.selection_set(idx-1)

    def move_down():
        sel = listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        if idx < len(extra)-1:
            extra[idx+1], extra[idx] = extra[idx], extra[idx+1]
            refresh_list()
            listbox.selection_set(idx+1)

    btns_col = 2
    ttk.Button(paths_frame, text='Add...', command=add_dir).grid(row=0, column=btns_col, sticky='ew', **pad)
    ttk.Button(paths_frame, text='Remove', command=remove_selected).grid(row=1, column=btns_col, sticky='ew', **pad)
    ttk.Button(paths_frame, text='Move Up', command=move_up).grid(row=2, column=btns_col, sticky='ew', **pad)
    ttk.Button(paths_frame, text='Move Down', command=move_down).grid(row=3, column=btns_col, sticky='ew', **pad)

    # Actions
    actions = ttk.Frame(root)
    actions.pack(fill='x', **pad)

    def clear_cache_action():
        cfg_local = _load_config()
        cfg_local['cached_versions'] = []
        cfg_local['cache_timestamp'] = None
        _save_config(cfg_local)
        messagebox.showinfo('PyVer', 'Cache cleared.')

    def save_action():
        # Validate TTL
        try:
            ttl_val = int(ttl_var.get())
            if ttl_val < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror('PyVer', 'Cache TTL must be a non-negative integer.')
            return

        cfg_edit = _load_config()
        cfg_edit.setdefault('settings', {})
        cfg_edit['settings']['use_cache'] = bool(use_cache_var.get())
        cfg_edit['settings']['use_color'] = bool(use_color_var.get())
        cfg_edit['settings']['cache_ttl_seconds'] = ttl_val
        cfg_edit['extra_search_paths'] = list(extra)
        _save_config(cfg_edit)
        messagebox.showinfo('PyVer', 'Configuration saved.')
        root.destroy()

    ttk.Button(actions, text='Clear Cache', command=clear_cache_action).pack(side='left', padx=4)
    ttk.Button(actions, text='Save', command=save_action).pack(side='right', padx=4)
    ttk.Button(actions, text='Cancel', command=root.destroy).pack(side='right', padx=4)

    # Configure resizing
    paths_frame.columnconfigure(0, weight=1)
    paths_frame.rowconfigure(0, weight=1)

    refresh_list()
    root.mainloop()

def main():
    """Main function to handle command line arguments and display Python versions."""
    parser = argparse.ArgumentParser(
        description='PyVer - Python Version Manager',
        prog='pyver'
    )
    parser.add_argument('--all', '-a', action='store_true', help='Show all installed Python versions')
    parser.add_argument('--add-dir', '-d', metavar='PATH', help='Add a directory to Python search paths')
    parser.add_argument('--add-dir-ui', action='store_true', help='Open a folder selection dialog to add a directory')
    parser.add_argument('--remove-dir', '-r', metavar='PATH', help='Remove a directory from Python search paths')
    parser.add_argument('--remove-dir-ui', action='store_true', help='Open a selection dialog to remove a directory')
    parser.add_argument('--save', '-s', action='store_true', help='With --all: cache discovered versions for faster future loading')
    parser.add_argument('--switch', '-w', action='store_true', help='Interactively switch default Python version (uses cache unless --verbose)')
    parser.add_argument('--list-extra', '-l', action='store_true', help='List extra search directories from config')
    parser.add_argument('--clear-cache', '-c', action='store_true', help='Clear cached version list')
    parser.add_argument('--config-path', '-p', action='store_true', help='Show path to config file')
    parser.add_argument('--set-default', metavar='VERSION', help='Set default version directly (e.g. 3.11.5)')
    parser.add_argument('--use-cache', dest='toggle_cache', action='store_const', const=True, help='Enable cache in config')
    parser.add_argument('--no-cache', dest='toggle_cache', action='store_const', const=False, help='Disable cache in config')
    parser.add_argument('--cache-ttl', '-t', metavar='SECONDS', type=int, help='Set cache TTL (seconds) in config')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose progress while searching versions')
    parser.add_argument('--use-color', '-o', action='store_true', help='Toggle color output (persisted)')
    parser.add_argument('--about', '-i', action='store_true', help='Show about information')
    parser.add_argument('--edit-config-ui', '-e', action='store_true', help='Open a GUI to edit PyVer configuration')
    args = parser.parse_args()

    # About first
    if args.about:
        about(); return

    # Config / maintenance actions
    if args.config_path:
        print(_get_config_file()); return
    if args.list_extra:
        cfg = _load_config(); extra = cfg.get('extra_search_paths', [] )
        if extra:
            print('Extra search directories:')
            for p in extra: print(' ', p)
        else:
            print('No extra search directories configured.')
        return
    if args.clear_cache:
        clear_cache(); return
    if args.edit_config_ui:
        edit_config_ui(); return
    if args.toggle_cache is not None or args.cache_ttl is not None or args.use_color:
        cfg = _load_config()
        if args.toggle_cache is not None:
            cfg.setdefault('settings', {})['use_cache'] = args.toggle_cache
            print(f"Cache {'enabled' if args.toggle_cache else 'disabled'}.")
        if args.cache_ttl is not None:
            cfg.setdefault('settings', {})['cache_ttl_seconds'] = max(0, args.cache_ttl)
            print(f'Set cache TTL to {cfg["settings"]["cache_ttl_seconds"]} seconds.')
        if args.use_color:
            cur = cfg.setdefault('settings', {}).get('use_color', True)
            cfg['settings']['use_color'] = not cur
            print(f"Color output {'enabled' if cfg['settings']['use_color'] else 'disabled'}.")
        _save_config(cfg)
        return
    if args.set_default:
        set_default_version(args.set_default); return

    # Directory modification / switch actions
    if args.add_dir:
        add_search_directory(args.add_dir); return
    if args.add_dir_ui:
        add_search_directory_ui(); return
    if args.remove_dir:
        remove_search_directory(args.remove_dir); return
    if args.remove_dir_ui:
        remove_search_directory_ui(); return
    if args.switch:
        # Use cache unless --verbose is specified (which forces a rescan with progress)
        select_and_set_python_version(use_cache=True, show_progress=args.verbose)
        return

    if args.all:
        versions = get_all_python_versions(use_cache=not args.save, show_progress=args.verbose)
        print('All installed Python versions:')
        if not versions:
            print('No Python installations found.'); return
        cfg = _load_config(); default = cfg.get('default_version') or {}
        cur = get_current_python_version()
        settings = cfg.get('settings', {})
        color_enabled = settings.get('use_color', True) and sys.stdout.isatty() and 'NO_COLOR' not in os.environ
        GREEN='\033[32m' if color_enabled else ''
        CYAN='\033[36m' if color_enabled else ''
        RESET='\033[0m' if color_enabled else ''
        for v in versions:
            line = f"  Python {v['version']} - {v['path']}"
            if default.get('version') == v['version']:
                line = f"{CYAN}{line} (default){RESET}" if color_enabled else f"{line} (default)"
            if cur == v['version']:
                if 'default' not in line:
                    line = f"{GREEN}{line} (current){RESET}" if color_enabled else f"{line} (current)"
                else:
                    # already has default marker
                    if color_enabled:
                        line = line.replace('(default)', '(default,current)')
                    else:
                        line = line.replace('(default)', '(default,current)')
            print(line)
        if args.save:
            cfg['cached_versions'] = versions; cfg['cache_timestamp'] = int(time.time()); _save_config(cfg)
            print('Saved version list to cache.')
    else:
        current_version = get_current_python_version()
        cfg = _load_config(); default = cfg.get('default_version'); settings = cfg.get('settings', {})
        color_enabled = settings.get('use_color', True) and sys.stdout.isatty() and 'NO_COLOR' not in os.environ
        if current_version:
            print(f'Current Python version: {current_version}')
        else:
            print('Could not determine current Python version.')
            print('Make sure Python is installed and available in PATH.')
        if default and default.get('version') and (not current_version or default['version'] != current_version):
            print(f"Configured default (via pyver): {default['version']} -> {default['path']}")
            shims_dir = os.path.join(os.path.expanduser('~'), '.pyver', 'shims')
            print('Ensure this is early in PATH to use the default:')
            print(shims_dir)

if __name__ == "__main__":
    main()


    #  _____    __      __                           __        ___         ___  
    # |  __ \   \ \    / /                          /_ |      / _ \       / _ \ 
    # | |__) |   \ \  / /__ _ __        __   __      | |     | | | |     | | | |
    # |  ___/ | | \ \/ / _ \ '__|       \ \ / /      | |     | | | |     | | | |
    # | |   | |_| |\  /  __/ |           \ V /   _   | |  _  | |_| |  _  | |_| |
    # |_|    \__, | \/ \___|_|            \_/   (_)  |_| (_)  \___/  (_)  \___/ 
    #         __/ |                                                             
    #        |___/