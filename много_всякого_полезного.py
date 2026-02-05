"""
download manager на машине Al_Kor_bot
Задания на скачивание.txt
добавил запуск VPN, в основном работает, иногда засада с AnyDesk
необходимо подключаться сначала через Anydesk к Fileconv машине,
а затем через RDP к Al_Kor_bot
04_12 добавил proxy_reset, без него после остановки vpn_run терялся доступ к сети
VPN start : server, vpn_status = vpn(); vpn_status; server
VPN stop : client = Hiddify_kill(); proxy = proxy_reset(); client; proxy
VPN сервис использует HiddifiCli.exe ; libcore.dll ; corrent_config.json
HiddifyCli <= клиент, для запуска необходимо наличие библиотеки libcore.dll
HiddifyCli установлен вместе с Hiddify из Microsoft Store, на самом деле это
wrapper, в котором нужно создавать профиль для подключения, профиль создается
при помощи актуального профиля для Hiddify.exe => bebra
bebra link <= получить в личном кабинете bebra в настройках для Shadowsocks
bebra <= VPN клиент для Windows, установлен на AL_KOR_BOT машине
стоит 500 рублей в месяц, авторизация через почту ignatlelekin@gmail.com
Итого должно получиться два json файла, один с конфигурацией клиента (s_vpn.json),
другой с правилами авторизации (current_config_json)
после того, как убит процесс VPN необходимо сбросить proxy
ссылка для Youtube:
https://www.youtube.com/watch?v=IyUuHBSheRI # IL 76 3 min
Youtube:
аккаунт videofiles.mp4@gmail.com
pass wosem8127155676
привязан к номеру +79013155676
резервный адрес ignatlelekin@gmail.com
для процесса YT-DLP:
08_12 добавил '--cookies','cookies.txt', файл получен через расширение chrome
 Get cookies.txt LOCALLY на AL_KOR_BOT машине
"""
    
import threading
import time
from PyThreadKiller import PyThreadKiller
import os
import glob
import time
##from urllib.parse import urlparse
from string import ascii_letters
import pickle
import subprocess
import sys
from winreg import * # for proxy reset
import re
import def_tass_disk_downloader
import def_mail_disk_downloader
import def_yandex_disk_downloader
import def_yt_dlp_downloader
import def_drive_google_downloader
import math
import glob
import socket
from os.path import getmtime
import datetime

def convert_size(size):
    int_size = False
    try:
        int_size = int(size)
    except:
        pass
    if int_size:
       if int_size == 0:
           return "0B"
       size_name = ("B", "KB", "MB", "GB", "TB", "PB", "EB", "ZB", "YB")
       i = int(math.floor(math.log(int_size, 1024)))
       p = math.pow(1024, i)
       s = round(int_size / p, 2)
       return "%s %s" % (s, size_name[i])
    elif 'str' in str(type(size)):
        return size
    else:
        return '--:--'
    
def client_exist():
    client_exist = False
    proc_find = [
        'tasklist',
        '|',
        'findstr',
        '/B',
        '/I',
        'HiddifyCli'
        ]
    client_exist = False
    HiddifyCli = []
    proc_HiddifyCli = subprocess.Popen(proc_find, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, shell=True)
    for line in iter(proc_HiddifyCli.stdout.readline, ''):
        line_d = line.decode('1251')
        if 'HiddifyCli' in line_d:
            client_exist = True
            HiddifyCli.append(line_d)
        if len(line_d) == 0:
            break
    return client_exist

def Hiddify_kill():
    proc_find = [
        'tasklist',
        '|',
        'findstr',
        '/B',
        '/I',
        'HiddifyCli'
        ]
    client_exist = False
    HiddifyCli = []
    proc_HiddifyCli = subprocess.Popen(proc_find, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, shell=True)
    for line in iter(proc_HiddifyCli.stdout.readline, ''):
        line_d = line.decode('1251')
        if 'HiddifyCli' in line_d:
            client_exist = True
            HiddifyCli.append(line_d)
        if len(line_d) == 0:
            break
    proc_HiddifyCli.kill()
