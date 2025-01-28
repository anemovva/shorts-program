import os

import ffmpeg

import soundfile as sf
from kokoro_onnx import Kokoro
import whisper
from mutagen.mp3 import MP3

import PIL.Image
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import time
import PIL
from PIL import Image
import warnings
warnings.filterwarnings("ignore")


from moviepy.editor import *  # Import all functions and classes from moviepy.editor
from moviepy.editor import VideoFileClip  # Specifically import VideoFileClip

longfile = open("textfiles/long.txt", "r")


def takescreenshot(redditlink):
    # Use selenium to take a screenshot of the reddit link



    service = webdriver.ChromeService()  # Replace with the path to your WebDriver
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")  # Optional: Start browser maximized
    # Set dimensions to 1080x2160
    options.add_argument("--window-size=1080,2160")
    # Headless mode
    # options.add_argument("--headless")  # Optional: Run in headless mode to avoid opening a browser window
    driver = webdriver.Chrome(service=service, options=options)

    try:
        # Navigate to the Reddit post
        reddit_url = redditlink  # Replace with the actual post URL
        driver.get(reddit_url)
        
        # Wait for the page to load
        time.sleep(5)  # Adjust as needed; better to use WebDriverWait for dynamic content

        # Locate the post element (optional, depending on the scope of the screenshot)
        # Its not a div, its called shreddit-post
        post_element = driver.find_element(By.CSS_SELECTOR, "shreddit-post.block")
        # Take a screenshot of the specific element (optional)
        post_element.screenshot("reddit_post.png")

        # Get the height of the first div in the post_element and the first h1. This will be the height of the title card
        title_card_height = driver.execute_script(
            "return document.querySelector('shreddit-post.block > div').offsetHeight"
        )
        title_card_height /= 2
        title_card_height += driver.execute_script(
            "return document.querySelector('shreddit-post.block > div').clientHeight"
        )
        # Add actual height of h1 instead of offsetHeight
        title_card_height += driver.execute_script(
            "return document.querySelector('shreddit-post.block > h1').clientHeight"
        )
        # Crp the "reddit_post.png" to only include the title card with pillow
        image = Image.open("reddit_post.png")
        title_card = image.crop((0, 0, image.width, title_card_height))
        # Save
        title_card.save("reddit_title_card.png")

        print("Screenshot taken successfully!")

    finally:
        driver.quit()
        
    # Screenshot end

# Format is:
# PART<n>
#<story title>
#<reddit link>
#<story text>

# Until the end. Last part is:
# FINALE
#<end message>

# pick random video from parkourvids/ folder
# Get first vid in the list
doneys = os.listdir('parkourvids/')
currentvid = 'parkourvids/' + doneys[0]
offset = 0

partpaths = []
parts = []

