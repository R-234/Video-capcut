# # app.py
# import streamlit as st
# import numpy as np
# import cv2
# import mediapipe as mp
# import tempfile
# import os
# import subprocess
# import zipfile
# from datetime import datetime

# st.set_page_config(page_title="AI Video Clipper", layout="wide")

# # Create folders if not exist
# os.makedirs("uploads", exist_ok=True)
# os.makedirs("output", exist_ok=True)

# st.title("AI Video Clipping Tool")

# uploaded_file = st.file_uploader("Upload your video file", type=["mp4", "mov", "mkv"])

# threshold_angle = st.slider("Face angle change threshold (degrees)", 5, 45, 15)
# threshold_bg = st.slider("Background change threshold", 0.1, 1.0, 0.3, 0.05)

# if uploaded_file is not None:
#     # Save uploaded file
#     tfile = tempfile.NamedTemporaryFile(delete=False, dir="uploads")
#     tfile.write(uploaded_file.read())
#     video_path = tfile.name
#     video_name = uploaded_file.name

#     st.success(f"Uploaded {video_name}")

#     if st.button("Start Processing"):
#         with st.spinner("Processing video..."):

#             cap = cv2.VideoCapture(video_path)
#             fps = cap.get(cv2.CAP_PROP_FPS)
#             frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

#             mp_face = mp.solutions.face_mesh
#             face_mesh = mp_face.FaceMesh(static_image_mode=False, max_num_faces=1)

#             prev_frame = None
#             prev_face_angle = None
#             cut_times = [0.0]

#             frame_idx = 0

#             while True:
#                 ret, frame = cap.read()
#                 if not ret:
#                     break

#                 frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#                 results = face_mesh.process(frame_rgb)

#                 face_angle = None
#                 if results.multi_face_landmarks:
#                     landmarks = results.multi_face_landmarks[0].landmark
#                     left_eye = landmarks[33]
#                     right_eye = landmarks[263]
#                     dx = right_eye.x - left_eye.x
#                     dy = right_eye.y - left_eye.y
#                     face_angle = np.degrees(np.arctan2(dy, dx))

#                 diff = 0
#                 if prev_frame is not None:
#                     gray1 = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)
#                     gray2 = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
#                     diff = np.mean(cv2.absdiff(gray1, gray2)) / 255

#                 is_cut = False
#                 if face_angle is not None and prev_face_angle is not None:
#                     if abs(face_angle - prev_face_angle) > threshold_angle:
#                         is_cut = True

#                 if diff > threshold_bg:
#                     is_cut = True

#                 if is_cut:
#                     cut_time = frame_idx / fps
#                     cut_times.append(cut_time)
#                     prev_face_angle = face_angle

#                 prev_frame = frame
#                 if face_angle is not None:
#                     prev_face_angle = face_angle

#                 frame_idx += 1

#             cap.release()
#             face_mesh.close()
#             cut_times.append(frame_count / fps)

#             st.info(f"Detected {len(cut_times)-1} segments")

#             # Cutting videos using ffmpeg
#             timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#             out_dir = f"output/{timestamp}"
#             os.makedirs(out_dir, exist_ok=True)

#             for i in range(len(cut_times)-1):
#                 start = cut_times[i]
#                 end = cut_times[i+1]
#                 out_file = f"{out_dir}/{i+1}.mp4"

#                 cmd = [
#                     "ffmpeg", "-y",
#                     "-ss", str(start),
#                     "-to", str(end),
#                     "-i", video_path,
#                     "-c", "copy",
#                     out_file
#                 ]
#                 subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

#             # Zip files
#             zip_file = f"{out_dir}.zip"
#             with zipfile.ZipFile(zip_file, 'w') as zf:
#                 for i in range(len(cut_times)-1):
#                     clip_file = f"{out_dir}/{i+1}.mp4"
#                     zf.write(clip_file, arcname=f"{i+1}.mp4")

#             st.success("Processing complete!")
#             st.download_button("Download Clips Zip", zip_file, file_name=f"{video_name}_clips.zip")
























