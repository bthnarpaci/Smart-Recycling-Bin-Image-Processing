# P02 - Smart Recycling Bin
## Computer Vision and AI Classification Module
**Istanbul Okan University - Faculty of Engineering and Natural Sciences**<br>
*Engineering Design Course Project*

---

## 📌 Project Overview
This module provides the computer vision, object recognition, waste classification, and user interface components of the **Smart Recycling Bin** project.

The system analyzes waste images from a camera using deep-learning-based computer vision and routes each item to one of four recycling bins or to an "other" waste category:
1. 🟦 **PAPER** - Blue compartment (cardboard, newspapers, pizza boxes, paper cups, etc.)
2. 🟨 **PLASTIC** - Yellow compartment (PET bottles, caps, bags, packaging, etc.)
3. 🟩 **GLASS** - Green compartment (glass bottles, jars, drinking glasses, etc.)
4. ⬛ **METAL** - Gray compartment (drink cans, food tins, foil, etc.)
5. 🟥 **OTHER** - Compartment for non-recyclable or hazardous waste

---

## 🎯 Project Targets and Key Performance Indicators
The project specification defines the following targets:
* **Classification accuracy:** &ge; 90%
* **Sorting response time:** &le; 2.0 seconds
* **Waste separation rate:** &ge; 80%
* **User satisfaction:** &ge; 85%

In the latest model evaluation (1,804 held-out test images), classification accuracy was **74.22%**, the waste separation rate was **72.07%**, and average model inference time was **12.84 ms**. The accuracy and separation targets have not yet been met. Mechanical response time and user satisfaction have not been measured on a physical prototype. See `models/classification_report.md` and `models/metrics.json` for details.

---

## 📊 TACO Dataset Integration
**TACO (Trash Annotations in Context)** annotations and downloaded images are processed from `data\raw\TACO`. This workspace contains 1,500 downloaded images.
- The **60 TACO subcategories** are mapped to the four physical bin compartments in `src/taco_mapper.py`.
- Images can be downloaded and prepared with the multithreaded downloader in `src/dataset_downloader.py`.
- YOLO-format labels (`data/processed/yolo_dataset`) and classification crops (`data/processed/classification_crops`) can be generated automatically.

---

## 🏗️ Project Structure
```text
Smart Recycling Bin Image Processing/
├── data/
│   ├── raw/
│   │   ├── TACO/                   # TACO annotations and source images (optional)
│   │   └── classification_images/  # Labeled photos, one folder per class
│   └── processed/
│       ├── classification_crops/   # Cropped images split into train / val / test
│       └── yolo_dataset/           # YOLO data.yaml and bounding-box labels
├── models/
│   ├── smart_bin_classifier.pth    # Trained MobileNetV3 model weights
│   ├── classification_report.md    # Model results and KPI report
│   └── metrics.json                # Confusion matrix and metric data
├── src/
│   ├── taco_mapper.py              # Maps 60 TACO categories to the bin classes
│   ├── dataset_downloader.py       # Fast, resumable image downloader
│   ├── dataset_preparator.py       # Dataset splitting, YOLO labels, and crops
│   ├── import_trashnet.py          # Imports TrashNet images into class folders
│   ├── import_realwaste.py         # Imports RealWaste images into class folders
│   ├── prepare_custom_dataset.py   # Adds custom photos to dataset splits
│   ├── model.py                    # Lightweight MobileNetV3 classifier
│   ├── bin_controller.py           # Servo motor and LED hardware simulator
│   ├── evaluate.py                 # Accuracy, F1, and confusion-matrix metrics
│   ├── run_evaluation.py           # Runs a full evaluation on the test set
│   └── inference.py                # Image inference and visual overlay pipeline
├── web_app/
│   ├── app.py                      # Flask web server and REST API
│   └── templates/
│       └── index.html              # Touchscreen LCD simulation and web dashboard
├── requirements.txt                # Python dependencies
└── README.md                       # Project documentation
```

---

## 🚀 Quick Start

### 0. Install on another computer (Windows)
After cloning the repository, make sure Python 3.11 is installed. Create a virtual environment and install the dependencies from the project directory:
```powershell
py -3.11 -m venv .venv311
.\.venv311\Scripts\python.exe -m pip install --upgrade pip
.\.venv311\Scripts\python.exe -m pip install -r requirements.txt
```

The trained model file `models\smart_bin_classifier.pth` must be present in the repository. When this file is available, the app can start offline. If it is missing, an internet connection is required to download the pretrained MobileNetV3 weights. Datasets and virtual environments are not included in Git; obtain datasets separately and place them in the locations described below if you plan to train the model or use the sample gallery.