##    print('HiddifyCli :',HiddifyCli)     

    if client_exist:
        opt_kill = [
                    'taskkill',
                    '/F',
                    '/IM',
                    'HiddifyCli.exe'
                    ]
        HiddifyCli_kill = []
        proc_kill = False
        for proc in HiddifyCli:
            proc_kill = subprocess.Popen(opt_kill, stdout=subprocess.PIPE,
                                          stderr=subprocess.STDOUT, shell=True)
            for line in iter(proc_kill.stdout.readline, ''):
                line_d = line.decode('1251')
                if 'HiddifyCli' in line_d:
                    HiddifyCli_kill.append(line_d)
                if len(line_d) == 0:
                    break
            proc_kill.kill()
    return len(HiddifyCli)

def vpn():
    vpn_option = [
        'HiddifyCli',
        'run',
        '-c',
        current_config_json,
        '-d',
        s_vpn_json        
        ]
    server = 'server_?'
    connected = False
    decode = []
    
    global vpn_run
    vpn_run = subprocess.Popen(vpn_option, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, shell=True)
    for line in iter(vpn_run.stdout.readline, ''):
            try:
                line_d = line.decode('1251')
                decode.append(line_d)
##                print('len_decode :', len(decode), ' last line :', decode[-1])
                if '"server":' in line_d:
                    server = line_d.strip()
                if 'STOPPED' in line_d:
                    connected = False
                    vpn_run.kill()
                    break
                if 'INFO CORE STARTED' in line_d:
                    connected = True
                    break
                if len(line_d) == 0:
                    connected = False
                    break
  
            except Exception as e:
                print(e)
            sys.stdout.flush() # clean buffer
    return server, connected

def proxy_reset():
    try:
        proxy = "127.0.0.1:12334" # value from bebra
        status = 0 # 1 ENABLED
        keyVal = 'Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings'
        key = OpenKey(HKEY_CURRENT_USER, keyVal, 0, KEY_ALL_ACCESS)
        SetValueEx(key, "ProxyServer", 0, REG_SZ, proxy)
        SetValueEx(key, "ProxyEnable", 0, REG_DWORD, status)    
        CloseKey(key)
        return True
    except:
        return False

def time_now():
    now = time.ctime().split(' ')[1:5]
    now = ' '.join(str(x) for x in now).replace(':', '-')
    return now

def upload_data_base(row):
    while True:
        try:
            if not os.path.exists(bin_file): #wb
                with open(bin_file, "wb") as file:   # Pickling
                    pickle.dump(row, file, protocol=pickle.HIGHEST_PROTOCOL)
            else:
                with open(bin_file, "ab") as file:   # Pickling
                    pickle.dump(row, file, protocol=pickle.HIGHEST_PROTOCOL)
##                pickle.dump(row, file)
            file.close()
            break
        except Exception as e:
            print(e)
##            time.sleep(1)

def db_has(u, author):
    if os.path.exists(bin_file):
        status = []
        exist = False
        try:
            with open(bin_file, "rb") as file: # check data_base
                try:
                    row = pickle.load(file)
                except Exception as e:
                    print(e)
##                     os.remove(bin_file)
##                     exit()
        except:
            pass
        try:
            with open(bin_file, "rb") as file:
                while True:
                    try:
                        row = pickle.load(file)
                        last_event = row
                        status.append(row)
                        if row['url'] == u and row['author'] == author:
##                            print('here :',u, ' ' , author)
##                            breakpoint()
                            exist = True
                            break                    
                    except EOFError:
                        break
        except Exception as e:
                print(e)
    return exist, status, last_event


def allowed(all_threads, threadings):
    find = False
    for t in all_threads:
        if t.is_alive():
            for thr in threadings:
                t_name_split = t.name.split(' ')[1:][-1]
                if thr == t_name_split:
                    find = True                    
    if find:
        return False
    return True


def generate_dict():
    dict_row = {
        'time':'time_?',
        'url':'url_?',
        'author':'author_?',
        'name':'name_?',
        'size':'size_?',
        'status':False,
        'file_path':'file_path_?',
        'log':'log_?',
        'dnld_video_path':dnld_video_path,
        'file_errors_path':file_errors_path
                }
    return dict_row

def write_warning(warning):
    error_string = []
    error_string.append(time_now())
    error_string.append(warning)
    with open(dwnld_mngr_err, "a") as f:        
                for line in error_string:
                    f.write(line + '\n')

