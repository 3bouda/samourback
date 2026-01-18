from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from transformers import BlipProcessor, BlipForConditionalGeneration
from PIL import Image
import io
import re
import torch  # optional but useful for device

app = FastAPI(title="Image Captioning API", description="Local BLIP-based image-to-text service")

# Very permissive CORS (fine for local/dev; restrict in production!)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],           # ← change to your Angular frontend URL in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model & processor once at startup (best practice!)
# Use use_fast=True → silences warning + faster preprocessing
processor = BlipProcessor.from_pretrained(
    "Salesforce/blip-image-captioning-base",
    use_fast=True  # ← this is the key line!
)

# Optional: move to GPU if available (big speed boost!)
device = "cuda" if torch.cuda.is_available() else "cpu"
model = BlipForConditionalGeneration.from_pretrained(
    "Salesforce/blip-image-captioning-base",
    torch_dtype=torch.float16 if device == "cuda" else torch.float32,  # half-precision on GPU
).to(device)

# Optional: compile for extra speed (PyTorch 2.0+)
if device == "cuda":
    model = torch.compile(model)  # can give 10-30% speedup

def extract_keywords(caption: str):
    words = re.findall(r"\b[a-zA-Z]{4,}\b", caption.lower())
    stopwords = {"with", "this", "that", "from", "there", "where", "while", "and", "the", "for"}
    return list(set(w for w in words if w not in stopwords))[:8]  # limit to top 8, looks cleaner

@app.post("/analyze")
async def analyze_image(image: UploadFile = File(...)):
    # Basic validation
    if not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File is not an image")

    try:
        image_bytes = await image.read()
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid image: {str(e)}")

    # Move to device if needed
    inputs = processor(images=img, return_tensors="pt").to(device)

    # Generate → adjust params for better quality/speed
    out = model.generate(
        **inputs,
        max_new_tokens=50,          # increased a bit (original 40 was fine)
        num_beams=3,                # beam search → better quality
        early_stopping=True,
        do_sample=False             # deterministic
    )

    caption = processor.decode(out[0], skip_special_tokens=True).strip()

    labels = extract_keywords(caption)

    return {
        "caption": caption,
        "labels": labels,
        "model": "blip-base",
        "device": device
    }

# Optional root route for testing
@app.get("/")
def root():
    return {"message": "Image Captioning API is running! 🚀 POST to /analyze"}
