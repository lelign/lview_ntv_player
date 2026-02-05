# ok it's work
import re
import sys
import os
from os import listdir
import telepot

from telepot.loop import MessageLoop
from telepot.namedtuple import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, ForceReply
import time
from datetime import datetime,timezone
import subprocess
import requests


bot_link = 'https://t.me/trt_temp_player_bot'
group_id = -5085276946
bot_name ='<в боте>'
bot_token = '8536464536:AAHvHPeBNM-x_jfNX19mWBrKNxvhHm_JesA'
group_id = -5085276946 # Remember the negative sign for groups

def telegram_bot_sendtext(bot_message):
    
    send_text = f'https://api.telegram.org/bot{bot_token}/sendMessage?chat_id={group_id}&parse_mode=Markdown&text={bot_message}'
    
    response = requests.get(send_text)
    return response.json()

#test = telegram_bot_sendtext("Hello from my Python bot!")  # OK
#print(test)

bot = telepot.Bot(bot_token)
group_message = 'НАЧАЛСЯ ПРИЕМ ФАЙЛОВ = ' + 'Check out this <a href=' + bot_link + '>' + bot_name + '</a>!'
    
#bot.sendMessage(group_id, group_message, parse_mode='HTML')
markdown_text = f"посмотреть и проверить  [{bot_name}]({bot_link})"
bot.sendMessage(chat_id=group_id, text=markdown_text, parse_mode='Markdown')