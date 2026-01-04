import cv2
import numpy as np
import base64
import mediapipe as mp

class BodyAnalyzer:
    def __init__(self):
        # Initialize MediaPipe Selfie Segmentation
        self.mp_selfie_segmentation = mp.solutions.selfie_segmentation
        self.segmenter = self.mp_selfie_segmentation.SelfieSegmentation(model_selection=1) # 1 for landscape/general

    def analyze_image(self, image_bytes):
        try:
            # Decode image
            nparr = np.frombuffer(image_bytes, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if image is None:
                raise ValueError("Could not decode image")

            # --- 1. AI-Based Segmentation (MediaPipe) ---
            # Convert to RGB for MediaPipe
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = self.segmenter.process(image_rgb)
            
            if not results.segmentation_mask is None:
                # MediaPipe returns a float mask [0, 1]
                mask_float = results.segmentation_mask
                # Retrieve binary mask
                mask = (mask_float > 0.5).astype(np.uint8) * 255
            else:
                # Fallback if AI fails (unlikely)
                raise ValueError("Could not detect body segment.")
            
            # Clean up mask
            mask_blur = cv2.GaussianBlur(mask, (15, 15), 0)

            # --- 2. "Ideal Body" Generation (Lateral Slimming) ---
            # Instead of uniform erosion, we shrink width-wise to simulate weight loss.
            
            # Find bounding box of the body
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if not contours:
                 raise ValueError("No body detected.")
            
            x, y, w, h = cv2.boundingRect(contours[0])
            
            # Extract body ROI
            body_roi = mask[y:y+h, x:x+w]
            
            # Create Ideal ROI by resizing width
            target_width_ratio = 0.85 # Reduce width by 15%
            ideal_w = int(w * target_width_ratio)
            ideal_roi = cv2.resize(body_roi, (ideal_w, h), interpolation=cv2.INTER_AREA)
            
            # Create Ideal Mask Canvas
            ideal_mask = np.zeros_like(mask)
            
            # Center the ideal_roi within the original bounding box
            center_x = x + w // 2
            start_x_ideal = center_x - ideal_w // 2
            
            # Place it
            # Ensure bounds
            start_x_ideal = max(0, start_x_ideal)
            end_x_ideal = min(mask.shape[1], start_x_ideal + ideal_w)
            # Adjust roi width if we clipped edges
            eff_w = end_x_ideal - start_x_ideal
            
            if eff_w > 0:
                ideal_mask[y:y+h, start_x_ideal:start_x_ideal+eff_w] = ideal_roi[:, :eff_w]
            
            # Further refinement: smooth the ideal mask
            ideal_mask = cv2.GaussianBlur(ideal_mask, (21, 21), 0)
            ideal_mask = (ideal_mask > 100).astype(np.uint8) * 255 # Re-binarize soft edges
            
            # --- 3. Difference & Visualization ---
            
            # Difference = User Mask - Ideal Mask
            # Clip to ensure no negative values
            difference_mask = cv2.subtract(mask, ideal_mask)
            
            # Colors
            ideal_color = np.array([255, 255, 0]) # Cyan
            
            # Heatmap for difference
            heatmap = cv2.applyColorMap(difference_mask, cv2.COLORMAP_JET)
            
            # Masks for blending (0-1 floats)
            mask_ideal_f = cv2.cvtColor(ideal_mask, cv2.COLOR_GRAY2BGR).astype(float) / 255.0
            mask_diff_f = cv2.cvtColor(difference_mask, cv2.COLOR_GRAY2BGR).astype(float) / 255.0
            mask_user_f = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR).astype(float) / 255.0
            
            # Background handling
            bg_dark = image.astype(float) * 0.3 # Darkened original
            bg_mask = 1 - mask_user_f
            
            # Composition
            # 1. Background
            final = bg_dark * bg_mask
            
            # 2. Ideal Body (Cyan Overlay on User Image)
            # Mix image with cyan
            ideal_layer = (image.astype(float) * 0.5 + ideal_color * 0.5) * mask_ideal_f
            final += ideal_layer
            
            # 3. Difference (Heatmap Overlay)
            # Mix image with heatmap
            diff_layer = (image.astype(float) * 0.3 + heatmap.astype(float) * 0.7) * mask_diff_f
            # We add this differently: prioritize difference on top of ideal if they overlap (they shouldn't much)
            # Actually, difference is distinct from ideal in our math (User - Ideal), so simple addition is fine.
            final += diff_layer
            
            final = np.clip(final, 0, 255).astype(np.uint8)
            
            # --- Overlays & Text ---
            
            # Draw Ideal Contour
            contours_ideal, _ = cv2.findContours(ideal_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(final, contours_ideal, -1, (255, 255, 255), 2)
            
            # Legend
            cv2.rectangle(final, (10, 10), (250, 90), (0, 0, 0), -1)
            cv2.putText(final, "AI Analysis (MediaPipe):", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            cv2.circle(final, (30, 50), 6, (255, 255, 0), -1)
            cv2.putText(final, "Target Shape (Slimmer)", (45, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (220, 220, 220), 1)
            
            cv2.circle(final, (30, 70), 6, (0, 0, 255), -1)
            cv2.putText(final, "Estimated Excess Mass", (45, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (220, 220, 220), 1)

            # Encode response
            _, buffer = cv2.imencode('.jpg', final)
            img_str = base64.b64encode(buffer).decode('utf-8')
            
            return {
                "success": True,
                "image_data": f"data:image/jpeg;base64,{img_str}",
                "message": "AI Segmentation Complete."
            }

        except Exception as e:
            print(f"Error in body analysis: {e}")
            return {"success": False, "message": f"AI Engine Error: {str(e)}"}