def remove_old_files():
    def delete(obj):
        if os.path.exists(obj):
            try:
                os.remove(obj)
                print('deleted file :', obj)
            except:
                if os.path.isdir(obj):
                    try:
                        os.removedirs(obj)
                        print('deleted folder :', obj)
                    except:
                        pass
                else:
                    pass
##                print(str(e))
##                breakpoint()
##                pass
        
    if os.path.exists(dnld_video_path):    
        utc_datetime = datetime.datetime.utcnow()        
        for root, dir, files in os.walk(dnld_video_path):
            for file in files:
                obj = os.path.join(root, file)
                if os.path.exists(obj) and not instruction in obj:
                    file_modificated =  datetime.datetime.fromtimestamp(getmtime(obj))
                    if (utc_datetime - file_modificated).days > int_days:
                        delete(obj)
                        
            root_modificated =  datetime.datetime.fromtimestamp(getmtime(root))
##            print('here dir :', dir)
            if (utc_datetime - root_modificated).days > int_days:
                for d in dir:
                    delete(os.path.join(root, d))
                delete(root)


''' VARIABLES ON START '''
vpn_list = ['instagram.com', 'youtube.com', 'youtu.be']
dnld_video_path ='\\\\10.199.200.105\\Work\\ВИДЕО_ДЛЯ_ЭФИРА\\ВИДЕО_СКАЧАНО_БОТОМ\\'
int_days = 7 # 7 days
if socket.gethostname() == 'AlKorBot2':
    dnld_video_path = os.path.expanduser('~\Videos')
    int_days = 1  # 1 day
tasks_to_dwnld = 'задан'
dwnld_base = 'dwnld_base.bin'
author = 'NO_NAME'
file_errors = 'Ошибки загрузки.txt'
file_errors_path = file_errors
warning = 'WARNING.txt'
instruction = 'Инструкция.pdf'
man_ref = 'man_ref.pdf'
dwnld_mngr_err = os.path.join(dnld_video_path, warning)
archives = ['disk.tass.ru', 'aovad.net' ]
bin_file = dwnld_base #os.path.join(dnld_video_path, dwnld_base)
HiddifyCli = 'HiddifyCli' # vpn client HiddifyCli.exe
current_config_json = 'current-config.json' # vpn client authorize
s_vpn_json = 's_vpn.json' # vpn clien configuration
server = False
connected = False
mail = []
yandex = []
tass = []
yt = []
yt_vpn = []
drive_google = []
tot_list = []
tot_list_m = []
all_threads = []
##row_status_m = ''

    
''' MAIN CICLE '''
while True:
    
    if not os.path.isfile(
        os.path.join(dnld_video_path, instruction)
        ):
        com = 'copy ' + man_ref + ' ' + os.path.join(
                                            dnld_video_path, instruction
                                                    )
        os.system(com)
            
    if not os.path.exists(bin_file) or len(tot_list) == 0:
        dict_first = generate_dict()
        for k in dict_first.keys():
            dict_first[k] = ''
        dict_first['time'] = time_now()
        dict_first['url'] = '//'
        dict_first['status'] = 'START PROGRAMM'
        tot_list.append(dict_first)
        for el_dict in tot_list:
            dict = {}
            for key in el_dict.keys():
                dict.update({key:el_dict[key]})
            tot_list_m.append(dict)           
        upload_data_base(dict_first)
        
    tasks = []
    ta_sks = glob.glob(fr"{dnld_video_path}/*{tasks_to_dwnld}*")
    for file in ta_sks:
        if os.path.exists(os.path.join(dnld_video_path, file)):
            tasks.append(file) # list of files

    URLS_task = []
    ##regex= 'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\(\), ]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    regex = r"(?i)\b((?:https?://|www\d{0,3}[.]|[a-z0-9.\-]+[.][a-z]{2,4}/)(?:[^\s()<>]+|\(([^\s()<>]+|(\([^\s()<>]+\)))*\))+(?:\(([^\s()<>]+|(\([^\s()<>]+\)))*\)|[^\s`!()\[\]{};:'\".,<>?«»“”‘’]))"
    try: # try cause someone may be renamed file
        for task in tasks:
            author = 'NO_NAME'
            try:
                author_full_line = task.split('\\')[-1].replace('.txt','')
                if len(author) == 0:
                    author = 'NO_NAME'
                else:
                    author_split = author_full_line.split(' ')                
                    author = ' '
                    for word in author_split:
                        if tasks_to_dwnld not in word.lower():
                            author = author + word + ' '
                    author = author.strip()
                    if len(author) == 0:
                        author = 'NO_NAME'
            except:
                pass
            
                
            f = open(task, 'r').read()
            f_split_prev = f.split('\n')
            f_split = [] # clean added 17_02_2025
            for line_f in f_split_prev:
                l_f = line_f.replace('п»ї','')
                f_split.append(l_f)

            f_split = re.findall(regex,str(f_split))
            f_split = [x[0] for x in f_split]


            for line in f_split:
                url = [x for x in line.split() if x.strip(str(set(x) - set(ascii_letters))).startswith(('http', 'https', 'www'))]

                if len(url) > 0:
                    for u in url:
                        exist, status, last_event = db_has(u, author)
