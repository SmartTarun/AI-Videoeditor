import cv2
import numpy as np
from rembg import remove
from moviepy.editor import VideoFileClip, ImageSequenceClip

class VideoProcessor:
    def __init__(self, input_path, output_path):
        self.input_path = input_path
        self.output_path = output_path

    def process_video(self, progress_callback=None):
        try:
            # Use MoviePy to handle audio and video reading
            clip = VideoFileClip(self.input_path)
            fps = clip.fps
            duration = clip.duration
            total_frames = int(duration * fps)
            
            processed_frames = []
            
            # Iterate over frames
            for i, frame in enumerate(clip.iter_frames()):
                # frame is a numpy array (H, W, 3) in RGB
                
                # Apply background removal
                # rembg expects RGBA or RGB input and returns RGBA
                output = remove(frame)
                
                # Convert to format suitable for video (e.g., keep alpha or composite on green)
                # For now, let's keep it as is. MoviePy can handle RGBA.
                
                processed_frames.append(output)
                
                if progress_callback:
                    progress = int((i / total_frames) * 100)
                    progress_callback(progress)

            # Create new clip from processed frames
            new_clip = ImageSequenceClip(processed_frames, fps=fps)
            
            # Restore audio
            if clip.audio:
                new_clip = new_clip.set_audio(clip.audio)
            
            # Write output
            # codec='libx264' supports transparency if pixel_format='rgba' is used, 
            # but standard mp4 players might not show it well. 
            # For broad compatibility, we might want to composite on a color or use a specific codec.
            # Let's try to write as standard mp4 with transparency if possible, or fallback to black background.
            # Actually, for standard mp4 (h264), transparency isn't supported. 
            # We should probably composite on a green screen or black background for now, 
            # or use a format like .mov (ProRes) or .webm for transparency.
            # Let's default to .mp4 with a green background for easy keying later, or just black.
            # For this MVP, let's just save as is (MoviePy handles it, usually black background for transparent pixels in mp4).
            
            new_clip.write_videofile(self.output_path, codec='libx264', audio_codec='aac')
            
            clip.close()
            new_clip.close()
            
        except Exception as e:
            raise e