# import streamlit as st
# import subprocess
# import os
# import tempfile
# import zipfile
# from datetime import datetime

# # -------- CONFIGURATION --------
# # Set this to your actual ffmpeg path if it's not in PATH
# FFMPEG_PATH = "C:\\ffmpeg\\bin\\ffmpeg.exe"  # or "C:\\ffmpeg\\bin\\ffmpeg.exe"

# # -------- UI --------
# st.set_page_config(page_title="Video Auto Cut Tool", layout="wide")
# st.title("🎬 Video Auto Cutter Tool")
# st.write("Upload your video file and the tool will process it by cutting scenes where major changes occur.")

# # Upload video file
# uploaded_file = st.file_uploader("Choose a video file", type=["mp4", "mov", "avi", "mkv"])

# if uploaded_file is not None:
#     # Create temporary working directory
#     with tempfile.TemporaryDirectory() as temp_dir:
#         video_path = os.path.join(temp_dir, uploaded_file.name)
        
#         # Save uploaded video to temp file
#         with open(video_path, "wb") as f:
#             f.write(uploaded_file.getbuffer())

#         st.success(f"Uploaded file: {uploaded_file.name}")

#         if st.button("Process Video"):
#             try:
#                 st.info("Processing... This may take a few moments.")

#                 output_dir = os.path.join(temp_dir, "clips")
#                 os.makedirs(output_dir, exist_ok=True)

#                 # Example ffmpeg command to split video every 30 seconds (for demo)
#                 # You should replace this with your actual logic to detect scene changes
#                 output_template = os.path.join(output_dir, "clip_%03d.mp4")
                
#                 cmd = [
#                     FFMPEG_PATH,
#                     "-i", video_path,
#                     "-c", "copy",
#                     "-map", "0",
#                     "-segment_time", "30",  # example segment length
#                     "-f", "segment",
#                     "-reset_timestamps", "1",
#                     output_template
#                 ]

#                 subprocess.run(cmd, check=True)

#                 # Create zip file
#                 zip_path = os.path.join(temp_dir, "clips.zip")
#                 with zipfile.ZipFile(zip_path, 'w') as zipf:
#                     for root, dirs, files in os.walk(output_dir):
#                         for file in files:
#                             file_path = os.path.join(root, file)
#                             zipf.write(file_path, arcname=file)

#                 st.success("Video processed successfully!")

#                 # Provide download link
#                 with open(zip_path, "rb") as f:
#                     btn = st.download_button(
#                         label="Download All Clips",
#                         data=f,
#                         file_name="clips.zip",
#                         mime="application/zip"
#                     )
                
#             except subprocess.CalledProcessError as e:
#                 st.error(f"ffmpeg failed: {e}")
#             except Exception as e:
#                 st.error(f"An error occurred: {e}")























# import streamlit as st
# import cv2
# import os
# import tempfile
# import subprocess
# import zipfile
# import numpy as np
# import mediapipe as mp

# # ---------------- CONFIG ----------------
# # Set your ffmpeg path if not in PATH, otherwise just "ffmpeg"
# FFMPEG_PATH = "C:\\ffmpeg\\bin\\ffmpeg.exe"  # e.g., "C:\\ffmpeg\\bin\\ffmpeg.exe"

# # ---------------- UI ----------------
# st.set_page_config(page_title="AI Video Auto Cutter", layout="wide")
# st.title("🎬 AI Video Auto Cutter Tool")
# st.write(
#     "This tool scans your video and automatically cuts clips whenever there are major scene or face changes."
# )

# # Upload video file
# uploaded_file = st.file_uploader("Upload your video file", type=["mp4", "mov", "avi", "mkv"])

# if uploaded_file is not None:
#     with tempfile.TemporaryDirectory() as temp_dir:
#         # Save uploaded video
#         video_path = os.path.join(temp_dir, uploaded_file.name)
#         with open(video_path, "wb") as f:
#             f.write(uploaded_file.getbuffer())
#         st.success(f"Uploaded: {uploaded_file.name}")

#         if st.button("Process Video"):
#             try:
#                 st.info("Analyzing video. This may take a while depending on length...")