### 1. Start the web application (touchscreen and user interface)
```powershell
.\.venv311\Scripts\python.exe web_app\app.py
```
Open **`http://127.0.0.1:5000`** in your browser to:
- View the **"Please Place the Waste"** touchscreen,
- Classify images from your webcam or uploaded files,
- Try images from the TACO test gallery with one click,
- View the bin-door animation and hardware signals for the selected compartment.

### 2. Download more images from the TACO dataset
Copy the TACO annotation file to `data\raw\TACO\annotations.json`. Download the images into the same TACO folder in the project:
```powershell
New-Item -ItemType Directory -Force data\raw\TACO
Copy-Item "$env:USERPROFILE\OneDrive\Masaüstü\TACO-master\data\annotations.json" data\raw\TACO\annotations.json
.\.venv311\Scripts\python.exe src\dataset_downloader.py --annotations data\raw\TACO\annotations.json --output_dir data\raw\TACO --workers 8
```

### 3. Prepare the dataset (YOLO labels and crops)
```powershell
.\.venv311\Scripts\python.exe src\dataset_preparator.py
```

### 4. Add your own photos to the dataset
Whenever possible, include a single waste item in each photo. Assign it to the correct class and use varied objects, angles, backgrounds, and lighting conditions. Avoid placing similar photos of the same object in multiple classes.

Add photos to the following folders:
```text
data\raw\classification_images\PAPER
data\raw\classification_images\PLASTIC
data\raw\classification_images\GLASS
data\raw\classification_images\METAL
data\raw\classification_images\OTHER
```

As a starting point, aim for at least 300 distinct photos per class. The script splits each class into approximately 70% training, 15% validation, and 15% test data. Each image file is used only once. Generated `custom_` files are updated on subsequent runs; other dataset files are preserved.

```powershell
.\.venv311\Scripts\python.exe src\prepare_custom_dataset.py
```

### 5. Add the TrashNet dataset
Place the `trashnet-master\data\dataset-resized.zip` archive in a folder next to the project directory. The importer maps `cardboard` to `PAPER` and `trash` to `OTHER`, and imports the images into the `PAPER`, `PLASTIC`, `GLASS`, `METAL`, and `OTHER` class folders. Since TrashNet's `trash` class may contain mixed materials, review its labels.

```powershell
.\.venv311\Scripts\python.exe src\import_trashnet.py
.\.venv311\Scripts\python.exe src\prepare_custom_dataset.py
```

### 6. Add the RealWaste dataset
Place the RealWaste folder at `realwaste-main\RealWaste` next to the project directory. The class mapping is: `Cardboard` and `Paper` → `PAPER`; `Plastic` → `PLASTIC`; `Glass` → `GLASS`; `Metal` → `METAL`; and `Food Organics`, `Miscellaneous Trash`, `Textile Trash`, and `Vegetation` → `OTHER`. Review this mapping against local recycling rules.

RealWaste is licensed under CC BY-NC-SA 4.0. Provide attribution and comply with its non-commercial use and share-alike requirements. Check the license obligations before sharing models or weights trained on this dataset.

Citation: Single, S., Iranmanesh, S., & Raad, R. (2023). *RealWaste: A Novel Real-Life Data Set for Landfill Waste Classification Using Deep Learning*. Information, 14(12), 633. https://doi.org/10.3390/info14120633

```powershell
.\.venv311\Scripts\python.exe src\import_realwaste.py
.\.venv311\Scripts\python.exe src\prepare_custom_dataset.py
```

### 7. Retrain the model
```powershell
.\.venv311\Scripts\python.exe -u src\train.py --epochs 8
```
To continue training from the current best checkpoint, use `--resume`:
```powershell
.\.venv311\Scripts\python.exe -u src\train.py --resume --epochs 6 --lr 0.0001
```

### 8. Generate a test-set evaluation report
```powershell
.\.venv311\Scripts\python.exe src\run_evaluation.py
```

Training and dataset-preparation scripts resolve data and model paths relative to the project directory, not to a particular user's home directory. TACO splitting considers image-level class distribution. The final training report is generated using the best weights selected on the validation set.

---

## 🔌 Hardware and Mechatronics Integration (Arduino / ESP32)
`src/bin_controller.py` converts image-classification results into servo motor and LED signals:
- **PAPER servo (pin 9):** opens to 90°, blue LED
- **PLASTIC servo (pin 10):** opens to 90°, yellow LED
- **GLASS servo (pin 11):** opens to 90°, green LED
- **METAL servo (pin 12):** opens to 90°, gray/red LED
- Optionally, JSON commands can be sent directly to a microcontroller over USB/serial (`simulation_mode=False`).
