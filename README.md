# Voice Controlled LED 🎤💡

A Python-based voice control system that uses TensorFlow Lite to recognize "ON" and "OFF" commands and control an LED connected to an Arduino via serial communication.

## ✨ Features

- **Real-time voice recognition** using TensorFlow Lite model
- **Arduino integration** via serial communication
- **Live audio processing** with confidence scoring
- **Visual feedback** with prediction confidence bars
- **Robust error handling** and connection management
- **Easy configuration** with adjustable settings

## 📋 Requirements

### Hardware
- **Arduino board** (Uno, Nano, etc.)
- **LED** and appropriate resistor
- **USB cable** to connect Arduino to computer
- **Computer microphone**

### Software
- Python 3.7+
- Required Python packages:
  ```bash
  pip install numpy sounddevice tensorflow pyserial
  ```

## 🔧 Setup Instructions

### 1. Arduino Setup
Upload the following Arduino code to control the LED:

```cpp
void setup() {
  Serial.begin(9600);
  pinMode(13, OUTPUT); // Built-in LED or connect to pin 13
  Serial.println("Arduino LED Controller Ready");
}

void loop() {
  if (Serial.available()) {
    String command = Serial.readString();
    command.trim();
    
    if (command == "ON") {
      digitalWrite(13, HIGH);
      Serial.println("LED ON");
    }
    else if (command == "OFF") {
      digitalWrite(13, LOW);
      Serial.println("LED OFF");
    }
  }
}
```

### 2. Python Environment Setup
1. Install required packages:
   ```bash
   pip install numpy sounddevice tensorflow pyserial
   ```

2. Update the configuration in `voice_led.py`:
   ```python
   ARDUINO_PORT = 'COM5'  # Change to your Arduino's COM port
   ```

3. Find your Arduino's COM port:
   - **Windows**: Check Device Manager → Ports (COM & LPT)
   - **macOS/Linux**: Use `ls /dev/tty*` or `ls /dev/cu*`

## 🚀 Usage

1. **Connect your Arduino** and upload the LED control code
2. **Close Arduino IDE Serial Monitor** (important!)
3. **Run the Python script**:
   ```bash
   python voice_led.py
   ```
4. **Wait for initialization** - the system will:
   - Load the AI model
   - Connect to Arduino
   - Test the LED
5. **Start speaking**: Say "ON" or "OFF" clearly into your microphone

### Voice Commands
- **"ON"** - Turns the LED on
- **"OFF"** - Turns the LED off

## 📁 Project Files

| File | Description |
|------|-------------|
| `voice_led.py` | Main Python script with voice recognition and Arduino control |
| `soundclassifier_with_metadata.tflite` | TensorFlow Lite model for voice command recognition |
| `labels.txt` | Label file containing recognized commands (Background Noise, off, on) |
| `README.md` | This documentation file |

## ⚙️ Configuration Options

You can adjust these settings in `voice_led.py`:

```python
ARDUINO_PORT = 'COM5'           # Arduino serial port
CONFIDENCE_THRESHOLD = 0.70     # Minimum confidence for command execution
SAMPLE_RATE = 44100             # Audio sample rate
DURATION = 1.0                  # Audio recording duration (seconds)
```

## 🔍 Understanding the Output

The system provides real-time feedback:

```
🎤 Listening... on                   [████████████████    ] 85%
   ⚡ EXECUTING: ON
   📟 Arduino: LED ON
   💡 LED is now ON
```

- **Command recognized**: Shows the detected word
- **Confidence bar**: Visual representation of prediction confidence
- **Percentage**: Numerical confidence score
- **Execution**: Only commands above threshold are executed

## 🛠️ Troubleshooting

### Connection Issues
- **"Error: could not open port"**
  - Close Arduino IDE Serial Monitor
  - Check COM port in Device Manager
  - Unplug and replug Arduino USB cable

### Audio Issues
- **"too quiet"** messages
  - Speak louder and closer to microphone
  - Check microphone permissions
  - Adjust system microphone volume

### Recognition Issues
- **Low confidence scores**
  - Speak clearly and distinctly
  - Reduce background noise
  - Lower `CONFIDENCE_THRESHOLD` if needed

### Model Loading Issues
- **Model file not found**
  - Ensure `soundclassifier_with_metadata.tflite` is in the same directory
  - Check file permissions

## 🔄 How It Works

1. **Audio Capture**: Records 1-second audio samples using `sounddevice`
2. **Preprocessing**: Normalizes and formats audio for the AI model
3. **Prediction**: TensorFlow Lite model classifies audio as "on", "off", or "background noise"
4. **Command Processing**: High-confidence predictions trigger Arduino commands
5. **Serial Communication**: Sends commands to Arduino via USB serial connection
6. **Feedback Loop**: Displays results and waits for next audio input

## 🎯 Tips for Best Results

- **Speak clearly** and at normal volume
- **Minimize background noise** when giving commands
- **Wait for the "Listening..." prompt** before speaking
- **Use consistent pronunciation** of "ON" and "OFF"
- **Keep Arduino IDE Serial Monitor closed** while running the script

## 📝 License

This project is open source. Feel free to modify and improve!

## 🤝 Contributing

Found a bug or have an improvement? Feel free to:
- Report issues
- Suggest enhancements  
- Submit pull requests

---

**Made with ❤️ for voice-controlled IoT projects**