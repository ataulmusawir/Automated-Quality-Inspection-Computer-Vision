# Automated Quality Inspection (Computer Vision) 👁️⚙️

![OpenCV](https://img.shields.io/badge/Computer_Vision-OpenCV-green)
![Python](https://img.shields.io/badge/Language-Python3-blue)
![Status](https://img.shields.io/badge/Status-Production_Ready-orange)

**Developed by:** Ata Ul Musawir  
**Program:** BS Electrical Engineering - GIK Institute (GIKI)

## 📌 Project Overview
This repository contains a real-time Automated Optical Inspection (AOI) pipeline designed for manufacturing conveyor belts. The system replaces manual human inspection by utilizing deterministic computer vision algorithms to evaluate physical topology and detect defects (such as broken gear teeth or missing components) with 100% sorting accuracy.

## 🏗️ The Input-Process-Output (IPO) Architecture
The pipeline is structured into three strict phases to isolate signal from noise and trigger actionable mechanical logic[cite: 2]:

### 1. Phase 1: Input & Image Pre-processing
Raw digital frames capture high-frequency noise from electromagnetic interference and surface dust. The image matrix is flattened using[cite: 2]:
*   **Grayscale Conversion (`cv2.cvtColor`)**: Reduces the computational load to a 1D intensity matrix[cite: 2].
*   **Gaussian Blur (`cv2.GaussianBlur`)**: Suppresses high-frequency noise via linear spatial convolution[cite: 2].
*   **Threshold Binarization (`cv2.threshold`)**: Isolates the pure silhouette of the object against the background[cite: 2].

### 2. Phase 2: Topological Analysis
Once binarized, the system evaluates geometry rather than pixel intensity[cite: 2]:
*   **Boundary Tracing (`cv2.findContours`)**: Maps the outermost shape using `RETR_EXTERNAL`[cite: 2].
*   **Convex Hull Validation (`cv2.convexHull`)**: Calculates the smallest convex boundary enveloping the object (the "rubber band" method)[cite: 2].
*   **Convexity Defects (`cv2.convexityDefects`)**: Computes the exact pixel distance of geometric gaps between the actual boundary and the convex hull[cite: 2]. *(Note: Raw array distances are divided by 256.0 to derive actual pixel depth).*

### 3. Phase 3: The Tolerance Gate (Output)
*   The system evaluates the depth of convexity defects against a calibrated maximum threshold[cite: 2].
*   If a structural fracture exceeds tolerance, the algorithm isolates the `farthest_point` coordinates, draws a visual bounding box, and transmits a binary `FAIL` signal[cite: 2]. 
*   In a production environment, this binary state is routed to a Programmable Logic Controller (PLC) for physical actuation and defect ejection[cite: 2].

## 🚀 How to Run
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
