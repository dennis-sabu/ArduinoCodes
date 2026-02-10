"""
Voice Controlled LED - Final Working Version
Say "ON" or "OFF" to control the LED
"""

import serial
import time
import numpy as np
import sounddevice as sd
import tensorflow as tf

# ===== CONFIGURATION - CHANGE THESE =====
ARDUINO_PORT = 'COM5'  # Your Arduino port
MODEL_PATH = 'soundclassifier_with_metadata.tflite'
LABELS_PATH = 'labels.txt'

# Audio settings
SAMPLE_RATE = 44100
DURATION = 1.0
CONFIDENCE_THRESHOLD = 0.70  # Lowered for easier triggering

print("=" * 60)
print("🎤 VOICE CONTROLLED LED")
print("=" * 60)

# ===== LOAD MODEL =====
print("\n1️⃣ Loading AI model...")
try:
    interpreter = tf.lite.Interpreter(model_path=MODEL_PATH)
    interpreter.allocate_tensors()
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()
    
    with open(LABELS_PATH, 'r') as f:
        labels = [line.strip() for line in f.readlines()]
    
    print(f"   ✅ Model loaded")
    print(f"   📋 Labels: {labels}")
except Exception as e:
    print(f"   ❌ Error: {e}")
    exit()

# ===== CONNECT ARDUINO =====
print(f"\n2️⃣ Connecting to Arduino on {ARDUINO_PORT}...")
try:
    arduino = serial.Serial(ARDUINO_PORT, 9600, timeout=1)
    time.sleep(3)  # Wait for Arduino to reset and blink
    
    # Read startup message
    while arduino.in_waiting > 0:
        msg = arduino.readline().decode().strip()
        print(f"   📟 {msg}")
    
    print("   ✅ Connected to Arduino")
except Exception as e:
    print(f"   ❌ Error: {e}")
    print("\n   💡 Troubleshooting:")
    print("   • Close Arduino IDE Serial Monitor")
    print("   • Check COM port (Device Manager)")
    print("   • Unplug and replug Arduino")
    exit()

# ===== TEST LED =====
print("\n3️⃣ Testing LED...")
arduino.write(b"ON\n")
time.sleep(0.5)
if arduino.in_waiting > 0:
    print(f"   📟 {arduino.readline().decode().strip()}")
time.sleep(1)

arduino.write(b"OFF\n")
time.sleep(0.5)
if arduino.in_waiting > 0:
    print(f"   📟 {arduino.readline().decode().strip()}")

print("   ✅ LED test complete")

# ===== FUNCTIONS =====
def record_audio():
    """Record 1 second of audio"""
    audio = sd.rec(int(DURATION * SAMPLE_RATE), 
                   samplerate=SAMPLE_RATE, 
                   channels=1, 
                   dtype='float32')
    sd.wait()
    return audio.flatten()

def predict(audio):
    """Get prediction from audio"""
    # Normalize
    audio = audio - np.mean(audio)
    max_val = np.max(np.abs(audio))
    if max_val > 0:
        audio = audio / max_val
    
    # Match model input size
    expected_size = input_details[0]['shape'][1]
    if len(audio) < expected_size:
        audio = np.pad(audio, (0, expected_size - len(audio)))
    elif len(audio) > expected_size:
        audio = audio[:expected_size]
    
    # Predict
    audio_input = np.array([audio], dtype=np.float32)
    interpreter.set_tensor(input_details[0]['index'], audio_input)
    interpreter.invoke()
    output = interpreter.get_tensor(output_details[0]['index'])
    
    idx = np.argmax(output[0])
    conf = float(output[0][idx])
    label = labels[idx]
    
    return label, conf

def send_to_arduino(command):
    """Send command to Arduino"""
    arduino.reset_input_buffer()  # Clear old data
    arduino.write(f"{command}\n".encode())
    time.sleep(0.2)
    
    # Get response
    if arduino.in_waiting > 0:
        response = arduino.readline().decode().strip()
        return response
    return None

# ===== MAIN LOOP =====
print("\n" + "=" * 60)
print("🎤 LISTENING FOR VOICE COMMANDS")
print("Say 'ON' or 'OFF' clearly")
print("Press Ctrl+C to stop")
print("=" * 60 + "\n")

led_state = "OFF"

try:
    while True:
        # Record audio
        print("🎤 Listening...", end=" ", flush=True)
        audio = record_audio()
        
        # Check if audio is loud enough
        if np.max(np.abs(audio)) < 0.01:
            print("(too quiet)")
            continue
        
        # Get prediction
        label, confidence = predict(audio)
        
        # Determine command
        command = None
        if "on" in label.lower() and "off" not in label.lower():
            command = "ON"
        elif "off" in label.lower():
            command = "OFF"
        
        # Show prediction
        bar = "█" * int(confidence * 20)
        print(f"{label:20} [{bar:20}] {confidence:.0%}")
        
        # Execute if confident enough
        if command and confidence >= CONFIDENCE_THRESHOLD:
            if led_state != command:
                print(f"   ⚡ EXECUTING: {command}")
                response = send_to_arduino(command)
                if response:
                    print(f"   📟 Arduino: {response}")
                    led_state = command
                    print(f"   💡 LED is now {led_state}")
                else:
                    print(f"   ⚠️  No response from Arduino")
            else:
                print(f"   ℹ️  Already {led_state}")
        elif confidence < CONFIDENCE_THRESHOLD:
            print(f"   ⚠️  Low confidence, ignoring")
        
        print()
        time.sleep(0.3)

except KeyboardInterrupt:
    print("\n\n⏹️  Stopping...")
    arduino.write(b"OFF\n")
    time.sleep(0.5)
    arduino.close()
    print("👋 Goodbye!")