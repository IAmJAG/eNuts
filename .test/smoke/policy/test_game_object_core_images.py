# ==================================================================================
from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter

# ==================================================================================
import cv2
import torch

# ==================================================================================
from fluxCore.policy.gameObject import GameObjectCore
from fluxCore.policy.transformers import letterBox

# ==================================================================================
IMAGE_DIR = Path(r"D:\images\lordnine")
OUTPUT_DIR = IMAGE_DIR / "detections"

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}

TARGET_WIDTH = 640
TARGET_HEIGHT = 384

CONFIDENCE_THRESHOLD = 0.25
IOU_THRESHOLD = 0.45


# ==================================================================================
def processImage(
    detector: GameObjectCore,
    imagePath: Path,
    device: torch.device,
) -> int:
    frame = cv2.imread(str(imagePath), cv2.IMREAD_COLOR)

    if frame is None:
        print(f"[SKIP] Unable to read: {imagePath.name}")
        return 0

    originalHeight, originalWidth = frame.shape[:2]

    # BGR -> RGB, HWC -> BCHW.
    image = (
        torch.from_numpy(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        .permute(2, 0, 1)
        .unsqueeze(0)
        .to(device)
    )

    # Resize and letterbox.
    batch = letterBox(
        image,
        targetWidth=TARGET_WIDTH,
        targetHeight=TARGET_HEIGHT,
    )

    # Inference.
    start = perf_counter()
    detections = detector.infer(batch)[0]
    inferenceTime = (perf_counter() - start) * 1000

    # Reconstruct letterbox geometry.
    scale = min(
        TARGET_WIDTH / originalWidth,
        TARGET_HEIGHT / originalHeight,
    )

    resizedWidth = round(originalWidth * scale)
    resizedHeight = round(originalHeight * scale)

    padLeft = (TARGET_WIDTH - resizedWidth) // 2
    padTop = (TARGET_HEIGHT - resizedHeight) // 2

    # Collect candidates by class.
    candidates = {}

    for detection in detections:
        scores = detection.score
        classId = int(scores.argmax().item())
        confidence = float(scores[classId].item())

        if confidence < CONFIDENCE_THRESHOLD:
            continue

        x1, y1, x2, y2 = detection.box.tolist()

        # Restore original image coordinates.
        x1 = (x1 - padLeft) / scale
        y1 = (y1 - padTop) / scale
        x2 = (x2 - padLeft) / scale
        y2 = (y2 - padTop) / scale

        x1 = max(0, min(int(round(x1)), originalWidth - 1))
        y1 = max(0, min(int(round(y1)), originalHeight - 1))
        x2 = max(0, min(int(round(x2)), originalWidth - 1))
        y2 = max(0, min(int(round(y2)), originalHeight - 1))

        if x2 <= x1 or y2 <= y1:
            continue

        candidates.setdefault(classId, []).append(
            ([x1, y1, x2 - x1, y2 - y1], confidence)
        )

    # Class-aware NMS and annotation.
    resultCount = 0

    for classId, items in candidates.items():
        boxes = [item[0] for item in items]
        confidences = [item[1] for item in items]

        indices = cv2.dnn.NMSBoxes(
            boxes,
            confidences,
            CONFIDENCE_THRESHOLD,
            IOU_THRESHOLD,
        )

        for index in indices:
            index = int(index)
            x, y, width, height = boxes[index]
            confidence = confidences[index]

            cv2.rectangle(
                frame,
                (x, y),
                (x + width, y + height),
                (0, 255, 0),
                2,
            )

            label = f"Class {classId}: {confidence:.2f}"

            cv2.putText(
                frame,
                label,
                (x, max(y - 8, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 0),
                2,
            )

            resultCount += 1

    # Save annotated image.
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    outputPath = OUTPUT_DIR / f"{imagePath.stem}_detected.png"

    if not cv2.imwrite(str(outputPath), frame):
        raise IOError(f"Unable to save image: {outputPath}")

    print(
        f"[OK] {imagePath.name}: "
        f"{resultCount} detections | "
        f"{inferenceTime:.2f} ms | "
        f"{outputPath.name}"
    )

    return resultCount


# ==================================================================================
def main():
    parser = ArgumentParser(description="GameObjectCore image inference test")

    parser.add_argument(
        "--weights",
        default="yolo26n.pt",
        help="YOLO model identifier or GameObjectCore checkpoint",
    )

    parser.add_argument(
        "--device",
        default="cuda:0",
        help="Inference device (cuda:0 or cpu)",
    )

    parser.add_argument(
        "--images",
        type=Path,
        default=IMAGE_DIR,
        help="Image directory",
    )

    args = parser.parse_args()

    device = torch.device(args.device)

    if device.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA is not available")

    if not args.images.is_dir():
        raise FileNotFoundError(f"Image directory not found: {args.images}")

    imagePaths = sorted(
        path
        for path in args.images.iterdir()
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    )

    if not imagePaths:
        print(f"No supported images found in {args.images}")
        return

    print(f"Device: {device}")
    print(f"Images: {len(imagePaths)}")
    print(f"Weights: {args.weights}")

    detector = GameObjectCore(
        weights=args.weights,
        device=device,
    )

    print(f"Classes: {detector.classes}")
    print("-" * 70)

    totalDetections = 0
    successfulImages = 0

    for imagePath in imagePaths:
        try:
            totalDetections += processImage(
                detector,
                imagePath,
                device,
            )
            successfulImages += 1

        except Exception as exc:
            print(f"[ERROR] {imagePath.name}: {exc}")

    print("-" * 70)
    print(f"Processed: {successfulImages}/{len(imagePaths)}")
    print(f"Total detections: {totalDetections}")
    print(f"Output: {OUTPUT_DIR}")


# ==================================================================================
if __name__ == "__main__":
    main()
