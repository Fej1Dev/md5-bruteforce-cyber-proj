import socket
import threading
from hashlib import md5

def ConvertToTargetBase(a, TargetBase, chars):
    if a == 0:
        return chars[0]
    remainders = []
    while a > 0:
        remainders.append(a % TargetBase)
        a = a // TargetBase
    res = ""
    for i in range(len(remainders) - 1, -1, -1):
        res += chars[remainders[i]]
    return res

def crack_md5(start, end, possible_chars, length, TargetHash, stop_event):
    base = len(possible_chars)
    for n in range(start, end):
        if stop_event.is_set():
            return None
        st = ConvertToTargetBase(n, base, possible_chars).rjust(length, possible_chars[0])
        if md5(st.encode()).hexdigest() == TargetHash:
            stop_event.set()
            return st
    return None

class Client:
    def __init__(self, serverIP, serverPORT):
        self.my_socket = socket.socket()
        self.my_socket.connect((serverIP, serverPORT))
        
        # Assumes server sends values separated by '|' (e.g., "abc|4|5d414...|0|81")
        data = self.my_socket.recv(1024).decode().split("|")
        self.alphabet = data[0]
        self.len = int(data[1])
        self.Hash = data[2]
        self.start = int(data[3])
        self.end = int(data[4])
        self.res = None
        self.stop_event = threading.Event()

    def threadthingy(self, start, end, possible_chars, length, TargetHash):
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


