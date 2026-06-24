import os
import subprocess
import sys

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

# 已存在的先杀一下
os.popen(
    "ps -ef | grep cloudflared | grep -v grep | awk '{print $2}' | xargs kill -9 2>/dev/null").read()
os.popen(
    "ps -ef | grep gost | grep -v grep | awk '{print $2}' | xargs kill -9 2>/dev/null").read()

url = input("输入url:").strip()

# 启动
cmd1=["./cloudflared", "access", "tcp",
        "--hostname", url, "127.0.0.1:15003"]
print(" ".join(cmd1))
cf = subprocess.Popen(
    cmd1,
    start_new_session=isDaemon,
    close_fds=True,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
)

cmd2=["./gost", "-L", "socks5://0.0.0.0:15002", "-F",
        "socks5+tls://user:pass123@127.0.0.1:15003"]
print(" ".join(cmd2))
gost = subprocess.Popen(
    cmd2,
    start_new_session=isDaemon,
    close_fds=True,
    # stdout=subprocess.PIPE,
    # stderr=subprocess.STDOUT,
)

if not isDaemon:
    input("回车结束")

    cf.kill()
    gost.kill()
