import tkinter as tk
from pynput import mouse
import time
import ctypes
import keyboard

root = tk.Tk()
root.withdraw()

click_count = 0
last_click_time = 0
popup = None
popup_click_count = 0
popup_last_click_time = 0

VK_VOLUME_MUTE = 0xAD
KEYEVENTF_EXTENDEDKEY = 0x0001
KEYEVENTF_KEYUP = 0x0002

def press_key(hexKeyCode):
    ctypes.windll.user32.keybd_event(hexKeyCode, 0, KEYEVENTF_EXTENDEDKEY, 0)
    ctypes.windll.user32.keybd_event(hexKeyCode, 0, KEYEVENTF_KEYUP, 0)

def mute_system():
    press_key(VK_VOLUME_MUTE)

def unmute_system():
    press_key(VK_VOLUME_MUTE)

def block_all_keys():
    for i in range(150):
        keyboard.block_key(i)

def unblock_all_keys():
    for i in range(150):
        keyboard.unblock_key(i)

def on_click(x, y, button, pressed):
    global click_count, last_click_time, popup, popup_click_count, popup_last_click_time
    
    if not pressed:
        return
    
    if button == mouse.Button.middle:
        current_time = time.time()
        
        if popup is None:
            if current_time - last_click_time > 1:
                click_count = 0
            last_click_time = current_time
            click_count += 1
            if click_count == 2:
                click_count = 0
                root.after(0, show_popup)
        else:
            if current_time - popup_last_click_time > 0.25:
                popup_click_count = 0
            popup_last_click_time = current_time
            popup_click_count += 1
            if popup_click_count == 20:
                root.after(0, close_popup)

def show_popup():
    global popup, popup_click_count, popup_last_click_time
    
    mute_system()
    block_all_keys()
    
    popup = tk.Toplevel(root)
    popup.configure(bg="black", cursor="none")
    popup.overrideredirect(True)
    popup.attributes("-topmost", True)
    
    screen_w = popup.winfo_screenwidth()
    screen_h = popup.winfo_screenheight()
    win_w, win_h = 9999, 9999
    x = (screen_w // 2) - (win_w // 2)
    y = (screen_h // 2) - (win_h // 2)
    
    popup.geometry(f"{win_w}x{win_h}+{x}+{y}")
    tk.Label(popup, fg="white", bg="black").pack(padx=20, pady=20)
    
    popup_click_count = 0
    popup_last_click_time = 0

    root.after(48000, after_popup_timeout)

def after_popup_timeout():
    if popup:
        ctypes.windll.user32.ExitWindowsEx(0, 1)
        close_popup()

def close_popup():
    global popup, popup_click_count
    
    if popup:
        popup.destroy()
        popup = None
        popup_click_count = 0
        unmute_system()
        unblock_all_keys()

listener = mouse.Listener(on_click=on_click)
listener.daemon = True
listener.start()

root.mainloop()