##                        print('exist :', exist)
                        if not exist:
                            dict ={
                                'url':u,
                                'author':author
                                }
##                            print('NOT exist :', dict)
                            URLS_task.append(dict)  # add url and author

    except:
        pass

    if len(URLS_task) > 0:
        bypass_this = False

    URLS_mail = []
    URLS_yandex = []
    URLS_tass = []
    URLS_yt_vpn = []
    URLS_yt = []
    URLS_drive_google = []
##    breakpoint()
    for url_dict in URLS_task:
        string = str(url_dict['url'])
        if '/cloud.mail' in string:
            URLS_mail.append(url_dict)
        elif '/disk.yandex' in string:
            URLS_yandex.append(url_dict)
        elif '/drive.google' in string:
            URLS_drive_google.append(url_dict)
        elif url_dict['url'].split('/')[2] in archives:
            URLS_tass.append(url_dict)
        else:
            find = False
##            vpn_list = ['instagram.com', 'youtube.com', 'youtu.be']
            for v in vpn_list:
                if v in str(url_dict['url']):
                    find = True
            if find:
                URLS_yt_vpn.append(url_dict)
            else:
                URLS_yt.append(url_dict)
   
    if allowed (            # active threads via VPN not exists
        all_threads,
        ['vpn_use']
        ): 

        if client_exist():
            client = Hiddify_kill()
