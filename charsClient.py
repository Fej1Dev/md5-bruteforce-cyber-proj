import socket
import threading
from hashlib import md5

def convert_to_base(a: int, target_base: int, chars: list[str]) -> str:
    if a == 0:
        return chars[0]
    remainders = []
    while a > 0:
        remainders.append(a % target_base)
        a = a // target_base
    res = ""
    for i in range(len(remainders) - 1, -1, -1):
        res += chars[remainders[i]]
    return res

def crack_md5(start: int, end: int, possible_chars: list[str], length: int, TargetHash: str, stop_event: threading.Event):
    base = len(possible_chars)
    for n in range(start, end):
        if stop_event.is_set():
            return None
        st = convert_to_base(n, base, possible_chars).rjust(length, possible_chars[0]) # this is really slow, TODO convert to base once and iterate like in md5bruteforce.py
        if md5(st.encode()).hexdigest() == TargetHash:
            stop_event.set()
            return st
    return None

class Client:
    def __init__(self, serverIP, serverPORT):
        self.my_socket = socket.socket()
        self.my_socket.connect((serverIP, serverPORT))
        
        # Assumes server sends values separated by '|' (e.g., "abc|4|5d414...|0|81")
        data = self.my_socket.recv(1024).decode().split("|") #TODO switch to json/bitmessage since '|' might be a character in the password
        self.alphabet = data[0]
        self.len = int(data[1])
        self.Hash = data[2]
        self.start = int(data[3])
        self.end = int(data[4])
        self.res = None
        self.stop_event = threading.Event()
        #TODO remove stop_event, put the client on a loop to receive from the server indefinitely
        #TODO actually start a thread with the iterations..
        #TODO send the server back a response with the results: not found = "", found = "{password}"
        

    def threadthingy(self, start, end, possible_chars, length, TargetHash): #TODO change name...
        res = crack_md5(start, end, possible_chars, length, TargetHash, self.stop_event)
        if res is not None:
            self.res = res

    # def autobotsrollout(self):
    #     mid = (self.start + self.end) // 2
    #     t1 = threading.Thread(target=self.threadthingy, args=(self.start, mid, self.alphabet, self.len, self.Hash))
    #     t2 = threading.Thread(target=self.threadthingy, args=(mid, self.end, self.alphabet, self.len, self.Hash))
    #     t1.start()
    #     t2.start()
    #     t1.join()
    #     t2.join()
    #     return self.res


