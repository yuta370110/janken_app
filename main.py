import cv2
import mediapipe as mp
import pygame
import random
import time
import json
import os

# --- 設定 ---
AUDIO_DIR = "assets"
SCORE_FILE = "score.json"
HANDS_LIST = ["グー", "チョキ", "パー"]

# --- 音声再生の初期化 ---
pygame.mixer.init()

def play_sound(filename):
    """assetsフォルダ内のWAVファイルを再生し、終わるまで待機する"""
    filepath = f"{AUDIO_DIR}/{filename}"
    pygame.mixer.music.load(filepath)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        time.sleep(0.05)

# --- 戦績（score.json）の読み込み・保存 ---
def load_score():
    """これまでの戦績をJSONファイルから読み込む"""
    default_score = {
        "wins": 0,
        "losses": 0,
        "draws": 0,
        "current_streak": 0,
        "best_streak": 0
    }
    if os.path.exists(SCORE_FILE):
        try:
            with open(SCORE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return default_score
    return default_score

def save_score(score):
    """戦績をJSONファイルに保存する"""
    with open(SCORE_FILE, "w", encoding="utf-8") as f:
        json.dump(score, f, ensure_ascii=False, indent=2)

def print_score(score):
    """通算戦績・勝率・連勝記録を表示する"""
    total = score["wins"] + score["losses"]
    win_rate = (score["wins"] / total * 100) if total > 0 else 0.0
    print("\n===== これまでの戦績 =====")
    print(f"勝ち: {score['wins']} / 負け: {score['losses']} / あいこ: {score['draws']}")
    print(f"勝率: {win_rate:.1f}%")
    print(f"現在の連勝: {score['current_streak']}連勝（最高記録: {score['best_streak']}連勝）")
    print("==========================\n")

# --- MediaPipe Handsの初期化 ---
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)

def classify_hand(landmarks):
    """手のランドマーク座標から グー / チョキ / パー を判定する"""
    tip_ids = [8, 12, 16, 20]
    pip_ids = [6, 10, 14, 18]

    is_open = [landmarks[tip].y < landmarks[pip].y for tip, pip in zip(tip_ids, pip_ids)]
    open_count = sum(is_open)

    if open_count == 0:
        return "グー"
    elif is_open[0] and is_open[1] and not is_open[2] and not is_open[3]:
        return "チョキ"
    elif open_count == 4:
        return "パー"
    else:
        return None

def detect_user_hand(cap, timeout=6.0, required_streak=5):
    """カメラからユーザーの手を認識する（リアタイ表示なし）"""
    start_time = time.time()
    last_gesture = None
    streak = 0

    print("カメラに向かって手を出してください（指をカメラの上側に向けてね）...")

    while time.time() - start_time < timeout:
        ret, frame = cap.read()
        if not ret:
            continue

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)

        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0].landmark
            gesture = classify_hand(hand_landmarks)

            if gesture is not None:
                if gesture == last_gesture:
                    streak += 1
                else:
                    last_gesture = gesture
                    streak = 1

                if streak >= required_streak:
                    return gesture
        else:
            last_gesture = None
            streak = 0

    return None

def judge(user, pc):
    """勝敗を判定して 'win', 'lose', 'draw' を返す"""
    if user == pc:
        return "draw"
    elif (
        (user == "グー" and pc == "チョキ")
        or (user == "チョキ" and pc == "パー")
        or (user == "パー" and pc == "グー")
    ):
        return "win"
    else:
        return "lose"

def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("エラー: カメラを開けませんでした。カメラのアクセス権限を確認してください。")
        return

    score = load_score()
    is_aiko = False

    print("じゃんけんアプリを起動しました！")
    print_score(score)

    try:
        while True:
            if not is_aiko:
                print("--- じゃんけん、ぽん！ ---")
                play_sound("janken_pon.wav")
            else:
                print("--- あいこでしょ！ ---")
                play_sound("aiko_desho.wav")

            user_hand = detect_user_hand(cap)
            if user_hand is None:
                print("手を認識できませんでした。もう一度行います。")
                continue

            pc_hand = random.choice(HANDS_LIST)
            print(f"あなた: {user_hand}  vs  PC: {pc_hand}")

            result = judge(user_hand, pc_hand)
            if result == "draw":
                print("→ あいこです！")
                score["draws"] += 1
                save_score(score)
                is_aiko = True
            elif result == "win":
                print("→ あなたの勝ち！")
                score["wins"] += 1
                score["current_streak"] += 1
                if score["current_streak"] > score["best_streak"]:
                    score["best_streak"] = score["current_streak"]
                    print("★ 最高連勝記録を更新しました！")
                save_score(score)
                play_sound("you_win.wav")
                print_score(score)
                break
            else:
                print("→ あなたの負け！")
                score["losses"] += 1
                score["current_streak"] = 0
                save_score(score)
                play_sound("you_lose.wav")
                print_score(score)
                break
    finally:
        cap.release()
        hands.close()
        pygame.mixer.quit()

if __name__ == "__main__":
    main()