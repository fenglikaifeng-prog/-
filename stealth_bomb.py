import os
import time
import random
import sys

# --- 核心配置 ---
#这是我的配置你也可以自己改改改成你的
#算了我先清空吧 TARGET_IP是你的ADB可以改成你的，x和y是坐标点击的坐标也可以改改
TARGET_IP = ""
SEND_BTN_X = 966   
SEND_BTN_Y = 2142  
QQ_PACKAGE = "com.tencent.mobileqq"

def run_adb(cmd):
    return os.popen(f"adb {cmd}").read()

def is_qq_foreground():
    """
    核心监测逻辑：检查当前前台应用是否为 QQ
    """
    # 获取当前顶层窗口信息
    focus_info = run_adb("shell dumpsys window | grep mCurrentFocus")
    if QQ_PACKAGE in focus_info:
        return True
    return False

def get_pixel_hex(x, y):
    """16进制视觉锁死取色"""
    #你也可以自己改改
    cmd = f"adb shell screencap -p | perl -e 'use POSIX; seek STDIN, 0, 0; read STDIN, $buf, 1000000; $pos = index($buf, \"IHDR\") + 12; ($w, $h) = unpack(\"NN\", substr($buf, $pos, 8)); seek STDIN, $pos+21+{y}*($w*4+1)+{x}*4, 0; read STDIN, $pix, 3; printf(\"%02x%02x%02x\", unpack(\"CCC\", $pix));'"
    return os.popen(cmd).read().strip()

def start_mission():
    run_adb(f"connect {TARGET_IP}")
    
    # 1. 启动时自动跳转 QQ
    print("🤓启动中：自动跳转 QQ...")
    run_adb(f"shell am start -n {QQ_PACKAGE}/com.tencent.mobileqq.activity.SplashActivity")
    time.sleep(2)

    print("监控已开启：一旦退出 QQ 聊天界面，脚本将自动停止。")
    
    for i in range(1, 101): # 你可以设置一个较大的上限
        # --- 离场自毁检查 ---
        if not is_qq_foreground():
            print("\n监测到已脱离 QQ 环境为了安全，脚本已自动紧急停止。")
            sys.exit()

        content = f"GuGu_Safe_v{i}_{random.randint(100, 999)}"
        
        # 2. 注入文本
        run_adb(f"shell input text '{content}'")
        
       
        # 只有在按钮亮起的瞬间，且包名匹配时才动作
        timeout = time.time()
        while get_pixel_hex(SEND_BTN_X, SEND_BTN_Y) == "e1e1e1": #你也可以自己改改颜色什么的
            if time.time() - timeout > 1.5: break # 超时防止死循环
            if not is_qq_foreground(): sys.exit() # 等待期间退出也得停
            time.sleep(0.05)

        # 4. 精准打击
        jx = SEND_BTN_X + random.randint(-3, 3)
        jy = SEND_BTN_Y + random.randint(-3, 3)
        run_adb(f"shell input tap {jx} {jy}")
        print(f"第 {i} 发击中 | 当前环境：QQ (安全)")
        
        # 5. 随机间隔
        time.sleep(random.uniform(0.8, 1.5))

if __name__ == "__main__":
    try:
        start_mission()
    except Exception as e:
        print(f"❌ 发生错误: {e}")