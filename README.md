# AI Enhance Studio

A Python desktop application for enhancing images using the **Real-ESRGAN x4plus** deep-learning model.

The application uses a Tkinter graphical interface and performs image enhancement locally on the computer.

## Features

- Desktop GUI with a dark interface.
- AI-powered image enhancement using Real-ESRGAN x4plus.
- 4× image upscaling.
- Tiled processing to handle larger images.
- CPU-based inference.
- Enhanced image output in PNG format.

## Technology Stack

- Python 3.11
- Tkinter
- PyTorch
- Torchvision
- Real-ESRGAN
- BasicSR
- OpenCV
- Pillow

## Project Structure

```text
AI-Enhance-Studio/
│
├── engine/
│   └── image_enhancer.py
│
├── gui/
│   ├── app.py
│   └── __init__.py
│
├── models/
│   └── realesrgan/
│       └── RealESRGAN_x4plus.pth
│
├── output/
├── temp/
├── logs/
│
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

**Note:** Model weights and generated output files are not included in the Git repository.

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI-Enhance-Studio
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Add the pretrained model

Place the pretrained model file in:

```text
models/realesrgan/RealESRGAN_x4plus.pth
```

The model weights are not stored in this repository.

### 6. Run the application

```bash
python main.py
```

## BasicSR Compatibility Note

During development, a compatibility issue was encountered with the installed BasicSR and Torchvision versions.

The following file required a manual import adjustment:

```text
venv/Lib/site-packages/basicsr/data/degradations.py
```

Change:

```python
from torchvision.transforms.functional_tensor import rgb_to_grayscale
```

To:

```python
from torchvision.transforms.functional import rgb_to_grayscale
```

This workaround was required in the development environment. A fresh installation should be tested to confirm whether it is still necessary.

## Current Limitations

- Image enhancement uses CPU inference and can take time.
- The pretrained model performs inference; it does not train on user images.
- AI enhancement can generate plausible image details rather than recover the exact original details.

## Project Status

The core image-enhancement workflow and desktop GUI are implemented. Additional features and improvements are planned.

## Author

Developed as a Python and deep-learning desktop application project.
