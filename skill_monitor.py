import cv2
import numpy as np

class SkillMonitor:
    def __init__(self):
        self.skill_pos = (100, 1100)
        self.start_pos = (450, 1100)
        self.threshold = 210

    def _get_brightness(self, frame, pos):

        x, y = pos
        roi = frame[max(0, y-50):y+50, max(0, x-50):x+50]
        if roi.size == 0: return 0
        hsv_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        return np.mean(hsv_roi[:, :, 2])

    def check_buttons(self, frame):

        skill_bright = self._get_brightness(frame, self.skill_pos)
        start_bright = self._get_brightness(frame, self.start_pos)
        

        if skill_bright > self.threshold and start_bright > self.threshold:
            return "START"
        elif skill_bright > self.threshold:
            return "SKILL"
        return None