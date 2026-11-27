import pyautogui
import time
import screeninfo
import typing

from screeninfo import enumerators
from screeninfo.common import Enumerator, Monitor, ScreenInfoError
# 获取所有显示器的信息
def get_all_dispalyinfo():
    all_display_info = screeninfo.get_monitors()
    return all_display_info



def move_mouse_to_center():
    all_display_info = get_all_dispalyinfo()

    if len(all_display_info) > 1:
        Deputy = all_display_info[1]  # 获取第二个显示器的信息
        center_x = Deputy.x + Deputy.width // 2     #获取第二个显示器的宽度的一半加上显示器的x坐标，得到中心点的x坐标
        center_y = Deputy.y + Deputy.height // 2    #获取第二个显示器的高度的一半加上显示器的y坐标，得到中心点的y坐标
        pyautogui.moveTo(center_x, center_y)  # 将鼠标移动到第二个显示器的中心位置
        pyautogui.click()  # 点击
    else:
        display_size_width, display_size_height = pyautogui.size()  # 获取屏幕分辨率
        print(f"当前屏幕分辨率: {display_size_width}x{display_size_height}")
        pyautogui.moveTo(display_size_width / 2, display_size_height / 2)
        pyautogui.click()

if __name__ == "__main__":
    #move_mouse_to_center()
    #display_size_width, display_size_height = pyautogui.size()
    #print(f"当前屏幕分辨率: {display_size_width}x{display_size_height}")
    pass





import typing
def get_value(value:typing.Optional[int]) -> typing.Optional[int]:
    if isinstance(value, int):
        return value
    else:
        return None





def function_introduce(pos1, pos2, /, pos3, defult1=10, *args):
    print(f"位置参数1: {pos1}")
    print(f"位置参数2: {pos2}")
    print(f"位置参数3: {pos3}")
    print(f"默认参数1: {defult1}")
    print(f"可变位置参数: {args}")


#function_introduce(1, 2, 3, 4, 5, 6, 7)





'''
pyautogui.write("Hello, World!")  # 在当前焦点位置输入文本
pyautogui.press('enter')  # 模拟按下回车键


from pynput.mouse import Button, Controller as MouseController
from pynput.keyboard import Key, Controller as KeyboardController

# 控制鼠标
mouse = MouseController()
mouse.position = (100, 200)  # 移动鼠标
mouse.click(Button.left, 1)   # 左键单击

# 控制键盘
keyboard = KeyboardController()
keyboard.type('Hello, pynput!')  # 输入文本
keyboard.press(Key.ctrl)          # 按下Ctrl键Hello, World!

keyboard.press('c')               # 按下c键
# 需要单独调用 release 来释放按键'''

