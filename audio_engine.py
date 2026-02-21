import whisper

# Load model once globally
model = whisper.load_model("base")  # base is good balance

def transcribe_audio(file_path):
    result = model.transcribe(file_path)
    return result["text"]