#!/usr/bin/env bash
echo "Downloading YOLOv8n weights using ultralytics (model will be saved in ~/.cache/ultralytics by default)"
python - <<'PY'
try:
    from ultralytics import YOLO
    model = YOLO('yolov8n.pt')  # this will download weights if not present
    print('Downloaded YOLOv8n')
except Exception as e:
    print('Error or ultralytics not installed:', e)
PY
