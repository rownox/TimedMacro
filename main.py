import time
import threading
import pyautogui
from pynput import mouse, keyboard

recorded_clicks = []
recording = True
play_event = threading.Event()
start_time = time.time()
play_thread = None

CLICK_LIMIT = 6

print(f"Click {CLICK_LIMIT} points")

def on_click(x, y, button, pressed):
    global recording

    if not recording or not pressed:
        return

    timestamp = time.time() - start_time
    recorded_clicks.append((x, y, timestamp))
    print(f"Recorded {len(recorded_clicks)} at {x}, {y} at {round(timestamp,2)}s")

    if len(recorded_clicks) >= CLICK_LIMIT:
        recording = False

        while True:
            try:
                delay = float(input("\nEnter delay in seconds before the final click (adds onto second to last click): "))
                break
            except ValueError:
                print("Please enter a valid number.")

        x, y, _ = recorded_clicks[-1]
        prev_time = recorded_clicks[-2][2]
        recorded_clicks[-1] = (x, y, prev_time + delay)
        print(f"Recorded the last click at {round(prev_time + delay,2)}s")
        print("Press X to start / stop the macro.")
        return False


def play_macro():
    print("Playing macro")
    loop_count = 0

    while play_event.is_set():
        loop_count += 1
        print(f"\nStarting loop iteration #{loop_count}")

        for i, (x, y, t) in enumerate(recorded_clicks):
            if not play_event.is_set():
                break

            if i == 0:
                wait_time = t
            else:
                wait_time = t - recorded_clicks[i-1][2]

            if wait_time > 0:
                end_time = time.time() + wait_time
                while time.time() < end_time and play_event.is_set():
                    time.sleep(0.01)

            if not play_event.is_set():
                break

            pyautogui.click(x, y)

        print(f"Completed loop iteration #{loop_count}")

    print("Playback stopped.")



def on_press(key):
    global play_thread

    try:
        if key.char.lower() == 'x' and not recording:
            if not play_event.is_set():
                play_event.set()
                play_thread = threading.Thread(target=play_macro, daemon=True)
                play_thread.start()
            else:
                play_event.clear()
    except:
        pass

mouse_listener = mouse.Listener(on_click=on_click)
keyboard_listener = keyboard.Listener(on_press=on_press)

mouse_listener.start()
keyboard_listener.start()

mouse_listener.join()
keyboard_listener.join()
