import cv2
import numpy as np
import json

class TsumScanner:
    def __init__(self, config_path="tsum_configs.json"):

        with open(config_path, 'r') as f:
            self.master_config = json.load(f)

    def load_tsum_data(self, name):

        return next((t for t in self.master_config["tsums"] if t["name"] == name), None)

    def scan_roi(self, frame_bgr, tsum_data):

        hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
        mask = np.zeros((frame_bgr.shape[0], frame_bgr.shape[1]), dtype=np.uint8)
        
        for m in tsum_data["masks"]:
            mask_val = cv2.inRange(hsv, np.array(m["min"]), np.array(m["max"]))
            
            mask_val[0:310, :] = 0
            mask_val[1020:, :] = 0
            
            mask = cv2.bitwise_or(mask, mask_val)
        

        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((5,5), np.uint8))
        

        dist = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
        _, peaks = cv2.threshold(cv2.normalize(dist, None, 0, 1.0, cv2.NORM_MINMAX), 
                                 tsum_data["center_threshold"], 1.0, cv2.THRESH_BINARY)
        
        cnts, _ = cv2.findContours(np.uint8(peaks * 255), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        centers = []
        for c in cnts:
            M = cv2.moments(c)
            if M["m00"] != 0:
                cX = int(M["m10"] / M["m00"])
                cY = int(M["m01"] / M["m00"])
                centers.append((cX, cY))
        
        return centers