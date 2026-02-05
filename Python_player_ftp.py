#### OK it's work via systemctl
import datetime
import os
from pathlib import Path
import socket
import sys
from time import sleep
import netifaces as ni
from pyftpdlib.authorizers import DummyAuthorizer # sudo apt install python3-pyftpdlib
from pyftpdlib.handlers import FTPHandler
from pyftpdlib.servers import FTPServer
import logging
import ipaddress
from PyThreadKiller import PyThreadKiller # git clone https://github.com/kumarmuthu/PyThreadKiller.git
import time
import def_sessions
import subprocess

ACTIVE_PORT = 2936 # ntv_settings
PASSIVE_PORTS_1 = 2937 # ntv_settings
PASSIVE_PORTS_2 = 2938 # ntv_settings
INCOMING = "/mem/incoming"

interface = "NONE"
local_ip = "NO_IP"

own_dir = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(own_dir,"ftp_server.log")

log_path = '/mem/start.log'
try:
    with open(log_path, 'w') as f:
        start_line = str(time.ctime().split(' ')[1:5]) + ' started\n'
        f.write(start_line) 
except:
    pass


def time_now():
    now = time.ctime().split(' ')[1:5]
    now = ' '.join(str(x) for x in now).replace(':', '-')
    return now

def get_ip_address_netifaces(interface_name):
    """
    Retrieves the IPv4 address for a specified network interface using netifaces.
    """
    try:
        addresses = ni.ifaddresses(interface_name)
        
        # Access the IPv4 address (AF_INET)
        # The result is a list of dictionaries; we take the first entry [0]
        # and extract the 'addr' key
        ip_address = addresses[ni.AF_INET][0]['addr']
        #breakpoint()
        #ip_address = '192.168.126.44'
        return ip_address
    except ValueError:
        return f"Interface '{interface_name}' not found or no address assigned."
    except KeyError:
        return f"No IPv4 address found for interface '{interface_name}'."

def generate_dict():
    dict_row = {
        'time':time_now(),
        'file_start': False,
        'file_stop': False,
        'end_ts': False,
        'video_num': 0,
        'self_stopped': False
                }
    return dict_row

def main():  
        
    # print(f"IP address of {interface}: {local_ip}")
    PASSIVE_PORTS = range(PASSIVE_PORTS_1, PASSIVE_PORTS_2)

    # Configure logging to a file
    logging.basicConfig(filename=LOG, level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

    # Get the pyftpdlib logger
    log = logging.getLogger('pyftpdlib')
    
    # Instantiate a dummy authorizer for managing 'virtual' users
    authorizer = DummyAuthorizer()

    # Define users and their permissions
    # add_user(username, password, homedir, perm)
    # 'perm' can be a string like "elradfmwMT" for full permissions
    authorizer.add_user("Camera", "9219660395", INCOMING, perm="elradfmwMT")

    # Allow anonymous access to a specific directory (optional)
    #authorizer.add_anonymous("/home/p14/player_workspace/rtr_sources/Python_for_player/nobody_directory")

    # Instantiate FTP handler class
    handler = FTPHandler
    handler.authorizer = authorizer
    #handler.banner = "pyftpdlib based FTP server ready."

    handler.masquerade_address = local_ip
    handler.passive_ports = PASSIVE_PORTS

    # Define the server address and port
    # "0.0.0.0" listens on all available interfaces
    address = ("0.0.0.0", ACTIVE_PORT)
    server = False
    try:
        server = FTPServer(address, handler)
    except Exception as e:
        print('Error assign server: ', e)
        with open(log_path, 'a') as f:
            f.write(f'Error assign server\n')

    # Set a maximum number of connections (optional)
    if server:
        server.max_cons = 256
        server.max_cons_per_ip = 100 # 5
        with open(log_path, 'a') as f:
            f.write(f"Starting FTP server on {address[0]}:{address[1]} with masquerade IP {local_ip}\n")
    #print(f"Starting FTP server on {address[0]}:{address[1]} with masquerade IP {local_ip}")
    # Start the FTP server
    try:        
        server.serve_forever()
        with open(log_path, 'a') as f:
            f.write("FTP server started\n")
        log.info("FTP server started")
    except Exception as e:
        with open(log_path, 'a') as f:
            f.write(f"FTP server Error {e}\n")
        log.info(e)
        if server:
            server.close_all()
    
if __name__ == "__main__":
    '''get wired interface name and local IP'''
    i_faces = ni.interfaces()
    with open(log_path, 'a') as f:
            f.write(f"i_faces {i_faces}\n")
    for i_face in i_faces:
        if i_face.find("eno1") != -1:
            interface = i_face
    with open(log_path, 'a') as f:
            f.write(f"interface {interface}\n")
    while True:
        local_ip = get_ip_address_netifaces(interface)
        try:
            ipaddress.ip_address(local_ip)
            break
        except:
            with open(log_path, 'a') as f:
                f.write(f"local_ip not found\n")
        sleep(1)
    with open(log_path, 'a') as f:
            f.write(f"local_ip {local_ip}\n")
    ''''check if directory /mem exist'''
    if os.path.exists("/mem"):        
        Path(INCOMING).mkdir(parents=True, exist_ok=True)       
    else:
        with open(log_path, 'a') as f:
            f.write(f'needs to modify file /etc/fstab\n')

    with open(log_path, 'a') as f:
        f.write(f'INCOMING {INCOMING}\n')
    if os.path.exists(LOG): # make log clean
        os.remove(LOG)
        
    '''start thread sessions'''    
    time_start=time_now()
    
    sessions_thread = PyThreadKiller.PyThreadKiller(target=def_sessions.start_session, name='sessions_manager', args=(time_start,))
    sessions_thread.start()
   
    if not sessions_thread.is_alive():
        with open(log_path, 'a') as f:
            f.write(f'session thread start problem  {time_start} \nexit... {sleep (3)} {exit()}\n')

    with open(log_path, 'a') as f:
            f.write(f'def sessions running: {sessions_thread.is_alive()}\n')
    
    main()
