import pyautogui as pag
import time
# time.sleep(5)
print(pag.position())
# print(pag.size())
pag.PAUSE = 0.8 #wait after each click
# pyautogui.FAILSAFE = True #KEEP THIS TRUE

file = open("transversal_angles/sols.txt", "r")
lines = file.readlines()
sols = []
for line in lines:
    sols.append(line.strip())
file.close()
# print(sols)

## positions based on 100% just small enough for no side bar.

switch_win_pos = pag.Point(420, 896)
add_q_pos = pag.Point(414, 659)
qt_pos = pag.Point(582,470)
MC_to_type_pos = pag.Point(192,316)
TA_pos = pag.Point(250,405)
type_to_MC_pos = pag.Point(204,418)
Image_pos = pag.Point(188,563)
Upload_a_File_pos = pag.Point(428,828)
Open_pos = pag.Point(954,443)
Answer_pos = pag.Point(491,750)
A1_pos = pag.Point(290,664)
A2_pos = pag.Point(640,667)
A3_pos = pag.Point(285,851)
A4_pos = pag.Point(629,855)
A1c_pos = pag.Point(131,645)
A2c_pos = pag.Point(482,647)
A3c_pos = pag.Point(136,828)
A4c_pos = pag.Point(475,834)
cpos = [A1c_pos,A2c_pos,A3c_pos,A4c_pos]
Save_pos = pag.Point(664,414) #For typed questions
# Save_pos = pag.Point(687,320) #For MC questions

# 
# need_switch = True
# pag.click(switch_win_pos)
# for i in range(500):
#     ifn = "q{:03d}.png".format(i+1)
#     ans = sols[i]
#     # ca = ans[0]
#     # cb = ans[1]
#     # cc = ans[2]
#     # cd = ans[3]
#     # wo = int(ans[4].strip())
#     pag.click(add_q_pos)
#     # pag.click(qt_pos)
#     pag.typewrite('Find the angle.',interval=0)
#     if need_switch:
#       pag.click(MC_to_type_pos)
#       pag.click(TA_pos)
#       need_switch = False
#     pag.click(Image_pos)
#     pag.click(Upload_a_File_pos)
#     time.sleep(1)
#     pag.typewrite(ifn,interval=0.1)
#     pag.click(Open_pos)
#     # pag.click(A1_pos)
#     # pag.typewrite(ca,interval=0.1)
#     # pag.click(A2_pos)
#     # pag.typewrite(cb,interval=0.1)
#     # pag.click(A3_pos)
#     # pag.typewrite(cc,interval=0.1)
#     # pag.click(A4_pos)
#     # pag.typewrite(cd,interval=0.1)
#     # pag.click(cpos[wo-1])
#     pag.click(Answer_pos)
#     pag.typewrite(ans,interval=0)
#     pag.click(Save_pos)
#     time.sleep(5)
# 

