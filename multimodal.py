import base64
import os

from mistralai.client import Mistral


def get_client():
    return Mistral(api_key=os.environ["MISTRAL_API_KEY"])


def message_text(response):
    content = response.choices[0].message.content
    if isinstance(content, str):
        return content
    return "".join(part.get("text", "") for part in content if isinstance(part, dict))


def transcribe_image(data: bytes, content_type: str) -> str:
    mime_type = content_type if content_type.startswith("image/") else "image/jpeg"
    encoded = base64.b64encode(data).decode("ascii")
    response = get_client().chat.complete(
        model="mistral-small-latest",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "Transcris fidèlement l’exercice et le texte visibles sur cette image. Si l’image est illisible, dis-le. Ne résous pas l’exercice et n’ajoute aucun commentaire.",
                    },
                    {"type": "image_url", "image_url": f"data:{mime_type};base64,{encoded}"},
                ],
            }
        ],
    )
    return message_text(response)


def transcribe_audio(data: bytes) -> str:
    encoded = base64.b64encode(data).decode("ascii")
    response = get_client().chat.complete(
        model="voxtral-small-latest",
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "input_audio", "input_audio": encoded},
                    {
                        "type": "text",
                        "text": "Transcris fidèlement la question de l’élève en français. Ne réponds pas à la question et n’ajoute aucun commentaire.",
                    },
                ],
            }
        ],
    )
    return message_text(response)
