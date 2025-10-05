import cv2
import pyttsx3
import random
import threading
import time
from datetime import datetime

# --- Configuration ---
COOLDOWN_SECONDS = 10
DISPLAY_SECONDS = 6
FONT = cv2.FONT_HERSHEY_DUPLEX
FONT_SCALE = 0.7
THICKNESS = 1

# Color theme (BGR)
PRIMARY = (20, 200, 150)   # Peacock green
TEXT_COLOR = (255, 255, 255)
SHADOW_COLOR = (20, 20, 20)

QUOTES = [
    "The only way to do great work is to love what you do. — Steve Jobs",
    "Life is what happens when you're busy making other plans. — John Lennon",
    "The best time to plant a tree was 20 years ago. The second best time is now.",
    "Do one thing every day that scares you. — Eleanor Roosevelt",
    "Keep your face always toward the sunshine—and shadows will fall behind you. — Walt Whitman",
    "Dream big and dare to fail. — Norman Vaughan",
    "Happiness is not by chance, but by choice.",
    "Small steps every day lead to big results.",
    "You are living proof that beauty begins with kindness.",
    "Every glance at you is a reminder of how lovely life can be.",
    "Every glance at you is a reminder of how lovely life can be.",
    "The prettiest thing about you is how you make others feel.",
    "Your beauty is the kind that touches hearts, not just eyes.",
    "You glow in a way that makes the world softer.",
     "Every word from you adds a touch of beauty to the day.",
     "Your soul makes you more beautiful than any mirror ever could.",
    "You are proof that true beauty is gentle, warm, and timeless.",
    "The prettiest part of you is the kindness you carry.",
    "You are a rare kind of beautiful—inside and out.",
    "You are beauty that comforts hearts."
  "Your kindness makes you prettier every day.",
 "You are beauty dressed in compassion.",
 "Your presence itself is breathtaking.",
 "You are the prettiest thought someone could have.",
 "Your beauty lives in the way you care.",
 "You carry yourself like true elegance.",
 "Youre beautiful because youre unapologetically you.",
 "Your beauty is rare and unforgettable.",
 "You are living beauty wrapped in love.",
 "Your light makes everything else shine brighter.",
 "You are beauty that never needs validation.",
 "Your soul is prettier than the stars above.",
 "You are beautiful in heart, mind, and spirit.",
 "Your beauty is not just seen, its felt.",
 "Youre the kind of beautiful that changes lives.",
 "Your presence is a masterpiece of beauty.",
 "You are endlessly, effortlessly, beautifully you.",
 "Your beauty is a blessing the world needed.",
  "You are proof that true beauty never fades.",
  "Your presence is proof that beauty can heal.",
"You are beauty and strength combined.",
"You radiate elegance without even trying.",
"Your beauty leaves an imprint on hearts.",
"You are what beauty looks like when its kind.",
"Your soul is a canvas of light.",
"You bring beauty to every space you enter.",
"Your beauty grows with your kindness.",
"You are the definition of timeless beauty.",
"Your aura is painted in peace and grace.",
"Youre proof that beauty can be gentle and strong.",
"Your presence is a song of beauty.",
"You are a rare gem in a world of stones.",
"Your inner beauty makes the world softer.",
"You are beauty that never goes unnoticed.",
"Your light is the prettiest thing about you.",
"You are a beautiful story written by life itself.",
"Your beauty is brighter than any spotlight.",
"You carry beauty in your thoughts and actions.",
"You are beautiful in silence, in words, in being.",
"Your smile is pure magic.",
"You are the kind of beautiful that lasts forever.",
"Your beauty shines even in simplicity.",
"You are a garden where beauty blossoms.",
"Your soul paints the world in colors of love.",
"You are beautiful even in your imperfections.",
"Your beauty inspires hope and joy."


]

def get_time_wish():
    hour = datetime.now().hour
    if 5 <= hour < 12:
        return "Good morning!"
    elif 12 <= hour < 17:
        return "Good afternoon!"
    elif 17 <= hour < 21:
        return "Good evening!"
    else:
        return "Hello!"

