# lview_telepot.py ok via systenctl
import re
import sys
import os
from os import listdir
import telepot

from telepot.loop import MessageLoop
from telepot.namedtuple import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, ForceReply
import time
from datetime import datetime,timezone, timedelta
import subprocess

own_dir = os.path.dirname(os.path.abspath(__file__))
bot_presets = os.path.join(own_dir, 'bot_presets.txt' )
if os.path.isfile(bot_presets):
    presets = set(line.strip() for line in open(bot_presets) )
else:    
    with open('/mem/telebot.log', 'w') as f:
            f.write(f'bot_presets absent\n')
    exit()
    
ftp_log = os.path.join(own_dir,"ftp_server.log")

TOKEN = ''
bot_link = ''
bot_name = ''
group_id = None
for preset in presets:
    if 'TOKEN' in preset:
        TOKEN = preset.split('=')[1]
    if 'bot_link' in preset:
        bot_link = preset.split('=')[1]
    if 'bot_name' in preset:
        bot_name = preset.split('=')[1]
    if 'group_id' in preset:
        group_id = preset.split('=')[1]
        

#print(TOKEN, ' ', bot_link,' ' , bot_name, ' ', group_id)  


incoming = '/mem/incoming'
#bot_log = '/mem/bot'
media = '/media/Videos'
#confirm = '/mem/mode'
#group_id = '-1001857796660'
#on_line = False
#mes_sent_to_group = False
limit = 120 # limit for wait event in ftp_log
#Trigger_start = '0'
#time_depth='14400' # four hours
#time_depth=7200 # two hours
gif_ext=r".gif"
mp4_ext=r".mp4"
gif_path=os.path.join(media,'GIF')
problems_txt = os.path.join(media, 'проблемы.txt')
group_message = 'ЗАКОНЧЕН'
bot_link = 'https://t.me/lview_ntvspb_bot'
bot_name ='<в боте>'
logo_jpg = os.path.join(own_dir, 'logo.jpg' )


#print ('media_path = ', media) # OK
#print ('gif_path = ', gif_path ) # OK
#print ('group_id = ', group_id) # OK

log = ''
start = datetime.now().strftime("%H_%M_%S")
log_start = '\n\nSTART ' + start + '\nbot_name ' + bot_name +\
    '\ntoken =  ' + TOKEN + '\nmedia =  ' + media
mem='/mem/'
""" for raspberry </mem/> for debian is possible use <df -t tmpfs> ,
    get dir /run/user and write files into /run/user/1000 for example
"""

utc_chat=datetime.now(timezone.utc).timestamp()

