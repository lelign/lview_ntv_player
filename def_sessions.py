######## #OK it's work 
import datetime
from genericpath import getmtime
import os
from pathlib import Path
import subprocess
from time import sleep
import time
from PyThreadKiller import PyThreadKiller 
import threading
import json
import glob
import re
import shutil



#dnld_video_path ='\\\\some_ip\\some_folder\\some_folder\\' # path to external samba for windows shared folder

INCOMING = "/mem/incoming"
HOME = os.path.expanduser('~')
PATTERN_SESSION = '[0-9][0-9][0-9][0-9][0-9]_'
FTP_LOG_NAME = 'ftp_server.log'
HOURS_LIMIT_MEM = 2
HOURS_LIMIT_VIDEOS = 24
PAUSE  = 2
ftp_log = 'ftp_server.log'
dwnld_mngr_err = '/mem/dwnld_mngr_err'
own_dir = os.path.dirname(os.path.abspath(__file__))
ftp_log = os.path.join(own_dir,"ftp_server.log")
sessions_log_error = "/mem/ftp_server_error.log"
INSTUCTION = os.path.join(own_dir,'Инструкция.pdf')

def find_log(file_name, search_dir=HOME):
    """Find a file by name recursively using pathlib.rglob."""
    # Create a Path object for the starting directory
    p = Path(search_dir)
    
    # Use rglob (recursive glob) with the file name
    # The pattern matches the specific file name anywhere in the directory tree
    for log_path in p.rglob(file_name):
        return log_path # Return the first match found

    return None # Return None if no file is found

def time_now():
    now = time.ctime().split(' ')[1:5]
    now = ' '.join(str(x) for x in now).replace(':', '-')
    return now

def check_incoming_usage(INCOMING, session_log):
    def get_size(INCOMING):
        total_size = 0
        for dirpath, dirnames, filenames in os.walk(INCOMING):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                # Убеждаемся, что это файл, а не ссылка (опционально)
                if not os.path.islink(fp):
                    try:
                        total_size += os.path.getsize(fp)
                    except Exception as e:
                        session_log.append('Error in check_incoming_usage :' + str(e ))
                        
        return total_size
    '''remove oldest file'''
    while get_size(INCOMING) > 1400000000: # 1571534345 <= full
        files = [os.path.join(INCOMING, filename) for filename in os.listdir(INCOMING)]
        files = [f for f in files if os.path.isfile(f)]
        oldest_file = min(files, key=os.path.getmtime)
        os.remove(oldest_file)

def generate_meta():
    meta = {
        'file': 'file_?',
        'dur': 'dur_?',
        'number': 'number_?',
        'chanks': 'chanks_?'      
            }
    return meta

def fill_meta(file_meta, dict_meta):
    lines = set(line.strip() for line in open( os.path.join(INCOMING, file_meta) ) )
    try:
        for line in lines:        
            if 'Файл' in line:
                dict_meta['file'] = line
            if 'Dur' in line:
                dict_meta['dur'] = line
            if 'НОМЕР' in line:
                dict_meta['number'] = line
            if 'chanks' in line:
                dict_meta['chanks'] = int(line.split('.')[-1])
    except Exception as e:
        #print('Error in def fill_meta', e)
        with open(sessions_log_error, 'a') as er:
            er.write(f'Error in def fill_meta {e}')
    return dict_meta

def generate_dict(session_number):
    dict_row = {
        'time':time_now(),
        'name':session_number,
        'file_start': False,
        'file_stop': False,
        'end_ts': False,
        'video_arr': [],
        'meta': generate_meta(),
        'session_dnld_complete': False,
        'time_left': 0,
        'time_out': False
                }
    return dict_row
                    
def remove_old_files(directory, delete_hours):
    cutoff_time = time.time() - delete_hours
    for entry in os.scandir(directory):
        if entry.is_file():
            try:
                file_mtime = entry.stat().st_mtime
                if file_mtime < cutoff_time:
                    os.remove(entry)
            except:
                pass

