"""
Auto-Start Manager for Windows
Manages application startup on Windows boot via Registry
"""
import sys

# Fix encoding for Windows console
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

import winreg
import os

class AutoStartManager:
    def __init__(self, app_name="WhisperDictation"):
        """
        Initialize AutoStartManager

        Args:
            app_name: Name for the registry entry
        """
        self.app_name = app_name
        self.registry_path = r"Software\Microsoft\Windows\CurrentVersion\Run"

    def enable(self, exe_path=None):
        """
        Enable auto-start on Windows boot

        Args:
            exe_path: Path to executable. If None, uses current script path

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if exe_path is None:
                # Use current executable path
                if getattr(sys, 'frozen', False):
                    # Running as compiled executable
                    exe_path = sys.executable
                else:
                    # Running as script - use pythonw.exe with script path
                    exe_path = f'"{sys.executable}" "{os.path.abspath(sys.argv[0])}"'
            else:
                exe_path = f'"{exe_path}"'

            # Open registry key
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                self.registry_path,
                0,
                winreg.KEY_SET_VALUE
            )

            # Set value
            winreg.SetValueEx(key, self.app_name, 0, winreg.REG_SZ, exe_path)
            winreg.CloseKey(key)

            print(f"✅ Auto-start enabled: {exe_path}")
            return True

        except Exception as e:
            print(f"❌ Failed to enable auto-start: {e}")
            return False

    def disable(self):
        """
        Disable auto-start

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                self.registry_path,
                0,
                winreg.KEY_SET_VALUE
            )

            try:
                winreg.DeleteValue(key, self.app_name)
                print(f"✅ Auto-start disabled")
                return True
            except FileNotFoundError:
                print(f"⚠️ Auto-start was not enabled")
                return True
            finally:
                winreg.CloseKey(key)

        except Exception as e:
            print(f"❌ Failed to disable auto-start: {e}")
            return False

    def is_enabled(self):
        """
        Check if auto-start is enabled

        Returns:
            bool: True if enabled, False otherwise
        """
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                self.registry_path,
                0,
                winreg.KEY_READ
            )

            try:
                value, _ = winreg.QueryValueEx(key, self.app_name)
                winreg.CloseKey(key)
                return True
            except FileNotFoundError:
                winreg.CloseKey(key)
                return False

        except Exception as e:
            print(f"⚠️ Failed to check auto-start status: {e}")
            return False

    def get_path(self):
        """
        Get the current auto-start path

        Returns:
            str: Path to executable, or None if not enabled
        """
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                self.registry_path,
                0,
                winreg.KEY_READ
            )

            try:
                value, _ = winreg.QueryValueEx(key, self.app_name)
                winreg.CloseKey(key)
                return value
            except FileNotFoundError:
                winreg.CloseKey(key)
                return None

        except Exception as e:
            print(f"⚠️ Failed to get auto-start path: {e}")
            return None


if __name__ == "__main__":
    # Test the AutoStartManager
    manager = AutoStartManager()

    print("\n" + "=" * 60)
    print("  🚀 Auto-Start Manager Test")
    print("=" * 60)

    print(f"\n📊 Current status: {'Enabled' if manager.is_enabled() else 'Disabled'}")

    if manager.is_enabled():
        print(f"📁 Path: {manager.get_path()}")

    print("\n💡 To enable: manager.enable()")
    print("💡 To disable: manager.disable()")
    print("=" * 60)
