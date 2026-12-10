# This is MY WORK
# this is not my work

from PIL import Image, ImageFont, ImageDraw 
from pilmoji import Pilmoji
import sys
import datetime
import os
from tkinter import Tk, filedialog
import json
import math
import random
import re

# CONSTANTS
WORLD_WIDTH = 2000
WORLD_Y_INIT = 231
WORLD_DY = 80

WORLD_HEIGHTS = [WORLD_Y_INIT+i*WORLD_DY for i in range(10)] # for how many messages there are
WORLD_COLOR = (54,57,63,255)

PROFPIC_WIDTH = 120
PROFPIC_POSITION = (36,45)

NAME_FONT_SIZE = 50
TIME_FONT_SIZE = 30
MESSAGE_FONT_SIZE = 50
NAME_FONT_COLOR = (255,255,255)
TIME_FONT_COLOR = (180,180,180)
MESSAGE_FONT_COLOR = (220,220,220)
NAME_POSITION = (190,53)
TIME_POSITION_Y = 67 # x to be determined from name length
NAME_TIME_SPACING = 25
MESSAGE_X = 190
MESSAGE_Y_INIT = 130
MESSAGE_DY = 80
MESSAGE_POSITIONS = [(MESSAGE_X, MESSAGE_Y_INIT+i*MESSAGE_DY) for i in range(10)]

# Text fonts
name_font = ImageFont.truetype('fonts/whitneymedium.otf', NAME_FONT_SIZE)
time_font = ImageFont.truetype('fonts/whitneymedium.otf', TIME_FONT_SIZE)
message_font = ImageFont.truetype('fonts/whitneybook.otf', MESSAGE_FONT_SIZE)

# Profile picture dictionary
with open('profile_pictures/profile_pic_dict.json') as file:
  profile_pic_dict = json.loads(file.read())

def generate_chat(messages, name, time, date, profpic_file): 
    name_text = name
    time_text = f'{date} {time}'
    time_position = (NAME_POSITION[0] + name_font.getlength(name) + NAME_TIME_SPACING, TIME_POSITION_Y)
    # Open proile picture
    prof_pic = Image.open(profpic_file)
    prof_pic.thumbnail([sys.maxsize, PROFPIC_WIDTH], Image.Resampling.LANCZOS)
    # Create profile picture mask
    mask = Image.new("L", prof_pic.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse([(0, 0), (PROFPIC_WIDTH, PROFPIC_WIDTH)], fill=255)
    # Create template and draw on template
    template = Image.new(mode='RGBA', size=(WORLD_WIDTH, WORLD_HEIGHTS[len(messages)-1]), color=WORLD_COLOR)
    template.paste(prof_pic, (36,45), mask)
    template_editable = ImageDraw.Draw(template)
    template_editable.text(NAME_POSITION, name_text, NAME_FONT_COLOR, font=name_font)
    template_editable.text(time_position, time_text, TIME_FONT_COLOR, font=time_font)
    for i, message in enumerate(messages):
        with Pilmoji(template) as pilmoji:
            pilmoji.text(MESSAGE_POSITIONS[i], message.strip(), MESSAGE_FONT_COLOR, font=message_font)
    return template

def get_filenames():
    if os.path.exists("scripts"): 
        files = []
        for file in os.listdir("scripts"):
            if os.path.isdir("scripts/" + file): continue
            files.append("scripts/" + file)
        return files
    else:    
        root = Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        return [filedialog.askopenfilename()]

def save_images(lines, init_time, order=0):
    os.system(f'mkdir chats')
    try: os.mkdir(f"chats/{str(order)}")
    except: pass
    name_up_next = True # first line starts with name
    current_time = init_time
    current_date = None
    current_name = None
    current_lines = []
    add_line_mode = "delay"
    msg_number = 1
    # os.remove(f'chats/{order}/wpm.txt')
    approx_typing_duration = open(f'chats/{order}/wpm.txt', "a+", encoding="utf-8")
    for line in lines:
        # If line is empty (signifying end of message chain)
        if line=='':
            name_up_next=True
            current_lines = []
            continue
        # lines that are commented out
        if line[0]=='#':
            if re.search(r"\[(TimeShift)\]", line):
                try:
                    if line[17] == "m":
                        current_time += datetime.timedelta(minutes=int(line[14] + line[15] + line[16]))
                    elif line[17] == "s":
                        current_time += datetime.timedelta(seconds=int(line[14] + line[15] + line[16]))
                    elif line[17] == "h":
                        current_time += datetime.timedelta(hours=int(line[14] + line[15] + line[16]))
                    else:
                        raise Exception("Unknown time unit")
                except: raise Exception("Time format is not correct (+XXs, -XXm, +XXh)")
            elif re.search(r"\[(Date)\]", line):
                try: current_date = line.split("-")[1].replace(" ", "")
                except: raise Exception("Date format is not correct (mm/dd/yyyy)")
            elif re.search(r"\[(TimeSet)\]", line):
                try: 
                    hour,minute = re.sub(r"[^(\d+\:\d+)]", "", line).split(":")
                    month,day,year = current_date.split("/")
                    month = int(month)
                    day = int(day)
                    year = int(year)
                    minute = int(minute)
                    hour = int(hour)
                    current_time = datetime.datetime(year=year, month=month, day=day, minute=minute, hour=hour)
                except: raise Exception("Time format is not correct (hh:mm) or you haven't set the date yet")
            elif line.split(" ")[1] == "[FreezeStart]": add_line_mode = "instant"
            elif line.split(" ")[1] == "[FreezeEnd]": add_line_mode = "delay"
            approx_typing_duration.write("\n")
            continue

        # If currently on a name line
        if name_up_next:
            current_name = line.split(':')[0]
            name_up_next = False
            approx_typing_duration.write(f"{line}\n")
            continue
        # otherwise append message
        if add_line_mode == "delay": current_lines.append(line)
        elif add_line_mode == "instant": 
            current_lines.append(line)
            continue
        dt = len(line) * round(random.uniform(0.125, 0.143), 3)
        image = generate_chat(messages = current_lines,
                              name = current_name,
                              time = f'{current_time.hour % 12 if current_time.hour % 12 != 0 else "12"}:{"0" + str(current_time.minute) if current_time.minute < 10 else current_time.minute} {"PM" if math.floor(current_time.hour / 12) > 0 else "AM"}',
                              date = current_date,
                              profpic_file = f'profile_pictures/{profile_pic_dict[current_name]}')
        image.save(f'chats/{order}/{msg_number:03d}{current_name[0]}.png') 
        # update time and msg_number for saving

        approx_typing_duration.write(f"{line} {len(line)} {(dt/2.5)} => {math.floor(dt/2.5)}s {(((dt/2.5)*60)%60):2f}f\n")

        current_time+=datetime.timedelta(0,seconds=dt)
    
        msg_number+=1
    approx_typing_duration.close()


if __name__=='__main__':
    filenames = get_filenames()
    for i, file in enumerate(filenames):
        with open(file, encoding="utf8") as f:
            lines = f.read().splitlines()
            f.close()
        current_time = datetime.datetime.now()
        save_images(lines, init_time=current_time, order=i)
    print("done")