import time
import os
import sys
from flask import Flask, request, Response
import requests

app = Flask(__name__)

# ==================== কনফিগারেশন ====================
TARGET_WEBSITE = "http://127.0.0.1:8080" # তোমার আসল ওয়েবসাইটটি যে আইপি/পোর্টে চলছে
LIMIT = 10                                # ১০ সেকেন্ডে সর্বোচ্চ ১০টি রিকোয়েস্ট অনুমোদিত
TIME_WINDOW = 10                           # টাইম উইন্ডো (সেকেন্ড)
# ====================================================

ip_requests = {}
blocked_ips = set()

def show_banner():
    banner = r"""
 ██████╗ ██████╗  ██████╗ ███████╗    ███████╗██╗  ██╗██╗██╗  ██╗██████╗ 
 ██╔══██╗██╔══██╗██╔═══██╗██╔════╝    ██╔════╝██║  ██║██║██║  ██║██╔══██╗
 ██║  ██║██████╔╝██║   ██║███████╗    ███████╗███████║██║███████║██║  ██║
 ██║  ██║██╔══██╗██║   ██║╚════██║    ╚════██║██╔══██║██║██╔══██║██║  ██║
 ██████╔╝██║  ██║╚██████╔╝███████║    ███████║██║  ██║██║██║  ██║██████╔╝
 ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚══════╝    ╚══════╝╚═╝  ╚═╝╚═╝╚═╝  ╚═╝╚═════╝ 
 
                     [ DEVELOPED BY: RANA VHAI ]
                 >> LIVE DDOS PROTECTION GATEWAY <<
================================================================================
"""
    print(banner)

# রেট লিমিট এবং ব্লকিং লজিক
def check_traffic(ip):
    if ip in blocked_ips:
        return False
        
    now = time.time()
    if ip not in ip_requests:
        ip_requests[ip] = []
        
    # টাইম উইন্ডোর বাইরের রিকোয়েস্ট বাদ দেওয়া
    ip_requests[ip] = [t for t in ip_requests[ip] if now - t < TIME_WINDOW]
    
    if len(ip_requests[ip]) >= LIMIT:
        print(f" [!] ALERT: DDoS suspect detected from IP: {ip} -> BLOCKED")
        blocked_ips.add(ip)
        return False
        
    ip_requests[ip].append(now)
    return True

# সব ইনকামিং রিকোয়েস্ট হ্যান্ডেল করার রুট
@app.route('/', defaults={'path': ''}, methods=['GET', 'POST', 'PUT', 'DELETE'])
@app.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE'])
def proxy(path):
    client_ip = request.remote_addr
    
    # ট্রাফিক ফিল্টার চেক
    if not check_traffic(client_ip):
        return Response("<h1>403 Forbidden - DDoS Shield Blocked Your IP</h1>", status=403)
        
    # আসল ওয়েবসাইটে রিকোয়েস্ট ফরওয়ার্ড করা
    url = f"{TARGET_WEBSITE}/{path}"
    headers = {key: value for (key, value) in request.headers if key != 'Host'}
    
    try:
        resp = requests.request(
            method=request.method,
            url=url,
            headers=headers,
            data=request.get_data(),
            cookies=request.cookies,
            allow_redirects=False
        )
        
        excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
        headers = [(name, value) for (name, value) in resp.raw.headers.items()
                   if name.lower() not in excluded_headers]
                   
        return Response(resp.content, resp.status_code, headers)
    except requests.exceptions.ConnectionError:
        return Response("<h1>502 Bad Gateway - Main Website is Offline</h1>", status=502)

if __name__ == "__main__":
    os.system('cls' if os.name == 'nt' else 'clear')
    show_banner()
    print(f" [*] সুরক্ষামূলক রিভার্স প্রক্সি চালু হচ্ছে...")
    print(f" [*] টার্গেট ওয়েবসাইট: {TARGET_WEBSITE}")
    print(f" [*] প্রোটেকশন গেটওয়ে পোর্ট: ৫০০০ নম্বরে লাইভ রান হচ্ছে...\n")
    # পোর্ট ৫০০০ এ গেটওয়ে রান হবে
    app.run(host='0.0.0.0', port=5000, debug=False)
