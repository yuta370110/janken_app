import os
import pyttsx3

# 1. 保存先フォルダ「assets」がなければ作成する
os.makedirs("assets", exist_ok=True)

# 2. 音声合成エンジンを初期化
engine = pyttsx3.init()

# 3. 話す速度と音量を調整（お好みで変えてOK）
engine.setProperty("rate", 170)     # 速度（大きいほど早口。150〜190が聞きやすい）
engine.setProperty("volume", 1.0)   # 音量（0.0〜1.0）

# 4. 日本語音声を探して設定する
japanese_voice_id = None
for voice in engine.getProperty("voices"):
    name_and_id = f"{voice.name} {voice.id}".lower()
    if any(key in name_and_id for key in ["japanese", "ja_jp", "ja-jp", "kyoko", "haruka", "ayumi", "otoya"]):
        japanese_voice_id = voice.id
        print(f"使用する音声: {voice.name}")
        break

if japanese_voice_id:
    engine.setProperty("voice", japanese_voice_id)
else:
    print("警告: 日本語音声が見つかりませんでした。標準音声で作成します。")

# 5. 作成するファイル名とセリフの対応表
phrases = {
    "assets/janken_pon.wav": "じゃんけん、ぽん！",
    "assets/aiko_desho.wav": "あいこでしょ！",
    "assets/you_win.wav": "あなたの勝ち！",
    "assets/you_lose.wav": "あなたの負け！",
}

# 6. WAVファイルとして書き出す
for filepath, text in phrases.items():
    engine.save_to_file(text, filepath)
    print(f"作成予約: {filepath} -> {text}")

engine.runAndWait()
print("すべてのWAVファイルの作成が完了しました！")