def on_chat_message(msg):
    content_type, chat_type, chat_id = telepot.glance(msg)
    flog=' '
    if msg['chat']['type'] == 'private':
        #    print (msg)
        #    print('Chat:', content_type, chat_type, chat_id)
        global group_id
        global chats
        global utc_chat
        utc_now=datetime.now(timezone.utc).timestamp()
    if utc_now - utc_chat > 10:
        utc_chat = utc_now

    list_message = [ 'text' ]
    if content_type in list_message:
        to_write = '???'
        title = 'title'
        user = msg['from']['first_name']
        time_now = datetime.now().strftime("%H_%M_%S")
        if content_type == 'text':
            flog = flog + '\nreseived ' + str(msg[content_type]) + ' from ' \
                    + user + ' ' + time_now
            #print (str(msg[content_type]))
            if str(msg[content_type]) == '/start':
                flog = flog + '\nconnected '+ user + ' ' + time_now
                to_write = 'connected'
                title = 'подключился'
            else:
                to_write = str(msg[content_type])
                title = 'сообщение'
            if str(msg[content_type]) == 'ПРИНЯТО ФАЙЛОВ':
                files_mp4=[os.path.join(media, mp4) for mp4 in os.listdir(media)
                if mp4.endswith(mp4_ext)]
                total = len(files_mp4)
                fragments = []
                patt =  r"(?<=НОМЕР )(.*)"
                mes_fragment = ''
                for file in files_mp4:
                    if 'фрагмент' in file:
                        match = re.search(patt, file)
                        if match:
                            fragments.append('\nНОМЕР ' + str(match.group(1).split(' ')[0]))
                            mes_fragment = mes_fragment +' номер: '+ str(match.group(1).split(' ')[0]) + '\n'
                len_fragments = len(fragments)
                #print(fragments)
                fragm_message = ''
                if len_fragments > 0:
                    fragm_message = '\nиз них принято как фрагменты ' + \
                                    str(len_fragments) + ' шт' + \
                                    ' '.join(fragments) + '\nповторите передачу файлов:\n' + \
                                    mes_fragment

                                    
                mess = '!\nвсего файлов за последние 24 часа : \n' +\
                        str(total) + ' шт'+ fragm_message
                bot.sendMessage(chat_id, user + mess)
                


            if str(msg[content_type]) == 'ПОКАЗАТЬ ФАЙЛЫ':
                file_list_gif = os.listdir(gif_path)
                full_list_gif = [os.path.join(gif_path, gif) for gif in file_list_gif
                if gif.endswith(gif_ext) if os.path.getsize(gif_path + '/' + gif) > 0]
                time_sorted_list = sorted(full_list_gif, key = os.path.getmtime)
                total_gif = len(time_sorted_list)
    #            print ('total_gif =', total_gif)
                if total_gif == 0:
                    bot.sendMessage(chat_id, 'НЕТ ФАЙЛОВ ДЛЯ ПОКАЗА')
                if total_gif > 0:
                    cicle=0
                    for gif_file in time_sorted_list:
                        base=os.path.basename(gif_file)
                        name=os.path.splitext(base)[0]
    #                   print('mes : ', name)
                        cicle=cicle + 1
                        if cicle == 20:
                            time.sleep(40)
                            cicle=0
                        video_send = open(gif_file, 'rb')
                        bot.sendVideo(chat_id, video_send, caption=name)


            if str(msg[content_type]) == 'ПРОВЕРИТЬ':
                    bot.sendPhoto(chat_id, photo=open(logo_jpg, 'rb'))
                    try:
                        # 1. Read the content of the file
                        with open(problems_txt, 'r', encoding='utf-8') as f:
                            problems_text = f.read()
                        
                        if not problems_text.strip():
                            #print("Error: The file is empty.")
                            #return
                            problems_text = 'Все файлы приняты успешно!'
                        # Send the message
                        # The entire content of the file is sent as a single text message.
                        bot.sendMessage(chat_id, problems_text)
                        #print(f"Message from '{problems}' sent successfully to chat ID {chat_id}.")

                    except:
                        pass

            if str(msg[content_type]) == 'Reboot':
                alarm_log = os.path.join(own_dir, 'telebot_alarm.log')
                with open(alarm_log, 'a') as f: f.write(flog +'\n')
                bot.sendMessage(chat_id, \
                user + ',\n будет выполнена перезагрузка приемника, бот будет недоступен 30 сек. \n<' \
                + str(msg[content_type]) + '> ...')
                subprocess.check_output(["sudo", "reboot"]) # REBOOT

    if content_type != 'text':
        return

    command = msg['text'][-1:].lower()

# bot start in private chat
    if str(msg[content_type]) == '/start':
        markup = ReplyKeyboardMarkup(keyboard=[
                        [KeyboardButton(text='ПРИНЯТО ФАЙЛОВ'),\
                        KeyboardButton(text='ПРОВЕРИТЬ'), \
                        KeyboardButton(text='ПОКАЗАТЬ ФАЙЛЫ')],
                    ], resize_keyboard=True)
        bot.sendMessage(chat_id, 'Здравствуйте, ' + user, reply_markup=markup)

    # write log
    with open('/mem/telebot.log', 'a') as f: f.write(flog +'\n')

with open('/mem/telebot.log', 'a') as f: f.write(log_start + '\nListening ...\n')

#def telepot_start(time_bot_start):
bot = telepot.Bot(TOKEN)
MessageLoop(bot, {'chat': on_chat_message,
                    }).run_as_thread()