#                 # ---------------- Step 1: Open video ----------------
#                 cap = cv2.VideoCapture(video_path)
#                 fps = cap.get(cv2.CAP_PROP_FPS)
#                 total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

#                 # ---------------- Step 2: Setup MediaPipe Face Detection ----------------
#                 mp_face = mp.solutions.face_detection
#                 face_detector = mp_face.FaceDetection(model_selection=1, min_detection_confidence=0.5)

#                 # Variables for scene/face tracking
#                 last_face_detected = None
#                 last_scene_frame = None
#                 cut_frames = [0]  # start of first clip
#                 frame_idx = 0
#                 skip_frames = 2  # optional: skip frames to speed up

#                 # ---------------- Step 3: Process video frame by frame ----------------
#                 while True:
#                     ret, frame = cap.read()
#                     if not ret:
#                         break

#                     # Optional frame skipping for speed
#                     if frame_idx % skip_frames != 0:
#                         frame_idx += 1
#                         continue

#                     gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

#                     # Scene change detection: simple frame difference
#                     if last_scene_frame is not None:
#                         diff = cv2.absdiff(gray, last_scene_frame)
#                         mean_diff = np.mean(diff)
#                         if mean_diff > 30:  # threshold for major scene change
#                             cut_frames.append(frame_idx)
#                             last_scene_frame = gray
#                             frame_idx += 1
#                             continue
#                     else:
#                         last_scene_frame = gray

#                     # Face detection
#                     results = face_detector.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
#                     if results.detections:
#                         if last_face_detected is None:
#                             last_face_detected = results.detections[0]
#                         else:
#                             # Any new face triggers a cut (for simplicity)
#                             cut_frames.append(frame_idx)
#                             last_face_detected = results.detections[0]

#                     frame_idx += 1

#                 cap.release()

#                 # Add final frame to make sure last clip is included
#                 cut_frames.append(total_frames - 1)

#                 # ---------------- Step 4: Extract clips using ffmpeg ----------------
#                 output_dir = os.path.join(temp_dir, "clips")
#                 os.makedirs(output_dir, exist_ok=True)

#                 for i in range(len(cut_frames) - 1):
#                     start_time = cut_frames[i] / fps
#                     end_time = cut_frames[i + 1] / fps
#                     output_file = os.path.join(output_dir, f"{i + 1:03d}.mp4")

#                     cmd = [
#                         FFMPEG_PATH,
#                         "-i", video_path,
#                         "-ss", str(start_time),
#                         "-to", str(end_time),
#                         "-c", "copy",  # avoid recompression
#                         output_file
#                     ]

#                     subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

#                 # ---------------- Step 5: Zip all clips ----------------
#                 zip_path = os.path.join(temp_dir, "clips.zip")
#                 with zipfile.ZipFile(zip_path, "w") as zipf:
#                     for file in os.listdir(output_dir):
#                         zipf.write(os.path.join(output_dir, file), arcname=file)

#                 # ---------------- Step 6: Provide download button ----------------
#                 with open(zip_path, "rb") as f:
#                     st.download_button(
#                         label="Download All Clips",
#                         data=f,
#                         file_name="clips.zip",
#                         mime="application/zip"
#                     )

#                 st.success("Video processed successfully! All clips are ready for download.")

#             except Exception as e:
#                 st.error(f"An error occurred: {e}")

















# import streamlit as st
# import cv2
# import numpy as np
# import tempfile
# import os
# import subprocess
# import zipfile
# from skimage.metrics import structural_similarity as ssim
# import mediapipe as mp

# # Initialize MediaPipe face detection
# mp_face = mp.solutions.face_detection
# face_detection = mp_face.FaceDetection(min_detection_confidence=0.6)

# st.set_page_config(page_title="Smart Podcast Auto-Cutter", layout="centered")
# st.title("🎬 Smart Podcast Auto-Cutter")
# st.write("Automatically cuts podcast videos when there are **major scene changes, camera changes, or person count changes**.")

