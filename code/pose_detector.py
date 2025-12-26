# pose_detector.py
import cv2
import mediapipe as mp
import numpy as np


class PoseDetector:
    def __init__(self, min_detection_confidence=0.5, min_tracking_confidence=0.5):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(min_detection_confidence=min_detection_confidence,
                                      min_tracking_confidence=min_tracking_confidence)
        self.mp_drawing = mp.solutions.drawing_utils


    def process(self, frame):
        # returns list of person dicts (for multi-person you would use another model)
        h, w = frame.shape[:2]
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb)
        persons = []
        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark
            # bounding box from landmarks
            xs = [p.x for p in lm]
            ys = [p.y for p in lm]
            x1 = min(xs) * w
            x2 = max(xs) * w
            y1 = min(ys) * h
            y2 = max(ys) * h
            keypoints = [(int(p.x*w), int(p.y*h)) for p in lm]
            status = self.determine_pose(lm)
            persons.append({'bbox':(x1,y1,x2,y2),'status':status,'keypoints':keypoints})
        return persons


    def determine_pose(self, lm):
        # Example heuristic: compare shoulder, hip, knee, ankle y-values
        left_shoulder = lm[self.mp_pose.PoseLandmark.LEFT_SHOULDER]
        right_shoulder = lm[self.mp_pose.PoseLandmark.RIGHT_SHOULDER]
        left_hip = lm[self.mp_pose.PoseLandmark.LEFT_HIP]
        right_hip = lm[self.mp_pose.PoseLandmark.RIGHT_HIP]
        left_knee = lm[self.mp_pose.PoseLandmark.LEFT_KNEE]
        right_knee = lm[self.mp_pose.PoseLandmark.RIGHT_KNEE]
        left_ankle = lm[self.mp_pose.PoseLandmark.LEFT_ANKLE]
        right_ankle = lm[self.mp_pose.PoseLandmark.RIGHT_ANKLE]
        shoulder_y = (left_shoulder.y + right_shoulder.y)/2
        hip_y = (left_hip.y + right_hip.y)/2
        knee_y = (left_knee.y + right_knee.y)/2
        ankle_y = (left_ankle.y + right_ankle.y)/2
        # lying: small vertical spread
        if abs(shoulder_y - ankle_y) < 0.08:
            return 'Lying'
        # sitting: knees higher than hips (y smaller)
        if knee_y < hip_y - 0.05:
            return 'Sitting'
        # bent: shoulders lower than hips
        if shoulder_y > hip_y + 0.05:
            return 'Bent'
        return 'Standing'
