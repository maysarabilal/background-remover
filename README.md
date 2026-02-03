
```markdown
# Background Remover (High-Quality, Local, Python)

A simple high-quality background remover using [`rembg`](https://github.com/danielgatis/rembg) with the `isnet-general-use` model.  
Supports:

- Single image or batch folder
- Transparent or white background
- Optional resize for speed vs. quality tradeoff

> Runs fully on your machine. No cloud upload.

---

## Repository

- Name: `background-remover`
- Main script: `bg_remover.py`

---

## Requirements

- **OS:** Windows 10/11
- **Python:** **3.11** (recommended and tested)

Other Python versions (especially 3.12+) may not be fully supported by `rembg` and `onnxruntime`, and can cause installation issues or dependency conflicts. [web:22][web:25]

If you are currently using a different Python version, you should either:

1. Install **Python 3.11** side-by-side and create a virtual environment with it (recommended), or  
2. Uninstall the old Python version and install **Python 3.11** as your main Python.

---

## Installation

### 1. Clone or download

```bash
git clone https://github.com/maysarabilal/background-remover.git
cd background-remover
```

Or just copy `bg_remover.py` and `README.md` into a folder.

### 2. Create & activate a virtual environment (Python 3.11)

Make sure `py -3.11` works on your system. Then:

```bash
py -3.11 -m venv .venv
.\.venv\Scripts\activate
```

You should see `(.venv)` at the beginning of the command line.

### 3. Install dependencies

CPU-only (recommended for most users, no CUDA errors):

```bash
python -m pip install --upgrade pip
pip install rembg==2.0.72
pip install onnxruntime
pip install pillow
```

GPU (optional, advanced users only):

```bash
pip install rembg==2.0.72
pip install onnxruntime-gpu
pip install pillow
```

> If your CUDA / GPU environment is not properly configured, `onnxruntime-gpu` may print CUDA DLL errors and then fall back to CPU.  
> To remove these warnings completely, uninstall the GPU runtime and install the CPU version instead:

```bash
pip uninstall -y onnxruntime-gpu
pip install onnxruntime
```

[web:23][web:22][web:29]

---

## Usage

### Single image

```bash
python bg_remover.py path\to\input.jpg path\to\output.png
```

- Use `.png` for **transparent background** (lossless).
- Use `.jpg` / `.jpeg` for **white background** (high-quality JPEG).

The script will ask you:

1. **Mode**

   - ` [ppl-ai-file-upload.s3.amazonaws](https://ppl-ai-file-upload.s3.amazonaws.com/web/direct-files/attachments/104295607/e052cef8-0cfb-4cde-9605-35fa94114e33/remove_background_pro.py)` Single image  
   - ` [ppl-ai-file-upload.s3.amazonaws](https://ppl-ai-file-upload.s3.amazonaws.com/web/direct-files/attachments/images/104295607/f87213a5-03a6-4370-8aca-73b27ef62fcf/image.jpg)` Batch folder

2. **Device**

   - ` [ppl-ai-file-upload.s3.amazonaws](https://ppl-ai-file-upload.s3.amazonaws.com/web/direct-files/attachments/104295607/e052cef8-0cfb-4cde-9605-35fa94114e33/remove_background_pro.py)` GPU (if available via `onnxruntime-gpu`)  
   - ` [ppl-ai-file-upload.s3.amazonaws](https://ppl-ai-file-upload.s3.amazonaws.com/web/direct-files/attachments/images/104295607/f87213a5-03a6-4370-8aca-73b27ef62fcf/image.jpg)` CPU  

   > This choice is for UI only. The actual backend is controlled by `onnxruntime` / `onnxruntime-gpu`.

3. **Background**

   - Add white background? (`y` / `n`)

4. **Size**

   - Keep original size (maximum quality)? (`y` / `n`)  
   - If `n`, you can enter a max dimension (e.g. `4000`) for faster processing while keeping good quality.

---

### Batch folder

```bash
python bg_remover.py path\to\input_folder path\to\output_folder
```

- All images in `input_folder` (and subfolders) with extensions:

  - `.jpg`, `.jpeg`, `.png`, `.webp`, `.bmp`, `.tiff`

- The folder structure is preserved inside `output_folder`.
- Output format:

  - `.png` if transparent background is selected.
  - `.jpg` if white background is selected.

You will see progress like:

- `[INFO] Found N images. Starting batch processing...`
- For each image:
  - `[STEP 1/3] Removing background...`
  - `[STEP 2/3] Refining edges...`
  - `[STEP 3/3] Adding white background...` or `Keeping transparent background...`
  - `[DONE] Saved: ...`

---

## Typical issues & solutions

### 1. `ModuleNotFoundError: No module named 'rembg'` (or `onnxruntime`, `PIL`)

- Make sure your virtual environment is active:

  ```bash
  .\.venv\Scripts\activate
  ```

- Reinstall dependencies:

  ```bash
  pip install rembg==2.0.72 onnxruntime pillow
  ```

### 2. CUDA / GPU DLL errors (e.g. `cublasLt64_12.dll` missing)

- This means the CUDA GPU runtime is not properly installed on your system. [web:23]  
- `onnxruntime-gpu` will try to use CUDA, fail, and then fall back to CPU.  
- To avoid these warnings entirely, switch to the CPU package:

  ```bash
  pip uninstall -y onnxruntime-gpu
  pip install onnxruntime
  ```

[web:22][web:29]

### 3. Cannot install `rembg` on Python 3.12+ or other versions

- `rembg` may not support the very latest Python versions immediately. [web:22][web:25]  
- Recommended approach:

  1. Install **Python 3.11**.
  2. Create a virtual environment with 3.11:

     ```bash
     py -3.11 -m venv .venv
     .\.venv\Scripts\activate
     ```

  3. Install dependencies inside that environment:

     ```bash
     pip install rembg==2.0.72 onnxruntime pillow
     ```

---

## Model & quality

- Uses the `isnet-general-use` model from the official `rembg` project, which offers high-quality foreground extraction and accurate edges. [web:22][web:25]  
- Edges are refined using a light alpha Gaussian blur for smoother transitions between subject and background.
- PNG output uses `compress_level=0` for maximum quality (no extra compression).
- JPEG output uses `quality=100` and `subsampling=0` for the best possible visual quality.

---

## Development notes

- Main script: `bg_remover.py`
- Designed to be minimal and easy to run from the command line.
- Feel free to fork and adapt for GUIs or integrations into larger pipelines.

---

## Author

Created by **Maysara Bilal (@maysarabilal)**.

---

## License

This script is a thin wrapper around [`rembg`](https://github.com/danielgatis/rembg).  
Please refer to the `rembg` license for usage in commercial projects.