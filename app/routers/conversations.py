

from django.contrib.admin import models


ALLOWED_EXTENSIONS = {
    ".mp3",
    ".wav",
    ".m4a",
    "flac",
}

MAX_FILE_SIZE = 25*1024*1024

@router.post("/upload")
def upload_conversation(
    lead_id: int = FORM(...),
    meeting_title: str = FORM(...),
    audio: UploadFile = FILE(...),
    db: Session = Depends(get_db)
):
    lead = db.get(models.Lead, lead_id)

    extension = Path(audio.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    conversation_id = None

    filename = f"{lead_id}_{os.urandom(8).hex()}{extension}"

    file_path =UPLOAD_DIR / filename

    try:
        size = 0

        with open(file_path, "wb") as buffer:
            while True:
                chunk = audio.file.read(1024*1024)
                if not chunk:
                    break
                size += len(chunk)
                if size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=400,
                        detail=f"File size exceeds the maximum limit of {MAX_FILE_SIZE/(1024*1024)} MB"
                    )
                buffer.write(chunk)
        
        conversation = Conversation(
            lead_id=lead_id,
            meeting_title=meeting_title,
            audio_file_path=str(file_path),
            status="uploaded"
        )

        db.add(conversation)
        db.commit()

        db.refresh(conversation)

        conversation_id = conversation.id

        return {
            "message": "File uploaded successfully",
            "conversation_id": conversation_id,
            "lead_id": lead_id,
            "meeting_title": meeting_title,
            "status": "uploaded"
        }
    except: pass


@router.post("/{conversation_id}/transcribe")
def transcribe_conversation(
    conversation_id: int,
    db: Session = Depends(get_db)
):
    conversation = db.get(Conversation, conversation_id)

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    transcript = transcribe_audio(conversation.audio_file_path)

    conversation.transcript = transcript
    conversation.status = "transcribed"

    db.commit()

    return {
        "message": "Transcription completed successfully",
        "conversation_id": conversation_id,
        "transcript": transcript,
        "status": "transcribed"
    }