for line in longfile:
    # Print line, max 100 characters
    print(line[:100])
    if line.startswith("PART"):
        part = line.split("PART")[1]
        storytitle = longfile.readline().strip()
        redditlink = longfile.readline().strip()
        storytext = longfile.readline().strip()
        
        audio_file = 'audiofiles/' + storytitle
        
        gentext = storytitle + '\n' + storytext
        kokoro = Kokoro("models/kokoro-v0_19.onnx", "models/voices.bin")
        print("Generating audio...")
        samples, sample_rate = kokoro.create(gentext, voice="am_adam", speed=1.0, lang="en-us")
        sf.write(audio_file + ".wav", samples, sample_rate)
        ffmpeg.input(audio_file + ".wav").output(audio_file + ".mp3").run(quiet=True,overwrite_output=True)
        os.remove(audio_file + ".wav")
        
        audio_file = audio_file + ".mp3"
        
        # Use openai whisper to generate captions
        print("Generating captions...")
        model = whisper.load_model('turbo')
        # Set the max line length to 100 characters
        result = model.transcribe(audio_file, word_timestamps=True, )
        alltext = result["text"]
        wordtimestamps = []
        for segment in result["segments"]:
            for word in segment["words"]:
                wordtimestamps.append({'word': word['word'], 'start': word['start'], 'end': word['end']})
                
        newsegments = []
        for word in wordtimestamps:
            if len(newsegments) == 0:
                newsegments.append({'start': word['start'], 'end': word['end'], 'text': word['word']})
            else:
                # If the word is less than 0.5 seconds away from the previous word, add it to the previous segment. Also make sure the previous segment does not end in punctuation and the segment is max 30 characters long
                if word['start'] - newsegments[-1]['end'] < 0.5 and newsegments[-1]['text'][-1] not in ['.', '!', '?'] and len(newsegments[-1]['text']) + len(word['word']) < 25:
                    newsegments[-1]['end'] = word['end']
                    newsegments[-1]['text'] += ' ' + word['word']
                else:
                    newsegments.append({'start': word['start'], 'end': word['end'], 'text': word['word']})

        # Get the duration of the audio
        audio = MP3(audio_file)
        audio_duration = audio.info.length
        
        input_audio = ffmpeg.input(audio_file)
        input_video = ffmpeg.input(currentvid, ss=offset)
        input_audio = input_audio.filter('apad', pad_dur=1)
        input_video = ffmpeg.concat(input_video, input_audio, v=1, a=1)
        
        first_segment = newsegments.pop(0)
        end = first_segment['end']
        # Copy newsegments to avoid modifying the original list
        newsegmentsdup = newsegments.copy()
        # pop segments until there's punctuation
        try:
            while first_segment['text'][-1] not in ['.', '!', '?']:
                first_segment = newsegments.pop(0)
        except IndexError:
            newsegments = newsegmentsdup
        
        end = first_segment['end']

        takescreenshot(redditlink)
        
        titlecard = 'reddit_title_card.png'

        # Overlay the title card
        titlecard = ffmpeg.input(titlecard)
        # Stretch to 1080 px wide
        titlecard = titlecard.filter('scale', w=1080, h=-1)
        input_video = input_video.overlay(titlecard, x="(W-w)/2", y="(H-h)/2", enable=f'between(t,0,{end})')
        
        for segment in newsegments:
            start_time = segment["start"]
            end_time = segment["end"]
            text = segment["text"]
            input_video = input_video.drawtext(text=text, x='(w-text_w)/2', y='(h-text_h)/2', fontsize=80, fontcolor='white',
                                            enable=f'between(t,{start_time},{end_time})', borderw=10, bordercolor='black',
                                            )
        
        # Output the video to a file
        print("Outputting video...")
        output_file = 'done/' + storytitle + '.mp4'
        input_video.output(output_file, t=audio_duration+1).run(quiet=True,overwrite_output=True)
        offset += audio_duration+1
        mc = VideoFileClip(output_file)
        parts.append(mc)
        partpaths.append(output_file)
        
    elif line.startswith("FINALE"):
        endmessage = longfile.readline().strip()
        audio_file = 'audiofiles/' + endmessage
        kokoro = Kokoro("models/kokoro-v0_19.onnx", "models/voices.bin")
        samples, sample_rate = kokoro.create(endmessage, voice="am_adam", speed=1.0, lang="en-us")
        sf.write(audio_file + ".wav", samples, sample_rate)
        ffmpeg.input(audio_file + ".wav").output(audio_file + ".mp3").run(quiet=True,overwrite_output=True)
        os.remove(audio_file + ".wav")
        
        audio_file = audio_file + ".mp3"
        
        input_audio = ffmpeg.input(audio_file)
        input_video = ffmpeg.input(currentvid, ss=offset)
        # Pad silence to the end of the video
        input_audio = input_audio.filter('apad', pad_dur=1)
        input_video = ffmpeg.concat(input_video, input_audio, v=1, a=1)
        
        audio = MP3(audio_file)
        audio_duration = audio.info.length
        
        # Drawtext the end message on the video for duration of the audio +1
        input_video = input_video.drawtext(text=endmessage, x='(w-text_w)/2', y='(h-text_h)/2', fontsize=80, fontcolor='white',
                                            enable=f'between(t,0,{audio_duration+1})', borderw=10, bordercolor='black',
                                            )
        output_file = 'done/' + endmessage + '.mp4'
        input_video.output(output_file, t=audio_duration+1).run(quiet=True,overwrite_output=True)
        
        mc = VideoFileClip(output_file)
        parts.append(mc)
        partpaths.append(output_file)
        
# # Concatenate all the parts
print("Concatenating all parts...")

final_clip = concatenate_videoclips(parts)
final_clip.write_videofile("done/finallong.mp4", codec="libx264", fps=30)

for part in partpaths:
    os.remove(part)