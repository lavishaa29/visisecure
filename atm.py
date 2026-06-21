import cv2
from tensorflow.keras.models import load_model
import numpy as np
from tkinter import Label
import tkinter as tk
from tkinter import messagebox
from database import  add_user, create_users_table, create_transactions_table, authenticate_user, withdraw, deposit, connect_db
from Cocoa import NSSpeechSynthesizer
from Foundation import NSDate, NSRunLoop
from PIL import Image, ImageTk

# Wait until the speech is finished
def speak(text):
    synth = NSSpeechSynthesizer.alloc().initWithVoice_(None)
    synth.startSpeakingString_(text)
    # Run a run loop until speech finishes
    while synth.isSpeaking():
        NSRunLoop.currentRunLoop().runUntilDate_(NSDate.dateWithTimeIntervalSinceNow_(0.1))

# Load pre-trained mask detection model
mask_model = load_model('VisiSecure_mask_model.h5')

# Function to preprocess the frame for prediction
def preprocess_frame(frame):
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    frame = cv2.resize(frame, (224, 224))  # Resize to match the input shape of the model
    frame = frame / 255.0  # Normalize
    return np.expand_dims(frame, axis=0)

# Function to detect if the user is wearing a mask
def detect_mask(frame):
    processed_frame = preprocess_frame(frame)
    prediction = mask_model.predict(processed_frame)
    return prediction[0][0]  # Assuming the model gives the mask/no-mask prediction

# Function to start the video stream and detect the mask
def start_video_stream_for_mask_detection():
    # OpenCV webcam capture
    cap = cv2.VideoCapture(0)

    def check_for_mask():
        # Loop until mask is removed
        while True:
            ret, frame = cap.read()
            if ret:
                # Detect mask on the captured frame
                mask_confidence = detect_mask(frame)

                if mask_confidence > 0.7:
                    # Mask detected, prompt to remove mask
                    cv2.putText(frame, "Mask Detected, please remove your mask", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    speak("Mask Detected, please remove your mask")
                    messagebox.showwarning("Mask Detected", "Please remove your mask to proceed.")
                else:
                    # No mask detected, proceed with login
                    cv2.putText(frame, "No Mask Detected, please proceed", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                    speak("No Mask Detected, please proceed")
                    messagebox.showinfo("Mask Not Detected", "You may proceed to log in.")
                    cap.release()
                    mask_detection_window.destroy()
                    start_login_process()  # Start login process once mask is removed
                    break  # Exit the loop once the mask is removed and login is started

                # Convert the frame to RGB for display
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image = Image.fromarray(frame_rgb)
                image_tk = ImageTk.PhotoImage(image)

                # Display the webcam feed
                video_label.config(image=image_tk)
                video_label.image = image_tk

            video_label.after(10, check_for_mask)  # Check every 10ms

    # Create a window for the mask detection video feed
    mask_detection_window = tk.Toplevel(root)
    mask_detection_window.title("Mask Detection")
    mask_detection_window.geometry("400x350")

    # Video label for webcam
    video_label = Label(mask_detection_window)
    video_label.pack()

    check_for_mask() 

# Function to initiate the login process (after mask check is done)
def start_login_process():
    entry_user_id.grid(row=0, column=1, padx=10, pady=10)
    entry_pin.grid(row=1, column=1, padx=10, pady=10)
    login_button.grid(row=2, columnspan=2, pady=40)

# Function to handle login
def on_login():
    try:
        user_id = entry_user_id.get()
        pin = entry_pin.get()

        # Validate input
        if not user_id or not pin:
            messagebox.showerror("Input Error", "Please enter both User ID and PIN")
            return

        # Authenticate the user
        user = authenticate_user(user_id, pin)

        if user:
            messagebox.showinfo("Login Successful", f"Welcome, {user[1]}")
            speak(f"Hello {user[1]} ")
              # Show the main menu content  
        else:
            messagebox.showerror("Login Failed", "Invalid User ID or PIN")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {str(e)}")

# Create users table and transactions table if not already created
create_users_table()
create_transactions_table()
add_user('samay', 2908, 98200000.0)
add_user('lavisha', 1905, 98200001.0)

# Create the main window
root = tk.Tk()
root.title("ATM Software")
root.geometry("400x350")
root.config(bg="#f0f0f0")

# --------- Single Frame for the whole UI ---------
main_frame = tk.Frame(root, bg="#f0f0f0")
main_frame.pack(fill="both", expand=True)

# --------- Login Section ---------
tk.Label(main_frame, text="User ID:", bg="#f0f0f0").grid(row=0, column=0, padx=10, pady=10, sticky='e')
entry_user_id = tk.Entry(main_frame)

tk.Label(main_frame, text="PIN:", bg="#f0f0f0").grid(row=1, column=0, padx=10, pady=10, sticky='e')
entry_pin = tk.Entry(main_frame, show="*")

# Initially set the button text to empty, and set it after user clicks it.
login_button = tk.Button(main_frame, text="", command=on_login, bg="#4CAF50", fg="black", font=("Arial", 12))

login_button.config(command=lambda: [on_login()])

# Start mask detection first before login
start_video_stream_for_mask_detection()

# --------- Run the Tkinter event loop ---------
root.mainloop()