##            proxy = proxy_reset()
            print(
                '\t\t\t\t\t\tVPN STOP client:', client
                )
            proxy = proxy_reset()
            if proxy:
                connected = False
                server = False
            
        '''OK mail_ru'''           
        if len(URLS_mail) > 0:
            arg_mail = []            
            for u in URLS_mail:
                dict_current = generate_dict()
                dict_current['time'] = time_now()
                dict_current['status'] = 'mail_start'
                dict_current['url'] = u['url']
                
                dict_current['author'] = u['author']
                upload_data_base(dict_current) 
                arg_mail.append(dict_current)
                tot_list.append(dict_current)
            
            mail_dwnld = PyThreadKiller(target=def_mail_disk_downloader.MAIL_RU,
                                        args=(arg_mail,))
            
            mail_dwnld.start()
            all_threads.append(mail_dwnld)
            
        '''OK yandex_disk'''
        if len(URLS_yandex) > 0:
            arg_yandex = []            
            for u in URLS_yandex:
                dict_current = generate_dict()
                dict_current['time'] = time_now()
                dict_current['status'] = 'yandex_start'
                dict_current['url'] = u['url']
                
                dict_current['author'] = u['author']
                upload_data_base(dict_current) 
                arg_yandex.append(dict_current)
                tot_list.append(dict_current)
            
            yandex_dwnld = PyThreadKiller(target=def_yandex_disk_downloader.YANDEX,
                                        args=(arg_yandex,))
            yandex_dwnld.start()
            all_threads.append(yandex_dwnld)           
            
        '''OK tass_ru'''    
        if len(URLS_tass) > 0:
            arg_tass = []            
            for u in URLS_tass:
                dict_current = generate_dict()
                dict_current['time'] = time_now()
                dict_current['status'] = 'tass_start'
                dict_current['url'] = u['url']
                
                dict_current['author'] = u['author']
                upload_data_base(dict_current) 
                arg_tass.append(dict_current)
                tot_list.append(dict_current)
                
            tass_dwnld = PyThreadKiller(target=def_tass_disk_downloader.TASS_RU,
                                        args=(arg_tass,))
 
            tass_dwnld.start()
            all_threads.append(tass_dwnld)

        if len(URLS_drive_google) > 0:
            arg_drive_google = []            
            for u in URLS_drive_google:
                dict_current = generate_dict()
                dict_current['time'] = time_now()
                dict_current['status'] = 'drive_google_start'
                dict_current['url'] = u['url']
                
                dict_current['author'] = u['author']
                upload_data_base(dict_current) 
                arg_drive_google.append(dict_current)
                tot_list.append(dict_current)
                
            google_dwnld = PyThreadKiller(target=def_drive_google_downloader.DRIVE_GOOGLE,
                                        args=(arg_drive_google,))
 
            google_dwnld.start()
            all_threads.append(google_dwnld)   
            
        '''OK'''    
        if len(URLS_yt) > 0:

            arg_yt = []            
            for u in URLS_yt:
                dict_current = generate_dict()
                dict_current['time'] = time_now()
                dict_current['status'] = 'yt_start'
                dict_current['url'] = u['url']
                dict_current['author'] = u['author']
                upload_data_base(dict_current)
                
                arg_yt.append(dict_current)
                tot_list.append(dict_current)
                
            yt_dwnld = PyThreadKiller(target=def_yt_dlp_downloader.YT_DLP,
                                        args=(arg_yt,))
            
            yt_dwnld.start()
            all_threads.append(yt_dwnld)
 
    '''OK VPN THROW'''    
    if allowed (         # active threads without VPN not exists
                all_threads,
                ['(MAIL_RU)','(YANDEX)','(TASS_RU)','(YT_DLP)', '(DRIVE_GOOGLE)']
                ):
        if len(URLS_yt_vpn) > 0:
            
            if not client_exist(): # is VPN active?
                connected = False
                server = False
                client = Hiddify_kill() 
                server, connected = vpn() # start vpn            
            
            if connected:
                print(
                   '\t\t\t\t\t\tVPN START client:', client  
                    )
##                breakpoint()           

                arg_yt_vpn = []            
                for u in URLS_yt_vpn:
                    dict_current = generate_dict()
                    dict_current['time'] = time_now()
                    dict_current['status'] = 'yt_vpn_start'
                    dict_current['url'] = u['url']                    
                    dict_current['author'] = u['author']
                    upload_data_base(dict_current) 
                    arg_yt_vpn.append(dict_current)
                    tot_list.append(dict_current)

                yt_vpn_t = PyThreadKiller(target=def_yt_dlp_downloader.YT_DLP,
                                        args=(arg_yt_vpn,))                
                yt_vpn_t.name = yt_vpn_t.name + ' vpn_use' # mark as vpn
                yt_vpn_t.start()                
                all_threads.append(yt_vpn_t)
                
            else:
                print(
                   '\t\t\t\t\t\tVPN ERROR:', client  
                    )
                write_warning('VPN ERROR')
                exit()
                
                              
    started = [] 
    stopped = []
    for t in all_threads:        
        if t.is_alive():            
            started.append(t.name)
        else:
            stopped.append(t.name)
            
    if len(started) == 0:
        
        if len(URLS_task) == 0:
            remove_old_files()
            if len(tot_list) > 1: # return on start condition
                for t_l in reversed(tot_list):
                    if t_l['status'] == 'START PROGRAMM':
                        first_dict = t_l
                        break
                tot_list = []
                tot_list_m = []
                tot_list.append(first_dict) # tot_list as on start
                for el_dict in tot_list:
                    dict = {}
                    for key in el_dict.keys():
                        dict.update({key:el_dict[key]})
                    tot_list_m.append(dict)
                
                client = Hiddify_kill()
                if client > 0:
                    print(
                       '\t\t\t\t\t\tVPN STOP client:', client  
                        )
                    proxy = proxy_reset()
                    if not proxy:                        
                        write_warning('proxy error')
                        exit()
                        
    if tot_list != tot_list_m:
        no_message = ['dnld_video_path',
                      'file_errors_path']
        for el_dict in tot_list:
            el_exist = False
            for el_dict_m in tot_list_m:
                if el_dict == el_dict_m:
                    el_exist = True
            if not el_exist:
                print('')
                for key in el_dict.keys():
                    if key not in no_message :                        
                        if 'url' in key:
                            print(
                                key, ' \t\t',
                                el_dict[key].split('/')[2]
                                )
                        elif 'name' in key:
                            if 'str' in str(type(el_dict[key])):
                                print(
                                    key, '\t\t ', el_dict[key].split(' ')[0:4]
                                    )
                            else:
                                print(
                                    key, '\t\t ', el_dict[key]
                                    )
                        elif 'file_path' in key:
                            print(
                                key, '\t ', el_dict[key].split('\\')[-1]
                                )
                            
                        elif 'time' in key:
                            print(
                                '\n',key,' ',el_dict[key],
                                ' URLS :', len(URLS_task),
                                '\nrunning threads :', str(started).replace('Thread-',' '),
                                '\nstopped threads :', str(stopped).replace('Thread-',' ')
                                )
                        elif 'size' in key:
                            print(
                                key, ' \t\t', convert_size(el_dict[key])
                                )
                        else:
                            if key != 'started' and key != 'stopped':
                                print(
                                    key, '\t\t ', el_dict[key]
                                    ) 
        for el_dict in tot_list:
            dict = {}
            for key in el_dict.keys():
                dict.update({key:el_dict[key]})
            tot_list_m.append(dict)
                
                      
    time.sleep(.2)

