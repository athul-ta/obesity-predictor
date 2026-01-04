import mediapipe as mp
try:
    print(f"MediaPipe path: {mp.__file__}")
    print(dir(mp))
    print(f"Solutions: {mp.solutions}")
    print("Import Successful")
except AttributeError as e:
    print(f"Error: {e}")
except Exception as e:
    print(f"Unexpected Error: {e}")
