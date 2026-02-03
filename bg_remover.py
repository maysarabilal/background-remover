#!/usr/bin/env python3
import sys
from rembg import remove, new_session
from PIL import Image, ImageFilter
from pathlib import Path
from typing import Optional


MODEL_NAME = "isnet-general-use"


def refine_edges(image: Image.Image, blur_radius: float = 1.5) -> Image.Image:
    """Smooth edges using a light alpha Gaussian blur."""
    img = image.convert("RGBA")
    r, g, b, a = img.split()
    a = a.filter(ImageFilter.GaussianBlur(radius=blur_radius))
    img = Image.merge("RGBA", (r, g, b, a))
    return img


def add_white_background(image: Image.Image) -> Image.Image:
    """Add a solid white background behind the subject."""
    image = image.convert("RGBA")
    bg = Image.new("RGBA", image.size, (255, 255, 255, 255))
    bg.paste(image, mask=image.split()[3])
    return bg.convert("RGB")


def choose_mode() -> str:
    print("\nSelect mode:")
    print("[1] Single image")
    print("[2] Batch folder")
    while True:
        choice = input("Enter 1 or 2: ").strip()
        if choice in ("1", "2"):
            return choice
        print("Invalid choice, please try again.")


def choose_device() -> str:
    """
    Logical choice only for UI.
    Actual backend is onnxruntime / onnxruntime-gpu.
    """
    while True:
        choice = input(
            "Use [1] GPU (if available) or [2] CPU? (1/2): "
        ).strip()
        if choice == "1":
            return "cuda"
        if choice == "2":
            return "cpu"
        print("Invalid choice, please try again.")


def ask_white_bg() -> bool:
    ans = input("Add white background? (y/n): ").strip().lower()
    return ans == "y"


def ask_size() -> Optional[int]:
    ans = input("Keep original size (max quality)? (y/n): ").strip().lower()
    if ans == "y":
        return None
    try:
        max_size = int(input("Max dimension (e.g. 4000): ").strip())
        return max_size
    except ValueError:
        print("Invalid value, using original size.")
        return None


def create_session(device: str):
    print(f"\n[MODEL] Loading '{MODEL_NAME}' (selection: {device.upper()})...")
    print("If GPU runtime is not configured, it will automatically fall back to CPU.\n")
    try:
        session = new_session(model_name=MODEL_NAME)
    except Exception as e:
        # Common case: missing CUDA DLLs -> fallback info
        print("[WARNING] Could not initialize GPU runtime.")
        print("          ONNXRuntime will run on CPU instead.")
        print(f"          Details: {e}\n")
        session = new_session(model_name=MODEL_NAME)
    return session


def process_one_image(
    input_path: Path,
    output_path: Path,
    session,
    blur_radius: float,
    white_bg: bool,
    max_size: Optional[int],
):
    print(f"\n[INPUT] {input_path}")

    with Image.open(input_path) as img:
        img = img.convert("RGBA")

        if max_size is not None:
            img.thumbnail((max_size, max_size), Image.LANCZOS)

        print("[STEP 1/3] Removing background...")
        result = remove(img, session=session)

        print("[STEP 2/3] Refining edges...")
        result = refine_edges(result, blur_radius=blur_radius)

        if white_bg:
            print("[STEP 3/3] Adding white background...")
            result = add_white_background(result)
            out_format = "JPEG"
        else:
            print("[STEP 3/3] Keeping transparent background...")
            out_format = "PNG"

        output_path.parent.mkdir(parents=True, exist_ok=True)

        save_params = {}
        if out_format == "JPEG":
            save_params["quality"] = 100
            save_params["subsampling"] = 0
        else:
            save_params["compress_level"] = 0

        result.save(output_path, format=out_format, **save_params)
        print(f"[DONE] Saved: {output_path} ({out_format})")


def build_output_path_for_batch(
    input_file: Path,
    input_root: Path,
    output_root: Path,
    white_bg: bool,
) -> Path:
    rel = input_file.relative_to(input_root)
    if white_bg:
        new_name = rel.with_suffix(".jpg")
    else:
        new_name = rel.with_suffix(".png")
    return output_root / new_name


def main():
    if len(sys.argv) < 3:
        print("Usage:")
        print("  Single image:")
        print("    python bg_remover.py input.jpg output.png")
        print("  Folder (batch):")
        print("    python bg_remover.py input_folder output_folder")
        sys.exit(1)

    input_arg = Path(sys.argv[1])
    output_arg = Path(sys.argv[2])

    if not input_arg.exists():
        print(f"[ERROR] Input path does not exist: {input_arg}")
        sys.exit(1)

    mode = "1" if input_arg.is_file() else "2"

    if input_arg.is_file():
        user_mode = choose_mode()
        mode = user_mode

    device = choose_device()
    print(f"[DEVICE] Selected: {device.upper()}")

    white_bg = ask_white_bg()
    max_size = ask_size()
    blur_radius = 1.5

    session = create_session(device=device)

    if mode == "1":
        if input_arg.is_dir():
            print("[ERROR] You selected single-image mode but provided a folder.")
            sys.exit(1)

        output_path = output_arg
        process_one_image(
            input_path=input_arg,
            output_path=output_path,
            session=session,
            blur_radius=blur_radius,
            white_bg=white_bg,
            max_size=max_size,
        )
    else:
        if not input_arg.is_dir():
            print("[ERROR] You selected batch-folder mode but provided a file.")
            sys.exit(1)

        input_root = input_arg
        output_root = output_arg

        exts = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff"}
        files = [p for p in input_root.rglob("*") if p.suffix.lower() in exts]

        if not files:
            print("[WARN] No images found in input folder.")
            sys.exit(0)

        print(f"\n[INFO] Found {len(files)} images. Starting batch processing...\n")

        for idx, f in enumerate(files, start=1):
            out_path = build_output_path_for_batch(
                input_file=f,
                input_root=input_root,
                output_root=output_root,
                white_bg=white_bg,
            )
            print(f"===== ({idx}/{len(files)}) =====")
            process_one_image(
                input_path=f,
                output_path=out_path,
                session=session,
                blur_radius=blur_radius,
                white_bg=white_bg,
                max_size=max_size,
            )

        print("\n[FINISHED] All images processed.")


if __name__ == "__main__":
    main()
