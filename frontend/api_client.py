import requests


def register(base_url: str, username: str, password: str) -> dict:
    """Create a new user account."""
    payload = {"username": username, "password": password}
    response = requests.post(f"{base_url}/auth/register", json=payload, timeout=15)
    response.raise_for_status()
    return response.json()


def login(base_url: str, username: str, password: str) -> dict:
    """Log in and return a JWT token."""
    data = {"username": username, "password": password}
    response = requests.post(f"{base_url}/auth/login", data=data, timeout=15)
    response.raise_for_status()
    return response.json()


def get_me(base_url: str, token: str) -> dict:
    """Return the current user's profile, given a bearer token."""
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{base_url}/auth/me", headers=headers, timeout=15)
    response.raise_for_status()
    return response.json()


def upload_resume(base_url: str, uploaded_file) -> dict:
    """POST a PDF to /resume/upload and return the parsed response."""
    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
    response = requests.post(f"{base_url}/resume/upload", files=files, timeout=30)
    response.raise_for_status()
    return response.json()


def generate_questions(base_url: str, resume_text: str, num_questions: int) -> dict:
    """POST resume text to /interview/questions and return the parsed response."""
    payload = {"resume_text": resume_text, "num_questions": num_questions}
    response = requests.post(
        f"{base_url}/interview/questions",
        json=payload,
        timeout=60,
    )
    response.raise_for_status()
    return response.json()


def evaluate_answer(
    base_url: str,
    question: str,
    user_answer: str,
    resume_text: str,
) -> dict:
    """POST an answer to /interview/evaluate and return the parsed response."""
    payload = {
        "question": question,
        "user_answer": user_answer,
        "resume_text": resume_text,
    }
    response = requests.post(
        f"{base_url}/interview/evaluate",
        json=payload,
        timeout=90,
    )
    response.raise_for_status()
    return response.json()


def transcribe_audio(base_url: str, audio_file) -> dict:
    """POST a recorded audio file to /audio/transcribe and return the transcript."""
    filename = getattr(audio_file, "name", None) or "audio.wav"
    mime_type = getattr(audio_file, "type", None) or "audio/wav"
    files = {"file": (filename, audio_file.getvalue(), mime_type)}
    response = requests.post(
        f"{base_url}/audio/transcribe",
        files=files,
        timeout=90,
    )
    response.raise_for_status()
    return response.json()


def get_dashboard(base_url: str, answers: list[dict]) -> dict:
    """POST answered questions to /analytics/summary and return dashboard metrics."""
    payload = {"answers": answers}
    response = requests.post(
        f"{base_url}/analytics/summary",
        json=payload,
        timeout=30,
    )
    response.raise_for_status()
    return response.json()