def session_thread(dict_current, videos: str, gif_dir: str, session_log:list[str], prev_dir: str):
    {
    '''
        dict_current = {
        'time':time_now(),
        'name':'name ?',
        'file_start': False,
        'file_stop': False,
        'end_ts': False,
        'video_arr': [],
        'meta': generate_meta(),
        'session_dnld_complete': False,
        'time_out': False
                }
        print(key, ':', dict_current[key])
    '''        
    }

    
    current_thread_name = dict_current['name']
    dict_current['time'] = time_now()
    countdown_seconds = 60 # time_out for session = 60
    arr_current_thread_name = []
    block_prev_int = int(1)
    while True:  
        '''parse line in frp_server.log about session condition'''
        log_lines = set(line.strip() for line in open(ftp_log))
        for line in log_lines:
            '''restart timer'''
            if current_thread_name in line and line not in arr_current_thread_name:
                arr_current_thread_name.append(line)
                countdown_seconds = 60
            if 'RNTO' in line and current_thread_name in line and 'ready_' in line:                
                if '-file_start' in line:
                    dict_current['file_start'] = True
                    try:
                        dict_current['meta'] = fill_meta(os.path.join(INCOMING,('ready_' + current_thread_name + '-file_start')), dict_current['meta'])
                    except:
                        pass
                if '_stop' in line:
                        dict_current['file_stop'] = True
                        if not dict_current['file_start']:
                            try:
                                dict_current['meta'] = fill_meta(os.path.join(INCOMING,('ready_' + current_thread_name + 'stop')), dict_current['meta'])
                            except:
                                pass
                if '-end.ts' in line:
                        dict_current['end_ts'] = True
                if '.ts' in line and 'RNTO' in line and line.split(' ')[9] not in dict_current['video_arr']:
                        dict_current['video_arr'].append(line.split(' ')[9])
        
        '''sort video array'''
        dict_current['video_arr'] = sorted(dict_current['video_arr'])
        
        '''self stop'''
        if dict_current['file_start'] and dict_current['file_stop'] and dict_current['end_ts']:
            dict_current['session_dnld_complete'] = True
            dict_current['time_out'] = countdown_seconds
            break
        
        '''session timeout'''
        if countdown_seconds <= 2:
            dict_current['time_out'] = True
            break
        countdown_seconds -= 1
        dict_current['time_left'] = countdown_seconds
        
        '''generate prev'''        
        if len(dict_current['video_arr']) > 0:
            try:
                if len(dict_current['video_arr']) > block_prev_int: # block
                    block_prev_int = len(dict_current['video_arr'])
                    generate_prev_video(prev_dir, dict_current, session_log)
            except Exception as e:
                session_log.append('Error generate prev ' + str(e))
                #breakpoint()
                            



        time.sleep(2)  #### !!!!
        
    '''assign name of output video'''    
    if len(dict_current['video_arr']) > 0:        
        destination_file = os.path.join(INCOMING, 
                (            
                    str(dict_current['meta']['file']).replace('Файл', '').strip() + ' ' + 
                    str(dict_current['meta']['dur']).replace(':', '-').strip() + ' ' + 
                    str(dict_current['meta']['number']) + 
                    ' c-' + str(dict_current['meta']['chanks']) + 
                    ' v-' + str(len(dict_current['video_arr'])) + 
                    ' s-' + str(dict_current['name']).replace('_', '').strip() + 
                    '.ts'
                )
                                        )
        if dict_current['meta']['file'] == 'file_?': # получена часть видео (нет начала и окончания)
            destination_file = os.path.join(INCOMING,
                (
                    'фрагмент 0 принят ' + time_now() + ' ' +
                    'Dur XX-XX-XX-XX ' +
                    'НОМЕР XX ' +
                    ' c-XX' + 
                    ' v-' + str(len(dict_current['video_arr'])) +
                    ' s-' + str(dict_current['name']).replace('_', '').strip() + '.ts'               
                )
                                                )
            '''report failed session'''
            text_problem  = 'получена часть видео (нет начала и окончания)'
            text_problem  = 'получена часть видео'
            write_problems(videos, dict_current, text_problem)
            session_log.append('write_problems ' + text_problem)
            
                    
        if not '_101' in dict_current['video_arr'][0] or not '-end.ts' in dict_current['video_arr'][-1]:
            destination_file = os.path.join(INCOMING,
                (
                    'фрагмент 0 ' + 
                    str(dict_current['meta']['file']).replace('Файл', '').strip() + ' ' + 
                    str(dict_current['meta']['dur']).replace(':', '-').strip() + ' ' + 
                    str(dict_current['meta']['number']) + 
                    ' c-' + str(dict_current['meta']['chanks']) + 
                    ' v-' + str(len(dict_current['video_arr'])) + 
                    ' s-' + str(dict_current['name']).replace('_', '').strip() + 
                    '.ts'               
                )                                        
                                            )
            '''report failed session'''
            text_problem  = 'получен фрагмент видео (нет окончания)'
            text_problem  = 'получен фрагмент видео'
            if not '_101' in dict_current['video_arr'][-1]: # нет начала
                text_problem  = 'получен фрагмент видео (нет начала)'
                text_problem  = 'получен фрагмент видео'
            write_problems(videos, dict_current, text_problem)
            session_log.append('write_problems ' + text_problem)
            
        '''compile & delete video_ts'''        
        #breakpoint()  PROBLEM TO DELETE <ready>
        try:
            with open(destination_file, 'wb') as outfile:
                for fname in dict_current['video_arr']:
                    with open(fname, 'rb') as infile:
                        shutil.copyfileobj(infile, outfile) # <= compile *.ts files into destination_file.ts
                    os.remove(fname)                        # <= delete
        except Exception as e:
            session_log.append('Error compile & delete video_ts ' + str(e))
        #breakpoint()
        '''remove line from ftp_log''' 
        with open(ftp_log, 'r') as file:
            lines = file.readlines()
        with open(ftp_log, 'w') as file:
            for line in lines:
                if current_thread_name not in line:
                    try:
                        file.write(line)
                    except Exception as e:
                        session_log.append('Error session_thread rewrite ftp_log ' + str(e))
        '''concatination'''
        output = os.path.join(videos, os.path.basename(destination_file))  
        output = output.replace('.ts','.mp4')
        '''in concatinotion needs check duration and fragment return int'''         
        concatination, concatination_output_video = make_concatination(destination_file, output, videos, session_log, dict_current)
        '''make gif'''
        if concatination > 0:
            session_log.append('concatination OK:\t'+ output)
            input_mp4 = output
            dur = str(dict_current['meta']['dur']).replace(':', '-').strip()
            numb = str(dict_current['meta']['number'])
            output_gif = os.path.join(gif_dir, (numb +' ' + dur + '.gif'))
            gif = make_gif_for_telebot(concatination_output_video, output_gif, gif_dir, session_log)
            if gif > 0:
                session_log.append('GIF OK' )
            else:
                session_log.append('GIF NG' )
        else:
            session_log.append('NO concatination: ' + str(concatination))
    
    else:
        '''report failed session'''
        text_problem  = 'не удалось получить видео'
        write_problems(videos, dict_current, text_problem)
        session_log.append('write_problems ' + text_problem)
    