# # Sidebar controls
# st.sidebar.header("⚙️ Settings")
# HIST_THRESH = st.sidebar.slider("Scene Change Sensitivity (Histogram)", 0.5, 0.95, 0.75, 0.01)
# SSIM_THRESH = st.sidebar.slider("Camera Change Sensitivity (SSIM)", 0.3, 0.9, 0.5, 0.01)
# FACE_CONF = st.sidebar.slider("Face Detection Confidence", 0.3, 0.9, 0.6, 0.05)
# ANALYZE_STEP = st.sidebar.slider("Frame Sampling Rate (frames)", 5, 30, 10, 1)

# # File uploader
# uploaded_file = st.file_uploader("Upload a podcast video", type=["mp4", "mov", "avi", "mkv"])

# if uploaded_file is not None:
#     # Save uploaded video to temp file
#     tfile = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
#     tfile.write(uploaded_file.read())
#     video_path = tfile.name

#     st.video(video_path)

#     if st.button("🚀 Process Video"):
#         st.info("Analyzing video... please wait.")

#         # Re-init face detection with chosen confidence
#         face_detection = mp_face.FaceDetection(min_detection_confidence=FACE_CONF)

#         # Open video
#         cap = cv2.VideoCapture(video_path)
#         fps = cap.get(cv2.CAP_PROP_FPS)
#         frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
#         duration = frame_count / fps

#         person_count_prev = None
#         cut_points = [0]  # start at 0 seconds

#         # Read first frame
#         ret, prev_frame = cap.read()
#         if not ret:
#             st.error("❌ Could not read video frames.")
#             st.stop()

#         prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)
#         prev_hist = cv2.calcHist([prev_gray], [0], None, [256], [0, 256])
#         prev_hist = cv2.normalize(prev_hist, prev_hist).flatten()

#         frame_number = 0

#         while True:
#             ret, frame = cap.read()
#             if not ret:
#                 break

#             frame_number += ANALYZE_STEP
#             cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)

#             gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

#             # --- Scene change (histogram diff) ---
#             hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
#             hist = cv2.normalize(hist, hist).flatten()
#             hist_diff = cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CORREL)

#             # --- Frame/camera change (SSIM) ---
#             ssim_score, _ = ssim(prev_gray, gray, full=True)

#             # --- Person count ---
#             rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#             results = face_detection.process(rgb_frame)
#             person_count = len(results.detections) if results.detections else 0

#             # Check conditions
#             if hist_diff < HIST_THRESH or ssim_score < SSIM_THRESH or (
#                 person_count_prev is not None and person_count != person_count_prev
#             ):
#                 timestamp = frame_number / fps
#                 cut_points.append(timestamp)

#             prev_gray = gray
#             prev_hist = hist
#             person_count_prev = person_count

#         cap.release()
#         cut_points.append(duration)

#         # --- Export clips with ffmpeg ---
#         output_dir = tempfile.mkdtemp()
#         zip_path = os.path.join(output_dir, "clips.zip")

#         with zipfile.ZipFile(zip_path, "w") as zipf:
#             for i in range(len(cut_points) - 1):
#                 start = cut_points[i]
#                 end = cut_points[i + 1]
#                 out_file = os.path.join(output_dir, f"clip_{i+1}.mp4")

#                 cmd = [
#                     "ffmpeg", "-y",
#                     "-i", video_path,
#                     "-ss", str(start),
#                     "-to", str(end),
#                     "-c", "copy",  # lossless copy
#                     out_file
#                 ]
#                 subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
#                 zipf.write(out_file, os.path.basename(out_file))

#         st.success(f"✅ Processing complete! {len(cut_points)-1} clips created.")

#         with open(zip_path, "rb") as f:
#             st.download_button("📥 Download All Clips (ZIP)", f, file_name="clips.zip", mime="application/zip")


















import streamlit as st
import cv2
import os
import tempfile
import subprocess
import zipfile
import numpy as np
import mediapipe as mp
from datetime import timedelta

# Mediapipe face detection
mp_face_detection = mp.solutions.face_detection

