import os
import tempfile
import PyPDF2
import whisper
ffmpeg_path = os.path.join(os.getcwd(), "ffmpeg", "bin")
os.environ["PATH"] += os.pathsep + ffmpeg_path
os.environ["IMAGEIO_FFMPEG_EXE"] = os.path.join(ffmpeg_path, "ffmpeg.exe")
from moviepy.video.io.VideoFileClip import VideoFileClip


def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from PDF."""
    text = ""
    with open(file_path, "rb") as pdf_file:
        reader = PyPDF2.PdfReader(pdf_file)
        for page in reader.pages:
            text += page.extract_text() or ""
    return text


def transcribe_audio(file_path: str) -> str:
    """Transcribe audio or video to text using Whisper."""
    model = whisper.load_model("base")
    result = model.transcribe(file_path)
    return result["text"]


def extract_audio_from_video(video_path: str) -> str:
    """Extract audio from video and return path to temp audio file."""
    temp_audio = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
    with VideoFileClip(video_path) as video:
        video.audio.write_audiofile(temp_audio.name)
    return temp_audio.name


def process_file(file_path: str) -> str:
    """Process PDF, audio, or video and return text."""
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        return extract_text_from_pdf(file_path)
    elif ext in [".mp3", ".wav", ".m4a"]:
        return transcribe_audio(file_path)
    elif ext in [".mp4", ".mov", ".avi", ".mkv"]:
        audio_path = extract_audio_from_video(file_path)
        return transcribe_audio(audio_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")
