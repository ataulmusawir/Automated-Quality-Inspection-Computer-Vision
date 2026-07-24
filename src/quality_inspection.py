import cv2
import numpy as np
import os

class QualityInspectionSystem:
    def __init__(self, defect_threshold=15.0):
        # The calibrated maximum pixel distance for a convexity defect before triggering a FAIL
        self.threshold_max = defect_threshold

    def process_image(self, image_path):
        """
        Input-Process-Output (IPO) Pipeline for Optical Gear Inspection
        """
        img = cv2.imread(image_path)
        if img is None:
            print(f"[ERROR] Could not load image from {image_path}")
            return False

        # ==========================================
        # PHASE 1: ISOLATING SIGNAL FROM NOISE
        # ==========================================
        # Convert raw photons to single-channel grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian Blur to suppress high-frequency environmental noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Binarize to isolate the gear's silhouette
        _, thresh = cv2.threshold(blurred, 127, 255, cv2.THRESH_BINARY)

        # ==========================================
        # PHASE 2: TOPOLOGICAL ANALYSIS
        # ==========================================
        # Trace the outermost boundary (ignoring internal holes)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return False

        # Isolate the largest shape (the gear)
        main_contour = max(contours, key=cv2.contourArea)
        
        # The Rubber Band Concept: Calculate the smallest convex enclosure
        # returnPoints=False is required to calculate convexity defects
        hull = cv2.convexHull(main_contour, returnPoints=False)
        
        # Measure structural deviations between the gear boundary and the convex hull
        defects = cv2.convexityDefects(main_contour, hull)

        system_status = "PASS"
        
        # ==========================================
        # PHASE 3: THE TOLERANCE GATE & OUTPUT
        # ==========================================
        if defects is not None:
            for i in range(defects.shape[0]):
                s, e, f, d_raw = defects[i, 0]
                
                # CRITICAL: OpenCV returns raw distance scaled by 256
                actual_distance = d_raw / 256.0

                if actual_distance > self.threshold_max:
                    system_status = "FAIL"
                    
                    # Isolate coordinates of the specific defect
                    farthest_point = tuple(main_contour[f][0])
                    
                    # Draw Red Bounding Box around the anomaly
                    box_size = 40
                    top_left = (farthest_point[0] - box_size, farthest_point[1] - box_size)
                    bottom_right = (farthest_point[0] + box_size, farthest_point[1] + box_size)
                    cv2.rectangle(img, top_left, bottom_right, (0, 0, 255), 2)
                    
                    # Visual Verdict Alert
                    cv2.putText(img, "[ FAIL: STRUCTURAL DEFECT DETECTED ]", 
                                (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        # Send deterministic binary signal (In production, this routes to a PLC)
        if system_status == "PASS":
            cv2.putText(img, "[ PASS: PART VALIDATED ]", 
                        (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            print(f"[PLC SIGNAL: 1] - {image_path} PASSED")
        else:
            print(f"[PLC SIGNAL: 0] - {image_path} FAILED")

        # Visualization Output (Standard display for testing)
        # cv2.imshow("Inspection Feed", img)
        # cv2.waitKey(0)
        
        return system_status == "PASS"

if __name__ == "__main__":
    inspector = QualityInspectionSystem(defect_threshold=15.0)
    print("=== Automated Quality Inspection System Initialized ===")
    
    # Example execution (assuming a 'dataset' folder exists with test images)
    dataset_dir = "dataset/"
    if os.path.exists(dataset_dir):
        for filename in os.listdir(dataset_dir):
            if filename.endswith(".jpg") or filename.endswith(".png"):
                inspector.process_image(os.path.join(dataset_dir, filename))
    else:
        print("Dataset directory not found. Please add test images to a 'dataset' folder.")