# Scene change detection using histogram
def is_scene_change(frame1, frame2, threshold=0.5):
    """
    Detect major scene/background change using histogram correlation.
    threshold: lower = more sensitive, higher = less sensitive
    """
    hsv1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2HSV)
    hsv2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2HSV)

    hist1 = cv2.calcHist([hsv1], [0, 1], None, [50, 60], [0, 180, 0, 256])
    hist2 = cv2.calcHist([hsv2], [0, 1], None, [50, 60], [0, 180, 0, 256])

    cv2.normalize(hist1, hist1)
    cv2.normalize(hist2, hist2)

    score = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
    return score < threshold


def detect_person_count(frame, face_detection):
    """Return number of faces detected in frame."""
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_detection.process(rgb_frame)
    if results.detections:
        return len(results.detections)
    return 0


def process_video(video_path, output_dir):
    cap = cv2.VideoCapture(video_path)

    fps = int(cap.get(cv2.CAP_PROP_FPS))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    clips = []
    clip_index = 1
    start_time = 0
    prev_frame = None
    prev_person_count = None
    MIN_CLIP_LENGTH = 2  # seconds

    with mp_face_detection.FaceDetection(model_selection=0, min_detection_confidence=0.5) as face_detection:
        for frame_idx in range(total_frames):
            ret, frame = cap.read()
            if not ret:
                break

            current_time = frame_idx / fps

            if prev_frame is not None:
                scene_changed = is_scene_change(prev_frame, frame)
                person_count = detect_person_count(frame, face_detection)

                # Cut if major scene change OR person count change
                if scene_changed or (
                    prev_person_count is not None and person_count != prev_person_count
                ):
                    end_time = current_time

                    if end_time - start_time >= MIN_CLIP_LENGTH:
                        output_clip = os.path.join(output_dir, f"clip_{clip_index}.mp4")
                        cmd = [
                            "ffmpeg", "-y",
                            "-i", video_path,
                            "-ss", str(start_time),
                            "-to", str(end_time),
                            "-c", "copy",
                            output_clip
                        ]
                        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        clips.append(output_clip)
                        clip_index += 1

                    start_time = current_time

                prev_person_count = person_count

            prev_frame = frame

        # Save last segment
        if total_frames > 0:
            end_time = total_frames / fps
            if end_time - start_time >= MIN_CLIP_LENGTH:
                output_clip = os.path.join(output_dir, f"clip_{clip_index}.mp4")
                cmd = [
                    "ffmpeg", "-y",
                    "-i", video_path,
                    "-ss", str(start_time),
                    "-to", str(end_time),
                    "-c", "copy",
                    output_clip
                ]
                subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                clips.append(output_clip)

    cap.release()
    return clips


def create_zip(clips, output_dir):
    zip_path = os.path.join(output_dir, "clips.zip")
    with zipfile.ZipFile(zip_path, "w") as zipf:
        for clip in clips:
            zipf.write(clip, os.path.basename(clip))
    return zip_path


# ---------------- STREAMLIT APP ----------------
st.title("🎬 AI Podcast Auto-Cutter")
st.write("Upload a podcast video and automatically cut clips based on **scene changes** and **person changes**.")

uploaded_file = st.file_uploader("Upload a video", type=["mp4", "mov", "avi", "mkv"])

if uploaded_file is not None:
    tfile = tempfile.NamedTemporaryFile(delete=False)
    tfile.write(uploaded_file.read())
    video_path = tfile.name

    st.video(video_path)

    if st.button("🚀 Process Video"):
        with st.spinner("Processing video... This may take some time ⏳"):
            output_dir = tempfile.mkdtemp()
            clips = process_video(video_path, output_dir)

            if clips:
                zip_path = create_zip(clips, output_dir)
                with open(zip_path, "rb") as f:
                    st.download_button(
                        label="📥 Download All Clips (ZIP)",
                        data=f,
                        file_name="clips.zip",
                        mime="application/zip"
                    )

                st.success(f"✅ Processed {len(clips)} clips!")
                for c in clips:
                    st.video(c)
            else:
                st.warning("⚠️ No significant scene/person changes detected.")
