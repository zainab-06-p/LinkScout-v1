import os
import sys
from pathlib import Path

MODEL_IDS = [
    "j-hartmann/emotion-english-distilroberta-base",
    "dslim/bert-base-NER",
    "hamzab/roberta-fake-news-classification",
    "openai/clip-vit-base-patch32",
    "umm-maybe/AI-image-detector",
]

OUT_DIR = Path(__file__).resolve().parent / "models_cache"


def ensure_dir(p: Path):
    p.mkdir(parents=True, exist_ok=True)


def download_model(model_id: str, out_dir: Path):
    from transformers import AutoTokenizer, AutoModel, AutoConfig, AutoModelForSequenceClassification, CLIPProcessor, CLIPModel
    from transformers import logging
    logging.set_verbosity_error()

    safe_name = model_id.replace('/', '_')
    target = out_dir / safe_name
    ensure_dir(target)

    print(f"\nDownloading {model_id} -> {target}...")

    try:
        # Try tokenizer + model for text models
        try:
            tok = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
            tok.save_pretrained(target)
            print(f"  Tokenizer saved")
        except Exception:
            # some models (CLIP) don't have tokenizers
            pass

        # Try CLIP-specific load
        try:
            clip_model = CLIPModel.from_pretrained(model_id)
            clip_model.save_pretrained(target)  # type: ignore
            try:
                proc = CLIPProcessor.from_pretrained(model_id)
                proc.save_pretrained(target)
            except Exception:
                pass
            print(f"  CLIP model saved")
            return True
        except Exception:
            pass

        # Try sequence classification or generic model
        try:
            m = AutoModelForSequenceClassification.from_pretrained(model_id)
            m.save_pretrained(target)
            print(f"  Sequence classification model saved")
            return True
        except Exception:
            pass

        try:
            m2 = AutoModel.from_pretrained(model_id)
            m2.save_pretrained(target)
            print(f"  Generic model saved")
            return True
        except Exception as e:
            print(f"  Failed to download model: {e}")
            return False

    except Exception as e:
        print(f"  ERROR downloading {model_id}: {e}")
        return False


def main():
    ensure_dir(OUT_DIR)

    print(f"Models will be cached under: {OUT_DIR}\n")

    successes = []
    failures = []

    for mid in MODEL_IDS:
        ok = download_model(mid, OUT_DIR)
        if ok:
            successes.append(mid)
        else:
            failures.append(mid)

    print("\nDownload summary:")
    print(f"  Successful: {len(successes)}")
    for s in successes:
        print(f"    - {s}")
    print(f"  Failed: {len(failures)}")
    for f in failures:
        print(f"    - {f}")

    if failures:
        print("\nNote: failed downloads may be due to network restrictions, model name typos, or private models.")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nInterrupted by user')
        sys.exit(1)
