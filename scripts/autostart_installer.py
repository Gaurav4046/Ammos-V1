"""
AI Money Machine OS (AMMOS) - Windows Startup Registration Helper
Manages automatic system bootstrap registration on Windows logon.
"""

import os
import sys
import argparse
import subprocess
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

ROOT_DIR = Path(__file__).resolve().parent.parent
STARTUP_DIR = Path(os.environ.get("APPDATA", "")) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
SHORTCUT_NAME = "AMMOS_AutoStart.vbs"
SHORTCUT_PATH = STARTUP_DIR / SHORTCUT_NAME
ENV_FILE = ROOT_DIR / ".env"


def is_autostart_registered() -> bool:
    return SHORTCUT_PATH.exists()


def install_autostart():
    """Creates a VBScript startup trigger that silently runs START_AMMOS.bat on Windows boot."""
    if not STARTUP_DIR.exists():
        print(f"❌ Startup directory not found: {STARTUP_DIR}")
        return False

    bat_path = ROOT_DIR / "START_AMMOS.bat"
    
    # VBScript to launch batch file headlessly / minimized on Windows login
    vbs_content = f'''Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "{ROOT_DIR}"
WshShell.Run "cmd.exe /c """"{bat_path}"""" --autostart", 1, False
'''
    try:
        with open(SHORTCUT_PATH, "w", encoding="utf-8") as f:
            f.write(vbs_content)
        print(f"✅ AMMOS registered in Windows Startup successfully!")
        print(f"   Location: {SHORTCUT_PATH}")
        update_env_config(enabled=True)
        return True
    except Exception as e:
        print(f"❌ Failed to register Windows Startup: {e}")
        return False


def uninstall_autostart():
    """Removes the Windows Startup trigger."""
    if SHORTCUT_PATH.exists():
        try:
            SHORTCUT_PATH.unlink()
            print(f"🗑️  Removed AMMOS from Windows Startup.")
            update_env_config(enabled=False)
            return True
        except Exception as e:
            print(f"❌ Failed to remove Windows Startup trigger: {e}")
            return False
    else:
        print("ℹ️  AMMOS was not registered in Windows Startup.")
        update_env_config(enabled=False)
        return True


def update_env_config(enabled: bool):
    """Updates .env file with AUTOSTART preferences."""
    if not ENV_FILE.exists():
        return
    
    lines = []
    found_configured = False
    found_enabled = False

    with open(ENV_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    new_lines = []
    for line in lines:
        if line.startswith("AUTOSTART_CONFIGURED="):
            new_lines.append("AUTOSTART_CONFIGURED=true\n")
            found_configured = True
        elif line.startswith("AUTOSTART_ENABLED="):
            new_lines.append(f"AUTOSTART_ENABLED={'true' if enabled else 'false'}\n")
            found_enabled = True
        else:
            new_lines.append(line)

    if not found_configured:
        new_lines.append("AUTOSTART_CONFIGURED=true\n")
    if not found_enabled:
        new_lines.append(f"AUTOSTART_ENABLED={'true' if enabled else 'false'}\n")

    with open(ENV_FILE, "w", encoding="utf-8") as f:
        f.writelines(new_lines)


def is_already_configured() -> bool:
    if not ENV_FILE.exists():
        return False
    with open(ENV_FILE, "r", encoding="utf-8") as f:
        content = f.read()
        return "AUTOSTART_CONFIGURED=true" in content


def prompt_owner():
    """Prompts the owner once for registration if not already configured."""
    if is_already_configured():
        registered = is_autostart_registered()
        status_str = "ENABLED" if registered else "DISABLED"
        print(f"ℹ️  Windows Auto-Start is currently: [{status_str}]")
        return

    print("=================================================================")
    print("        ⚙️  OPTIONAL WINDOWS AUTOSTART REGISTRATION              ")
    print("=================================================================")
    print("Would you like AMMOS to automatically start when Windows boots up?")
    print("This ensures maximum uptime and automatic recovery.")
    print("-----------------------------------------------------------------")
    
    # Check if STDIN is interactive
    if sys.stdin.isatty():
        try:
            choice = input("Register AMMOS in Windows Startup? [Y/n]: ").strip().lower()
            if choice in ("", "y", "yes"):
                install_autostart()
            else:
                print("⏩ Auto-start skipped. You can enable it later using:")
                print("   python scripts/autostart_installer.py --install")
                update_env_config(enabled=False)
        except Exception:
            update_env_config(enabled=False)
    else:
        print("ℹ️  Non-interactive terminal detected. Auto-start registration skipped by default.")
        print("   To enable auto-start, run: python scripts/autostart_installer.py --install")
        update_env_config(enabled=False)


def main():
    parser = argparse.ArgumentParser(description="AMMOS Windows Startup Manager")
    parser.add_argument("--install", action="store_true", help="Register AMMOS in Windows Startup")
    parser.add_argument("--uninstall", action="store_true", help="Remove AMMOS from Windows Startup")
    parser.add_argument("--status", action="store_true", help="Check registration status")
    parser.add_argument("--prompt", action="store_true", help="Prompt owner if not configured")
    args = parser.parse_args()

    if args.install:
        install_autostart()
    elif args.uninstall:
        uninstall_autostart()
    elif args.status:
        registered = is_autostart_registered()
        print(f"Windows Startup Status: {'REGISTERED' if registered else 'NOT REGISTERED'}")
    elif args.prompt:
        prompt_owner()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
