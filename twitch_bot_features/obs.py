import sys
import time
import logging
import pyautogui
import psutil
import pygetwindow as gw
import ctypes
from obswebsocket import obsws, requests

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("bot_connection.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("BotMonitor")

def log_helper(message:str, level:str='debug'):
    print(f"TBOT > {message}")
    if level == 'debug':
        logger.debug(message)
    if level == 'info':
        logger.info(message)
    if level == 'warning':
        logger.warning(message)
    if level == 'error':
        logger.error(message)


def focus_obs():
    # --- 1. Debug: List all open windows to find the correct title ---
    log_helper("\n--- Diagnostic: Active Window Titles ---")
    all_windows = gw.getAllTitles()
    clean_titles = [t for t in all_windows if t.strip()]
    for title in clean_titles:
        log_helper(f"Active Window: {title}")
    log_helper("----------------------------------------\n")

    # --- NEW: Minimize Visual Studio Code ---
    log_helper("Searching for Visual Studio Code to minimize...")
    vscode_windows = [
        win for win in gw.getWindowsWithTitle('') 
        if "visual studio code" in win.title.lower()
    ]
    
    for vscode_win in vscode_windows:
        try:
            # SW_MINIMIZE = 6
            ctypes.windll.user32.ShowWindow(vscode_win._hWnd, 6)
            log_helper(f"Minimized: '{vscode_win.title}'")
        except Exception as e:
            log_helper(f"Failed to minimize VS Code: {e}")
    
    if vscode_windows:
        time.sleep(0.3) # Brief pause for the minimize animation

    # --- 2. Focus PowerShell and press Backspace ---
    log_helper("Searching for PowerShell window...")
    
    # We look for common PowerShell window title patterns
    # (Windows PowerShell, PowerShell Core, or Windows Terminal)
    pwsh_keywords = ["PowerShell", "pwsh", "Windows Terminal", "Administrator: PowerShell"]
    pwsh_windows = [
        win for win in gw.getWindowsWithTitle('') 
        if any(key.lower() in win.title.lower() for key in pwsh_keywords)
    ]

    if pwsh_windows:
        # Sort by visibility or just grab the first match
        pwsh_win = pwsh_windows[0]
        log_helper(f"Found PowerShell match: '{pwsh_win.title}'")
        
        try:
            # Using the Minimize/Restore trick here too, as it's more reliable than SetForegroundWindow alone
            ctypes.windll.user32.ShowWindow(pwsh_win._hWnd, 6)  # SW_MINIMIZE
            time.sleep(0.1)
            ctypes.windll.user32.ShowWindow(pwsh_win._hWnd, 9)  # SW_RESTORE
            ctypes.windll.user32.SetForegroundWindow(pwsh_win._hWnd)
            
            time.sleep(0.3) # Wait for focus to settle
            pyautogui.press('backspace')
            log_helper("Pressed Backspace in PowerShell.")
            time.sleep(0.5)
        except Exception as e:
            log_helper(f"Failed to focus PowerShell window: {e}")
    else:
        log_helper("PowerShell window not found by title search.")

    # --- 3. Focus OBS (Original Logic) ---
    log_helper("Searching for 'obs64.exe' process...")
    obs_processes = [p for p in psutil.process_iter(['pid', 'name']) if p.info['name'] and "obs64.exe" in p.info['name'].lower()]
    
    if not obs_processes:
        log_helper("OBS process (obs64.exe) not found.")
        return False

    obs_windows = [win for win in gw.getWindowsWithTitle('') if "OBS" in win.title]

    if not obs_windows:
        log_helper("OBS window not found.")
        return False

    obs_window = obs_windows[0]
    log_helper(f"Attempting to focus OBS window: '{obs_window.title}'")

    # Minimize and restore to force foreground focus
    ctypes.windll.user32.ShowWindow(obs_window._hWnd, 6)  # SW_MINIMIZE
    time.sleep(0.2)
    ctypes.windll.user32.ShowWindow(obs_window._hWnd, 9)  # SW_RESTORE
    time.sleep(0.1)
    ctypes.windll.user32.SetForegroundWindow(obs_window._hWnd)

    log_helper(f"Successfully brought OBS window '{obs_window.title}' to focus.")
    

    # --- 4. Focus LiveSplit (Final active window) ---
    log_helper("Searching for LiveSplit window...")
    
    # Common variations for LiveSplit window titles
    livesplit_keywords = ["LiveSplit", "LiveSplit.exe"]
    ls_windows = [
        win for win in gw.getWindowsWithTitle('') 
        if any(key.lower() in win.title.lower() for key in livesplit_keywords)
    ]

    if ls_windows:
        # Pick the first match (usually the main timer window)
        ls_win = ls_windows[0]
        log_helper(f"Found LiveSplit match: '{ls_win.title}'")
        
        try:
            # Minimize and Restore to force focus over other windows
            ctypes.windll.user32.ShowWindow(ls_win._hWnd, 6)  # SW_MINIMIZE
            time.sleep(0.1)
            ctypes.windll.user32.ShowWindow(ls_win._hWnd, 9)  # SW_RESTORE
            ctypes.windll.user32.SetForegroundWindow(ls_win._hWnd)
            
            log_helper(f"LiveSplit '{ls_win.title}' is now the active window.")
        except Exception as e:
            log_helper(f"Failed to focus LiveSplit: {e}")
    else:
        log_helper("LiveSplit window not found.")
    return True

def focus_coding():
    # --- DIAGNOSTIC: logger.info all titles ---
    log_helper("\n--- Diagnostic: Active Window Titles ---")
    for win in gw.getAllTitles():
        if win.strip():
            log_helper(f"Window: {win}")
    log_helper("----------------------------------------\n")

    def force_focus(window):
        try:
            # 6 = SW_MINIMIZE, 9 = SW_RESTORE
            ctypes.windll.user32.ShowWindow(window._hWnd, 6)
            time.sleep(0.1)
            ctypes.windll.user32.ShowWindow(window._hWnd, 9)
            ctypes.windll.user32.SetForegroundWindow(window._hWnd)
            time.sleep(0.2)
            return True
        except Exception as e:
            log_helper(f"Failed to focus {window.title}: {e}")
            return False

    # 1. Force focus OBS
    obs_windows = [win for win in gw.getWindowsWithTitle('OBS')]
    if obs_windows:
        force_focus(obs_windows[0])

    # 2. Focus Command Prompt/PowerShell
    pwsh_keywords = ["PowerShell", "cmd", "Command Prompt", "Terminal"]
    pwsh_windows = [win for win in gw.getAllWindows() if any(k.lower() in win.title.lower() for k in pwsh_keywords)]
    if pwsh_windows:
        force_focus(pwsh_windows[0])

    # 3. Focus and Maximize VS Code (Targeting the specific title structure)
    log_helper("Searching for Visual Studio Code...")
    
    vscode_windows = []
    for win in gw.getAllWindows():
        # Check if 'visual studio code' is in the title, 
        # AND ensure 'notepad' is NOT in the title
        title_low = win.title.lower()
        if "visual studio code" in title_low and "notepad" not in title_low:
            vscode_windows.append(win)
    
    if vscode_windows:
        vs_win = vscode_windows[0]
        log_helper(f"Found specific VS Code window: {vs_win.title}")
        # 3 = SW_MAXIMIZE
        ctypes.windll.user32.ShowWindow(vs_win._hWnd, 9) 
        ctypes.windll.user32.SetForegroundWindow(vs_win._hWnd)
        return True
    else:
        log_helper("VS Code window not found.")
        return False

def shut_down_stream():
    """Gracefully stop OBS system."""
    try:
        ws = obsws("localhost", 4455, "G7v9Xp2rLwB4qZ8M")
        ws.connect()
        log_helper("Connected to OBS via WebSocket.")

        # Stop streaming if active
        try:
            ws.call(requests.StopStream())
            log_helper("Stopped streaming.")
        except Exception:
            log_helper("Streaming was not active or already stopped.")

        # Give OBS a moment to wrap up
        time.sleep(6)
    except:
        pass

def shut_down_obs():
    try:
        # Tell OBS to quit gracefully, once every 20 seconds, until closed.
        counter = 0
        while any(p.name() == "obs64.exe" for p in psutil.process_iter()):
            time.sleep(1)
            if counter % 20 == 0:
                stream_status = ws.call(requests.GetStreamStatus())
                log_helper(stream_status.getOutputActive())
                if stream_status.getOutputActive():
                    log_helper("OBS is streaming, stopping now...")
                    ws.call(requests.StopStream())
                elif counter < 600:
                    log_helper("Sending quit command.")
                    try:
                        from pywinauto import Application
                        app = Application(backend="uia").connect(path="obs64.exe")
                        window = app.top_window()
                        window.close()  # Sends WM_CLOSE
                        log_helper("Sent close window command to OBS.")
                    except Exception as e:
                        log_helper(f"Could not send close command: {e}")

                    time.sleep(3)
                else:
                    # log_helper("OBS did not terminate after 200 seconds. Force killing...")
                    # for p in psutil.process_iter():
                    #     if p.name() == "obs64.exe":
                    #         p.terminate()
                    pass
            counter += 1
            log_helper(f"OBS Close counter: {counter}")
        log_helper("OBS closed.")
        time.sleep(1)

        ws.disconnect()

    except Exception as e:
        log_helper(f"Error shutting down OBS: {e}")