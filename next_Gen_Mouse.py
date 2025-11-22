# Next_Gen_mouse.py

import cv2
import mediapipe as mp
import pyautogui
import webbrowser
import time
from pynput.mouse import Button, Controller
import util

class Next_Gen_Mouse:
    def __init__(self):
        self.running = False
        self.mouse = Controller()
        self.screen_width, self.screen_height = pyautogui.size()
        self.link_cooldown = 3
        self.last_link_time = 0

        self.mpHands = mp.solutions.hands
        self.hands = self.mpHands.Hands(
            static_image_mode=False,
            model_complexity=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7,
            max_num_hands=1
        )
        self.draw = mp.solutions.drawing_utils

    def start(self):
        self.running = True
        cap = cv2.VideoCapture(0)

        try:
            while self.running and cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break

                frame = cv2.flip(frame, 1)
                frameRGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                processed = self.hands.process(frameRGB)

                landmarks_list = []
                if processed.multi_hand_landmarks:
                    hand_landmarks = processed.multi_hand_landmarks[0]
                    self.draw.draw_landmarks(frame, hand_landmarks, self.mpHands.HAND_CONNECTIONS)

                    for lm in hand_landmarks.landmark:
                        landmarks_list.append((lm.x, lm.y))

                    self.detect_gestures(frame, landmarks_list, processed)

                cv2.imshow('Next Gen Mouse', frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

        finally:
            cap.release()
            cv2.destroyAllWindows()

    def stop(self):
        self.running = False

    def find_finger_tip(self, processed):
        if processed.multi_hand_landmarks:
            hand_landmarks = processed.multi_hand_landmarks[0]
            return hand_landmarks.landmark[self.mpHands.HandLandmark.INDEX_FINGER_TIP]
        return None

    def move_mouse(self, index_finger_tip):
        if index_finger_tip is not None:
            x = int(index_finger_tip.x * self.screen_width)
            y = int(index_finger_tip.y * self.screen_height)
            pyautogui.moveTo(x, y)

    def is_left_click(self, landmarks_list, thumb_index_dist):
        return (util.get_angle(landmarks_list[5], landmarks_list[6], landmarks_list[8]) < 40
                and thumb_index_dist > 60)

    def is_right_click(self, landmarks_list, thumb_index_dist):
        return (util.get_angle(landmarks_list[9], landmarks_list[10], landmarks_list[12]) < 40
                and thumb_index_dist < 30)

    def is_double_click(self, landmarks_list, thumb_index_dist):
        return (util.get_angle(landmarks_list[5], landmarks_list[6], landmarks_list[8]) < 30
                and util.get_angle(landmarks_list[13], landmarks_list[14], landmarks_list[16]) < 40)

    def is_screenshot(self, landmarks_list, thumb_index_dist):
        return (thumb_index_dist > 80 and
                util.get_angle(landmarks_list[0], landmarks_list[5], landmarks_list[17]) > 120)

    def is_rock_gesture(self, landmarks):
        index_up = landmarks[8][1] < landmarks[6][1]
        pinky_up = landmarks[20][1] < landmarks[18][1]
        middle_down = landmarks[12][1] > landmarks[10][1]
        ring_down = landmarks[16][1] > landmarks[14][1]
        thumb_folded = landmarks[4][0] < landmarks[3][0]
        return index_up and pinky_up and middle_down and ring_down and thumb_folded

    def detect_gestures(self, frame, landmarks_list, processed):
        current_time = time.time()
        if len(landmarks_list) >= 21:
            index_finger_tip = self.find_finger_tip(processed)
            thumb_index_dist = util.get_distance([landmarks_list[4], landmarks_list[5]])

            if thumb_index_dist < 50 and util.get_angle(landmarks_list[5], landmarks_list[6], landmarks_list[8]) > 90:
                self.move_mouse(index_finger_tip)

            elif self.is_left_click(landmarks_list, thumb_index_dist):
                self.mouse.click(Button.left)
                cv2.putText(frame, "Left Click", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            elif self.is_right_click(landmarks_list, thumb_index_dist):
                self.mouse.click(Button.right)
                cv2.putText(frame, "Right Click", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

            elif self.is_double_click(landmarks_list, thumb_index_dist):
                pyautogui.doubleClick()
                cv2.putText(frame, "Double Click", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

            elif self.is_rock_gesture(landmarks_list):
                if current_time - self.last_link_time > self.link_cooldown:
                    webbrowser.open("https://google.com")
                    self.last_link_time = current_time
                    cv2.putText(frame, "Rock Gesture", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (100, 200, 255), 2)
