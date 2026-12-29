
import os
import cv2
import torch

from pathlib import Path
from basicsr.archs.rrdbnet_arch import RRDBNet
from realesrgan import RealESRGANer


# Project directories
PROJECT_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    PROJECT_DIR
    / "models"
    / "realesrgan"
    / "RealESRGAN_x4plus.pth"
)

OUTPUT_DIR = PROJECT_DIR / "output"


class ImageEnhancer:

    def __init__(self, tile=128):

        self.device = torch.device("cpu")
        self.tile = tile

        # Check model file
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"AI model not found: {MODEL_PATH}"
            )

        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        print("Initializing Real-ESRGAN...")
        print("Device: CPU")
        print("Loading AI model...")

        # Define Real-ESRGAN architecture
        model = RRDBNet(
            num_in_ch=3,
            num_out_ch=3,
            num_feat=64,
            num_block=23,
            num_grow_ch=32,
            scale=4
        )

        # Initialize enhancement engine
        self.upsampler = RealESRGANer(
            scale=4,
            model_path=str(MODEL_PATH),
            model=model,
            tile=self.tile,
            tile_pad=10,
            pre_pad=0,
            half=False,
            device=self.device
        )

        print("Real-ESRGAN loaded successfully!")

    def enhance(self, input_path, output_path=None):

        input_path = Path(input_path)

        if not input_path.exists():
            raise FileNotFoundError(
                f"Input image not found: {input_path}"
            )

        # Generate output filename
        if output_path is None:
            output_path = (
                OUTPUT_DIR /
                f"{input_path.stem}_enhanced.png"
            )
        else:
            output_path = Path(output_path)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        print(f"\nProcessing: {input_path.name}")

        # Read original image
        image = cv2.imread(str(input_path), cv2.IMREAD_COLOR)

        if image is None:
            raise ValueError(
                "Unable to read input image."
            )

        print("Original dimensions:", image.shape[1], "x", image.shape[0])

        # Perform AI enhancement
        print("Enhancing image... Please wait.")

        with torch.inference_mode():
            output, _ = self.upsampler.enhance(
                image,
                outscale=4
            )

        # Save enhanced image
        success = cv2.imwrite(
            str(output_path),
            output
        )

        if not success:
            raise RuntimeError(
                "Failed to save enhanced image."
            )

        print("\nEnhancement completed!")
        print("Output dimensions:", output.shape[1], "x", output.shape[0])
        print("Saved to:", output_path)

        return str(output_path)


def enhance_image(input_path, output_path=None):

    enhancer = ImageEnhancer(tile=128)

    return enhancer.enhance(
        input_path,
        output_path
    )


if __name__ == "__main__":

    print("AI Enhance Studio - Image Engine")

    test_image = PROJECT_DIR / "temp" / "input.jpg"

    try:
        enhancer = ImageEnhancer(tile=128)
        enhancer.enhance(test_image)

    except Exception as error:
        print("\nERROR:", error)