smartphone_online = False
while True:
    cutoff_time = time.time() - 60
    
    for filename in os.listdir(incoming):
        file_path = os.path.join(incoming, filename)
        # Check if it is a file and get its modification time
        if os.path.isfile(file_path):
            # os.path.getmtime returns the modification time as a float (seconds since the epoch)
            start_time = os.path.getmtime(file_path)            
            # Compare the modification time with the cutoff time
            if start_time >= cutoff_time:
                event_time = datetime.now().strftime("%H:%M:%S")
                if os.path.isfile(problems_txt): # clean problems.txt
                    with open(problems_txt, 'w') as f:
                        f.write(event_time + '\n')
                #event_time = datetime.now().strftime("%H:%M:%S")
                group_message = 'НАЧАЛСЯ ПРИЕМ ФАЙЛОВ ' + event_time
                print(group_message)
                # send start
                bot.sendMessage(group_id, group_message)
                while True:
                    cicle_exit = True
                    cutoff_time_stop = time.time() - 120
                    for filename in os.listdir(incoming):
                        file_path = os.path.join(incoming, filename)
                        if os.path.isfile(file_path):
                            stop_time = os.path.getmtime(file_path)
                            if stop_time >= cutoff_time_stop:
                                cicle_exit = False
                    if cicle_exit:
                        #send stop
                        problem_video = False
                        add_mes_problem = ''
                        if os.path.isfile(problems_txt):
                            problem_lines = set(line.strip() for line in open(problems_txt))
                            patt =  r"(?<=НОМЕР )(.*)"
                            problem_video = ''

                            for line in problem_lines:
                                match = re.search(patt, line)
                                if match:
                                        #fragments.append('\nНОМЕР ' + str(match.group(1).split(' ')[0]))
                                        problem_video = problem_video +' номер: '+ str(match.group(1).split(' ')[0]) + '\n'
                            #print(str(problem_video))
                            
                            if problem_video:
                                add_mes_problem = '\nвозникли проблемы с \n' + problem_video

                        event_time_end = datetime.now().strftime("%H:%M:%S")
                        group_message = 'ПРИЕМ ФАЙЛОВ ЗАКОНЧЕН ' + event_time_end + add_mes_problem
                        group_message = f"{group_message} \n посмотреть и проверить  [{bot_name}]({bot_link})"
                        #print(group_message)
                        bot.sendMessage(chat_id=group_id, text=group_message, parse_mode='Markdown')
                        break

                    time.sleep(2)
    
    
    time.sleep(2)

    '''calculate difference between time now and time in last line ftp_log'''
    '''
    ftp_log_lines = set(line.strip() for line in open(ftp_log) )
    lines_camera = []
    diff_sec = limit + 10
    for ftp_log_line in ftp_log_lines:
        if 'Camera' in ftp_log_line:
            lines_camera.append(ftp_log_line)
    if len(lines_camera) > 0:
        last_time_event_camera = lines_camera[-1].split(' ')[0] + ' ' + lines_camera[-1].split(' ')[1].split(',')[0]
        format_string = '%Y-%m-%d %H:%M:%S'
        # print('last time event with camera :', last_time_event_camera)
        current_datetime = datetime.now()
        ftp_last_datetime = datetime.strptime(last_time_event_camera, format_string)
        difference = current_datetime - ftp_last_datetime
        diff_sec = int(
                        str(
                            difference.total_seconds()
                            )
                            .split('.')[0])
    event_time = datetime.now().strftime("%H:%M:%S") 
    send = False
    if diff_sec <= limit and not smartphone_online: #  RECEPTION STOPPED 
        group_message = 'НАЧАЛСЯ ПРИЕМ ФАЙЛОВ ' + event_time
        send = True
        smartphone_online = True
        #bot.sendMessage(group_id, group_message)
    if diff_sec > limit and smartphone_online: #  RECEPTION STOPPED 
        group_message = 'ПРИЕМ ФАЙЛОВ ЗАКОНЧЕН ' + event_time
        group_message = f"{group_message} \n посмотреть и проверить  [{bot_name}]({bot_link})"
        send = True
        smartphone_online = False
        #bot.sendMessage(group_id, group_message)
    if send:           
        bot.sendMessage(chat_id=group_id, text=group_message, parse_mode='Markdown')
    time.sleep(2)
    '''


