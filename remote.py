import os
import subprocess
import re
import time
import sys

# 已存在的先杀一下
os.popen(
    "ps -ef | grep cloudflared | grep -v grep | awk '{print $2}' | xargs kill -9 2>/dev/null").read()
os.popen(
    "ps -ef | grep gost | grep -v grep | awk '{print $2}' | xargs kill -9 2>/dev/null").read()

if len(sys.argv) > 1 and sys.argv[1] == "-k":
    print("已杀死所有进程")
    sys.exit(0)

isDaemon = len(sys.argv) > 1 and sys.argv[1] == "-d"

# 下载
if not os.path.exists("cloudflared"):
    os.popen("""\
curl -L -o cloudflared https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 &&
chmod a+x cloudflared""").read()

if not os.path.exists("gost"):
    os.popen("""\
curl -L -O https://github.com/ginuerzh/gost/releases/download/v2.12.0/gost_2.12.0_linux_amd64.tar.gz &&
tar -zxvf gost_2.12.0_linux_amd64.tar.gz gost &&
rm gost_2.12.0_linux_amd64.tar.gz""").read()

# 启动
log_file = open("cf.log", "w", encoding="utf-8")
cmd1=["./cloudflared", "tunnel", "--protocol",
        "http2", "--url", "tcp://127.0.0.1:15003"]
print(" ".join(cmd1))
cf = subprocess.Popen(
    cmd1,
    start_new_session=isDaemon,
    close_fds=True,
    stdout=log_file,
    stderr=log_file
)

while True:
    with open("cf.log", "r", encoding="utf-8") as f:
        ret=re.search(r"\| *https://(.*) *\|",f.read())
        if ret:
            print(ret.group(1))
            break
    time.sleep(1)

cmd2=["./gost", "-L", "socks5+tls://user:pass123@127.0.0.1:15003"]
print(" ".join(cmd2))
gost = subprocess.Popen(
    cmd2,
    start_new_session=isDaemon,
    close_fds=True,
    # stdout=subprocess.DEVNULL,
    # stderr=subprocess.DEVNULL,
)

if not isDaemon:
    input("回车结束")

    cf.kill()
    gost.kill()