def speak_text(text):
    engine = pyttsx3.init()
    rate = engine.getProperty('rate')
    engine.setProperty('rate', max(120, rate - 10))
    engine.setProperty('volume', 1.0)
    try:
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print("TTS error:", e)
    finally:
        try:
            engine.stop()
        except:
            pass

def threaded_speak(text):
    t = threading.Thread(target=speak_text, args=(text,), daemon=True)
    t.start()

def draw_fancy_panel(frame, text_lines, ttl):
    h, w, _ = frame.shape
    panel_w = int(w * 0.8)
    panel_h = 100 + 30 * len(text_lines)
    x0, y0 = int(w * 0.1), int(h * 0.05)

    # Transparent background
    overlay = frame.copy()
    cv2.rectangle(overlay, (x0, y0), (x0 + panel_w, y0 + panel_h), (30, 30, 30), -1, cv2.LINE_AA)
    frame = cv2.addWeighted(overlay, 0.6, frame, 0.4, 0)

    # Border glow
    cv2.rectangle(frame, (x0, y0), (x0 + panel_w, y0 + panel_h), PRIMARY, 2, cv2.LINE_AA)

    # Title
    title = "Quote for You"
    cv2.putText(frame, title, (x0 + 20, y0 + 40), FONT, 0.9, PRIMARY, 2, cv2.LINE_AA)

    # Text lines
    for i, ln in enumerate(text_lines):
        y = y0 + 80 + i * 30
        cv2.putText(frame, ln, (x0 + 20, y), FONT, FONT_SCALE, SHADOW_COLOR, 2, cv2.LINE_AA)
        cv2.putText(frame, ln, (x0 + 20, y), FONT, FONT_SCALE, TEXT_COLOR, THICKNESS, cv2.LINE_AA)

    # Footer countdown
    footer = f"Closing in {int(ttl)}s"
    cv2.putText(frame, footer, (x0 + panel_w - 220, y0 + panel_h - 15), FONT, 0.6, PRIMARY, 1, cv2.LINE_AA)
    return frame

def main():
    face_cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    face_cascade = cv2.CascadeClassifier(face_cascade_path)
    if face_cascade.empty():
        print("ERROR: Could not load Haar cascade.")
        return

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("ERROR: Could not open webcam.")
        return

    # --- NEW: Fullscreen window setup ---
    cv2.namedWindow("👤 Human Detector + Quote Wisher", cv2.WND_PROP_FULLSCREEN)
    cv2.setWindowProperty("👤 Human Detector + Quote Wisher", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    last_trigger_time = 0
    display_until = 0
    current_message = None

    print("Starting webcam. Press 'q' to quit.")
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(60, 60))

        # Draw face boxes
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), PRIMARY, 2, cv2.LINE_AA)

        now = time.time()
        if len(faces) > 0 and (now - last_trigger_time) > COOLDOWN_SECONDS:
            quote = random.choice(QUOTES)
            wish = get_time_wish()
            composed = f"{wish} {quote}"
            current_message = composed
            display_until = now + DISPLAY_SECONDS
            last_trigger_time = now
            print("Detected human:", composed)
            threaded_speak(composed)

        # Show panel if active
        if current_message and now <= display_until:
            words = current_message.split()
            lines, line = [], ""
            for w_ in words:
                if len(line) + len(w_) + 1 <= 40:
                    line += (" " + w_) if line else w_
                else:
                    lines.append(line)
                    line = w_
            if line:
                lines.append(line)

            ttl = display_until - now
            frame = draw_fancy_panel(frame, lines, ttl)
        else:
            current_message = None

        # Footer
        cv2.putText(frame, "Press 'q' to quit", (10, frame.shape[0] - 15),
                    FONT, 0.6, (200, 200, 200), 1, cv2.LINE_AA)

        cv2.imshow("👤 Human Detector + Quote Wisher", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
