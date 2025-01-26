

import sys
import whisper
import ffmpeg
from mutagen.mp3 import MP3
import selenium
import os
import random


# Get 1st argument passed to the script
# arg1 = sys.argv[1]
# # Reddit text is in the file
# with open(arg1, 'r', encoding='utf-8') as file:
#     text = file.read()


# Use amazon aws polly to convert text to speech

# For now just open the audio file
audio_file = 'AITA_Homophobic.mp3'
redditlink = 'https://www.reddit.com/r/AmItheAsshole/comments/1hb0dpx/aita_for_refusing_to_babysit_after_my_sister/'


doneys = os.listdir('parkourvids/')
# Get first vid in the list
ind = 0
currentvid = 'parkourvids/' + doneys[ind]
offset = 0
# loop lines in todolist.txt
todo = open('todolist.txt', 'r')
for line in todo:
    # Before comma is storyname, after is reddit link
    storyname, redditlink = line.split(',')
    audio_file = 'audiofiles/' + storyname + '.mp3'

    tospeedup = ffmpeg.input(audio_file)
    tospeedup = tospeedup.filter('atempo', 1.1)
    tospeedup = tospeedup.output(audio_file+'.mp3')
    ffmpeg.run(tospeedup, quiet=True, overwrite_output=True)

    input_audio = ffmpeg.input(audio_file+'.mp3')

    # Use openai whisper to generate captions
    model = whisper.load_model('turbo')
    # Set the max line length to 100 characters
    result = model.transcribe(audio_file+'.mp3', word_timestamps=True, )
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


    # Get a random video clip from parkourvids/ folder
    # first list all files in the folder
    
    # Get the duration of the audio
    audio = MP3(audio_file + ".mp3")
    audio_duration = audio.info.length
    if offset + audio_duration+1 > float(ffmpeg.probe(currentvid)['format']['duration']):
        ind += 1
        # Move the parkour clip to the usedvids/ folder
        os.rename(currentvid, 'usedvids/' + currentvid.split('/')[-1])
        currentvid = 'parkourvids/' + doneys[ind]
        offset = 0
    
    input_vid = ffmpeg.input(currentvid, ss=offset)
    # input_vid = input_vid.filter('scale', w=-2, h=1920)
    # input_vid = input_vid.crop(width=1080, height=1920, x='(in_w-out_w)/2', y='(in_h-out_h)/2')
    # print(ffmpeg.probe(currentvid)['format']['duration'])
    # print(offset + audio_duration+1)
    # offset += audio_duration+1
    # Use ffmpeg to merge the video clip with the audio, and then add captions

    # Open parkour.mp4 to edit the video
    # input_video = ffmpeg.input(video_clip)
    # # Turn video into mobile phone dimensions (1080x2160), if its too small make it the same proportion
    # # stretch height to 2160
    # input_video = input_video.filter('scale', w=-2, h=1920)
    # input_video = input_video.crop(width=1080, height=1920, x='(in_w-out_w)/2', y='(in_h-out_h)/2')

    input_video = input_vid

    input_audio = ffmpeg.input(audio_file+'.mp3')
    # Add the audio file to the video
    # Cut the video to the length of the audio + 1 second
    # input_video = input_video.trim(start=0, end=audio_duration+1)

    # Get the first segment and remove it from the list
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

    # Overlay the title card image (png) for the first segment

    # pop last from newsegments
    newsegments.pop(-1)
    # Iter through newsegments backwards, poping until punctuation
    try:
        while newsegments[-1]['text'][-1] not in ['.', '!', '?']:
            newsegments.pop(-1)
    except IndexError:
        newsegments = newsegmentsdup

    audio_duration = newsegments[-1]['end']

    # Use selenium to take a screenshot of the reddit post
    # if there's no number in the storyname
    if not any(char.isdigit() for char in storyname):

        # Screenshot start 
        import PIL.Image
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.common.by import By
        import time
        import PIL
        from PIL import Image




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


        titlecard = 'reddit_title_card.png'

        # Overlay the title card
        titlecard = ffmpeg.input(titlecard)
        # Stretch to 1080 px wide
        titlecard = titlecard.filter('scale', w=1080, h=-1)
        input_video = input_video.overlay(titlecard, x='(main_w-overlay_w)/2', y='(main_h-overlay_h)/2', enable=f'between(t,0,{end})')
    
        offset += audio_duration
    else:
        # if there's a number, audio = audio from end to audio_duration
        input_audio = ffmpeg.input(audio_file+'.mp3')
        input_audio = input_audio.filter('atrim', start=end, end=audio_duration)
        # use asetpts to get the audio to start at 0
        input_audio = input_audio.filter('asetpts', 'PTS-STARTPTS')
        
        # Loop through the segments and decrease start and end by end
        for segment in newsegments:
            segment['start'] -= end
            segment['end'] -= end
        
        audio_duration = newsegments[-1]['end']
        offset += audio_duration

        # Replace the audio in the video
    input_video = ffmpeg.concat(input_video, input_audio, v=1, a=1)
    # Iterate through the segments
    for segment in newsegments:
        start_time = segment["start"]
        end_time = segment["end"]
        text = segment["text"]
        input_video = input_video.drawtext(text=text, x='(w-text_w)/2', y='(h-text_h)/2', fontsize=80, fontcolor='white',
                                        enable=f'between(t,{start_time},{end_time})', borderw=10, bordercolor='black',
                                        )
        
    # End
    output_video = 'done/' + storyname + '.mp4'
    ffmpeg.output(input_video, output_video, t=audio_duration).run(quiet=True, overwrite_output=True)
    
    # Move the parkour clip to the usedvids/ folder
    # os.rename(video_clip, 'usedvids/' + video_clip.split('/')[-1])
    
    print(f'Video saved to {output_video}')