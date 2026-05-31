# 🐦 Bird Voice Detection App

A Streamlit-based AI application that identifies bird species from uploaded audio recordings using Machine Learning and audio feature extraction.

---

## Features

✅ Upload bird audio files (.wav or .mp3)

✅ Detect bird species automatically

✅ Display prediction confidence

✅ Show bird image (optional)

✅ User-friendly Streamlit interface

✅ Fast audio processing using MFCC features

---

## Technologies Used

- Python
- Streamlit
- TensorFlow / Keras
- Librosa
- NumPy
- Pillow

---

## Project Structure

```text
BirdVoiceDetection/
│
├── app.py
├── bird_sound_model.h5
├── requirements.txt
│
├── images/
│   ├── sparrow.jpg
│   ├── parrot.jpg
│   ├── crow.jpg
│   ├── pigeon.jpg
│   └── ...
│
└── README.md
```

---

## Installation

### Clone Repository

```bash
git clone https://github.com/yourusername/BirdVoiceDetection.git

cd BirdVoiceDetection
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

Or manually:

```bash
pip install streamlit tensorflow librosa numpy pillow
```

---

## Running the Application

```bash
streamlit run app.py
```

The application will open automatically in your browser.

Default URL:

```text
http://localhost:8501
```

---

## How It Works

### Audio Upload

The user uploads a bird sound recording.

### Feature Extraction

The application extracts MFCC (Mel Frequency Cepstral Coefficients) features using Librosa.

### Prediction

The trained TensorFlow model predicts the most likely bird species.

### Results

The app displays:

- Bird Name
- Confidence Score
- Bird Image (optional)

---

## Supported Birds

Example classes:

- Sparrow
- Parrot
- Crow
- Pigeon
- Peacock
- Eagle
- Owl
- Duck
- Kingfisher
- Woodpecker

You can add more classes by retraining the model.

---

## Dataset Sources

Bird sound datasets can be obtained from:

- Xeno-Canto
- Kaggle Bird Audio Datasets
- Cornell Birdcall Repository

---

## Future Enhancements

- Live microphone recording
- Spectrogram visualization
- Multi-bird detection
- Bird information panel
- Location-based bird suggestions
- Mobile-friendly UI
- Real-time audio classification

---

## Requirements

Example requirements.txt

```text
streamlit
tensorflow
librosa
numpy
pillow
soundfile
scikit-learn
```

---

## Author

Developed using Python, Streamlit, and Machine Learning for bird sound recognition.

---

## License

This project is open-source and available under the MIT License.