##def remove_old_files(dnld_video_path, days_int):
##    if os.path.exists(dnld_video_path):
##        utc_datetime = datetime.datetime.utcnow()
####        print('utc_datetime :', utc_datetime)    
####        breakpoint()
##        for obj_level_1 in os.listdir(dnld_video_path):
##            path_level_1 = os.path.join(dnld_video_path, obj_level_1)
##            print('path_level_1 :',
##              (datetime.datetime.fromtimestamp(getctime(path_level_1))- utc_datetime).days,
##                  'days_int :',
##                  days_int
##                  )
####            breakpoint()
####            print()
##            if os.path.isfile(path_level_1) and \
##               (datetime.datetime.fromtimestamp(getctime(path_level_1)) - utc_datetime).seconds > days_int:
##                if not '.ini' in path_level_1 and not '.pdf' in path_level_1:
##                    print('delete path_level_1 :', path_level_1)
####                    breakpoint()
##                    os.remove(path_level_1)
##            if os.path.isdir(path_level_1) and \
##               (datetime.datetime.fromtimestamp(getctime(path_level_1)) - utc_datetime).seconds > days_int:
##                for obj_level_2 in os.listdir(path_level_1):
##                    path_level_2 = os.path.join(path_level_1, obj_level_2)
##                    if os.path.isfile(path_level_2) and \
##                       (datetime.datetime.fromtimestamp(getctime(path_level_2)) - utc_datetime).seconds > days_int:
##                        print('delete path_level_2 :', path_level_2)
####                        os.remove(path_level_2)
##                    if os.path.isdir(path_level_2):
##                        for obj_level_3 in os.listdir(path_level_2):
##                            path_level_3 = os.path.join(path_level_2, obj_level_3)
##                            if os.path.isfile(path_level_3) and \
##                               (datetime.datetime.fromtimestamp(getctime(path_level_3)) - utc_datetime).seconds > days_int:
##                                print('delete path_level_3 :', path_level_3)
####                                os.remove(path_level_3)
##                            if os.path.isdir(path_level_3):
##                                for obj_level_4 in os.listdir(path_level_3):
##                                    path_level_4 = os.path.join(path_level_3, obj_level_4)
##                                    if os.path.isfile(path_level_4) and \
##                                       (datetime.datetime.fromtimestamp(getctime(path_level_4)) - utc_datetime).seconds < days_int:
##                                            print('delete path_level_4 :', path_level_4)
####                                            os.remove(path_level_4)
##                                try:
##                                    os.removedirs(path_level_3)
##                                    print('removed dir 3:', path_level_3)
##                                except:
##                                    pass
##                        try:
####                            os.removedirs(path_level_2)
##                            print('removed dir 2:', path_level_2)
##                        except:
##                            pass
##                try:
####                    os.removedirs(path_level_1)
##                    print('removed dir 1:', path_level_1)
##                except:
##                    pass