def make_gif_for_telebot(input_mp4: str, output_gif: str, gif_dir:str, session_log:list[str], 
                        start_time="00:00:01", duration="5", fps=1, scale="320:-1"):
    i_r = False
    if os.path.isfile(input_mp4):   
        palette_file = "palette.png"
        palette_command = [
                        'ffmpeg', '-y', '-ss', start_time, '-t', duration, '-i', input_mp4,
                        '-vf', f'fps={fps},scale={scale}:flags=lanczos,palettegen',
                        palette_file
                        ]
        gif_command = [
                    'ffmpeg', '-y', '-ss', start_time, '-t', duration, '-i', input_mp4,
                    '-i', palette_file,
                    '-filter_complex', f'fps={fps},scale={scale}:flags=lanczos[x];[x][1:v]paletteuse',
                    output_gif
                    ]
        result = False
        try:
            result = subprocess.run(palette_command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            result = subprocess.run(gif_command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
        except subprocess.CalledProcessError as e:
            er = str(e.stderr.decode)
            session_log.append('ffmpeg gif Error fmpeg execution ' + er)
        except FileNotFoundError:
            session_log.append('ffmpeg gif Error fmpeg executable not found')
        finally:
            if os.path.exists(palette_file):
                os.remove(palette_file)
        
        
        if result.returncode == 0:        
            for i in reversed(range(0, 5)):
                if os.path.isfile(output_gif):
                    i_r = True                
                    break                     
                time.sleep(1)
            if i == 0:
                session_log.append('ffmpeg gif Error output_mem not found')
        else:
            session_log.append('ffmpeg gif Error result.returncode')
    else:
        session_log.append(f'ffmpeg gif Error no such file {input_mp4}')
        #breakpoint()
    return i_r
    
def make_concatination(input_ts, output_mp4, videos, session_log: list[str], dict_current: dict): 
    output_name = time_now() + '.mp4'
    output_mem = os.path.join(INCOMING, output_name)
    command = [
            'ffmpeg',
            '-i', input_ts,  # Input file
            '-map', '0:v',
            '-map', '0:a',
            '-c', 'copy',
            output_mem,  # Output file
            '-y', '-hide_banner', '-loglevel', 'quiet'        
            ]
    result = False
    try:
        result = subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    except subprocess.CalledProcessError as e:        
        session_log.append('ffmpeg Error 1'+ str(e.returncode))
    except FileNotFoundError:
        session_log.append('ffmpeg Error 2 FileNotFoundError')        
    i_r = 0
    if result:        
        for i in reversed(range(0, 5)):
            if os.path.isfile(output_mem): # add replace duration and check name for fragment's
                dura_tion = ffprobe_get_duration(output_mem, session_log) # <= get duration
                '''
                здесь проверяем наличие файла output_mp4 (in videos found by dict_current['name'])
                если файла output_mp4 нет, то в имени меняем duration , 
                если файл есть и начинается с <фрагмент>, добавляем номер фрагмента + 1 и в имени меняем duration
                если файл есть и не начинается с <фрагмент>, то добавляем <new>
                '''
                output_mp4 = update_name(videos, dict_current, dura_tion, output_mp4)
                shutil.move(output_mem, output_mp4) 
                i_r = i               
                break                     
            time.sleep(1)
        if i == 0:
            session_log.append('ffmpeg Error output_mem not found')
    else:
        session_log.append('ffmpeg Error: no result')
        #breakpoint()
    #breakpoint()
    return i_r, output_mp4

def ffprobe_get_duration(video_mp4: str, session_log: list):
    duration = '??-??-??-??'
    if os.path.isfile(video_mp4):
        command = [
            'ffprobe', '-v', 'error', '-show_entries', 'format=duration',
            '-sexagesimal', '-of', 'default=noprint_wrappers=1:nokey=1',
            video_mp4   
            ]        
        try:        
            duration_result = subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        except subprocess.CalledProcessError as e:
            session_log.append('An Error occurred during ffprobe execution:' + str(e.stderr.decode()))
        except FileNotFoundError:
            session_log.append("Error: ffmpeg executable not found. Please ensure ffmpeg is installed and in your PATH.")
        if duration_result.returncode == 0:
            duration = duration_result.stdout.decode('utf -8').replace(':','-').replace('.','-').split('-')
            duration[0] = str('0') + duration[0]
            duration[-1] = duration[-1][:2]
            duration = "-".join(str(num) for num in duration)
        else:
            session_log.append("Error ffmpeg duration_result.returncode")     
    return duration

def update_name(videos: str, dict_current: dict, dura_tion: str, video_mp4: str):
    fragment = 'фрагмент'
    duration = 'Dur'
    pattern_session = dict_current['name'].replace('_', '').strip()
    pattern = os.path.join(videos, f"*{pattern_session}*")
    found_names = glob.glob(pattern)
    #name_updated_number_fragment_duration = video_mp4
    if len(found_names) > 0:
        try:
            found = found_names[-1]   
            index = found.find(fragment)
            substring_after_fragment = found[index + len(fragment):].strip()
            name_updated_number_fragment = (
                                            fragment + ' ' + 
                                            str( int(substring_after_fragment.split(' ')[0]) + 1 ) + ' ' + 
                                            " ".join(substring_after_fragment.split(' ')[1:])
                                            )
            index = name_updated_number_fragment.find(duration) 
            name_updated_number_fragment_duration = (
                                                    name_updated_number_fragment[:index] + ' ' + 
                                                    duration + ' ' + 
                                                    dura_tion + ' ' + 
                                                    str(dict_current['meta']['number']) +
                                                    ' c-' + str(dict_current['meta']['chanks']) + 
                                                    ' v-' + str(len(dict_current['video_arr'])) + 
                                                    ' s-' + str(dict_current['name']).replace('_', '').strip() + 
                                                    '.mp4'
                                                    )
        except:
            basename = os.path.basename(video_mp4)
            parent_dir = os.path.dirname(video_mp4)
            name_updated_number_fragment_duration = os.path.join(parent_dir, ('new ' + basename))
    else: 
        index = video_mp4.find(duration) 
        name_updated_number_fragment_duration = (
                                                video_mp4[:index] + ' ' + 
                                                duration + ' ' + 
                                                dura_tion + ' ' + 
                                                str(dict_current['meta']['number']) +
                                                ' c-' + str(dict_current['meta']['chanks']) + 
                                                ' v-' + str(len(dict_current['video_arr'])) + 
                                                ' s-' + str(dict_current['name']).replace('_', '').strip() + 
                                                '.mp4'
                                                )
    #breakpoint()
    return name_updated_number_fragment_duration

def write_problems(videos: str, dict_current: dict, text_problem: str):
    report = os.path.join(videos, 'проблемы.txt')
    if not os.path.isfile(report):
        with open(report, 'w'): # like touch file
            pass
    with open(report, 'r') as f_read:
        problems_content = f_read.read()
    with open(report, 'w') as f:
        f.write(time_now() + ' ' + text_problem + '\n')
        f.write('\tв галерее приложения на смартфоне указан как: ' + str(dict_current['meta']['number']) + '\n')
        f.write('\t' + str(dict_current['meta']['file'])  + '\n')
        f.write('\tпродолжительность ' + str(dict_current['meta']['dur'])  + '\n')
        f.write('\n')
        f.write(problems_content)

def generate_prev_video(prev_dir:str, dict_current: dict, session_log):
    prev_file_out = os.path.join(
                                prev_dir, 
                                        (
                                        'preview_'  + 
                                        str(len(dict_current['video_arr'])) + ' ' +
                                        str(dict_current['meta']['file']).replace('Файл', '').strip() + ' ' +
                                        str(dict_current['meta']['number']) + 
                                        ' c-' + str(dict_current['meta']['chanks']) + 
                                        ' v-' + str(len(dict_current['video_arr'])) + 
                                        ' s-' + str(dict_current['name']).replace('_', '').strip() + 
                                        '.mp4'
                                        ) 
                                )
    temp_prev_in_mem = os.path.join(INCOMING, 
                                    'prev_' + 
                                    time_now() +' ' +  
                                    str(dict_current['name']).replace('_', '').strip() +
                                    '.ts'
                                    )
    if os.path.isfile(temp_prev_in_mem):
        os.remove(temp_prev_in_mem)
    with open (temp_prev_in_mem , 'wb') as f: # touch file temp_prev_in_mem
        pass
    '''compile'''
    with open(temp_prev_in_mem, 'wb') as outfile:
            for fname in dict_current['video_arr']:
                with open(fname, 'rb') as infile:
                    shutil.copyfileobj(infile, outfile) # <= compile *.ts
    
    command = [
            'ffmpeg',
            '-i', temp_prev_in_mem,  # Input file prev*.ts
            '-map', '0:v',
            '-map', '0:a',
            '-c', 'copy',
            prev_file_out,  # Output file
            '-y', '-hide_banner', '-loglevel', 'quiet'        
            ]
    result = False
    try:
        result = subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    except subprocess.CalledProcessError as e:        
        session_log.append('ffmpeg prev Error 1'+ str(e.returncode))
    except FileNotFoundError:
        session_log.append('ffmpeg prev Error 2 FileNotFoundError')
    if result.returncode == 0:
        shutil.move(temp_prev_in_mem, prev_file_out) # move file from INCOMING to videos_out)        
    else:
        session_log.append('ffmpeg prev Error result.returncode')
                    
def get_telebot_presets(presets_bot:dict):
    '''
    presets_bot = {
                'server_ip': '85.143.160.171',
                'server_port': '2935',
                'server_user': 'Camera',
                'server_password': '9219660395',
                'video_clip': 'video_clip.mp4',
                'logo': 'logo.jpg',
                'INCOMING': '/mem/incoming',
                'bot_token': '6730068258:AAEAHufqdPzZOd_WjUti-ZXcYIJtx3iRxyE',
                'bot_group_id': '-5146713374',
                'bot_group_name': '18_01_2026_test_group', 
                'bot_name': '18_01_2026_test_bot'     
                }
    '''
    
    if os.path.isfile('presets.txt'):
        presets_txt = 'presets.txt'
        '''parse lines in fpresets.txt'''
        presets_lines = set(line.strip() for line in open(presets_txt))
        search_presets = (
                            'server_ip',
                            'server_port',
                            'server_user',
                            'server_password',
                            'video_clip',
                            'logo',
                            'INCOMING',
                            'bot_token',
                            'bot_group_id',
                            'bot_group_name', 
                            'bot_name'
                        )        
        for line in presets_lines:
            for search in search_presets:
                if search == line.split(' ')[0].strip():
                    presets_bot[search] = line.split(' ')[1].strip()
        if not os.path.isfile( presets_bot['logo'] ):
            presets_bot['logo'] = False
        if not os.path.isfile( presets_bot['video_clip'] ):
            presets_bot['video_clip'] = False
                
    else:
        presets_bot = False
    return presets_bot

'''START IS HERE'''
def start_session(time_start):
    global ftp_log
    sessions = []
    threads = []
    dicts = []
    session_log = []
    #ftp_log = find_log(FTP_LOG_NAME, '.')
    '''
    presets_bot = {
                'server_ip': '',
                'server_port': '',
                'server_user': '',
                'server_password': '',
                'video_clip': '',
                'logo': '',
                'INCOMING': '',
                'bot_token': '',
                'bot_group_id': '',
                'bot_group_name': '', 
                'bot_name': ''     
                }
    presets_bot = get_telebot_presets(presets_bot)
    if presets_bot:   
        for key in presets_bot.keys():
                    print(key, ': ', presets_bot[key])
    else:
        #print('no file presets.txt with presets, exit...')
        exit()
    '''
    
    
    while True: # wait for ftp_log
        #ftp_log = find_log(FTP_LOG_NAME, '.')
        try:
            if os.path.isfile(ftp_log):            
                break
        except:
            #print('wait for ftp log')  
            time.sleep(3)
    
    while True: # neverending iteration
        try:
            os.mkdir ( os.path.join(os.path.expanduser('~'), 'Videos'),  mode=0o777)
        except Exception as e:
            pass
        videos= '/media/Videos'
        try:
            os.mkdir ( os.path.join(videos, 'GIF'),  mode=0o777)
        except Exception as e:
            pass    
        gif_dir= '/media/Videos/GIF'
        try:
            os.mkdir ( os.path.join(videos, 'PREV'),  mode=0o777)
        except Exception as e:
            pass    
        prev_dir = '/media/Videos/PREV'
        if os.path.isfile(INSTUCTION):
            instruction = os.path.join(videos, 'Инструкция.pdf')
            try:
                if not os.path.isfile(instruction):
                    shutil.copy(INSTUCTION, instruction)
            except:
                pass
        '''check <df> incoming'''
        check_incoming_usage(INCOMING, session_log)        
        '''remove files older than hours_limit'''
        delete_hours = HOURS_LIMIT_MEM*3600
        remove_old_files(INCOMING, delete_hours)
        delete_hours = HOURS_LIMIT_VIDEOS*3600
        remove_old_files(videos, delete_hours)
        remove_old_files(gif_dir, delete_hours)
        remove_old_files(prev_dir, delete_hours)
        '''reset session log'''
        len_session_log = len(session_log)
        if len_session_log > 300 or len(sessions) == 0:
            session_log = []
            session_log.append(time_start)
            session_log.append('ftp log:' + os.path.abspath(ftp_log))
        len_sessions_on_start = len(sessions)
        '''parse lines in ftp_server.log about new session's name'''
        log_lines = set(line.strip() for line in open(ftp_log))        
        for line in log_lines:
            completed_in_line = ''
            try:
                completed_in_line = line.split(' ')[10].split('=')[1]
            except:
                pass
            if completed_in_line == '1':
                session_number = re.search(PATTERN_SESSION, line).group()
                if session_number not in sessions:
                    sessions.append(session_number)
                    dict_current = generate_dict(session_number)
                    thread = PyThreadKiller.PyThreadKiller(target=session_thread, 
                                                            name=session_number, 
                                                            args=(
                                                                dict_current, 
                                                                videos, 
                                                                gif_dir, 
                                                                session_log,
                                                                prev_dir,
                                                                )
                                                            )
                    thread.start()
                    threads.append(thread)
                    dicts.append(dict_current)
                    time.sleep(1)
        if len_sessions_on_start != len(sessions):
            for session in sessions:
                session_log.append('session: ' + session)
            session_log.append('total sessions: ' + str(len(sessions)))
        
        '''monitoring'''
        for t in threads:
            for d in dicts:
                if t.is_alive:
                    if d['name'] == t.name:
                        for k in d.keys():
                            session_log.append(k + ': \t\t\t' + str(d[k]))
                else:
                    try:
                        dicts.remove(t.name)
                        threads.remove(t.name)
                        sessions.remove(t.name)
                    except Exception as e:
                        session_log.append('Error remove object' + str(e))            
                
        '''show session log if it's not empty'''
        ''''''
        if len(session_log) > len_session_log:
            len_session_log = len(session_log)
            os.system('clear')
            for log in session_log:
                if 'Error' in log:
                    with open(sessions_log_error, 'a') as err:
                        err.write(log)
                
        
        
        '''PAUSE'''
        for i in reversed(range(1, PAUSE)):                     
            time.sleep(1)
            
        '''clean log'''
        clean_log = True
        for t in threads:
            if t.is_alive:
                clean_log = False
                break
        if clean_log:
            for m in session_log:
                session_log.remove(m)
            session_log.append(time_start)
            session_log.append('ftp log:' + os.path.abspath(ftp_log))
        
        
        




























#start_session('local')








'''
# Use '.' for the current directory, or specify a path like 'my_folder'
p = Path(INCOMING) 

# Iterate over all entries in the directory
for entry in p.iterdir():
    if entry.is_file():
        print(entry.name)



'''
