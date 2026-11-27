import ClientMain
import pytest
import threading
import load_data.load_message
import json
import easygui
import time
import GmTools
import random



log_file_Path = 'D:\\' + 'BatchLoginResult.txt'
open(log_file_Path,'w').close()

warship_equip = {"cmd":"warship.equip","params":{"servantId":"1001","shipId":"2001","costType":2},"uid":61000150,"ts":1803116056,"logints":1967137153,"rnum":292,"zoneid":61,"access_token":"DAzMTE2MDU2TnpkaFp3YXJzaGlwLmVxdWlwWXlNRE0yTmpFMk9","clientts":1803116056}

ship_list = [1001, 1002, 1003, 1004, 2001, 2002, 2003, 2004, 3001, 3002, 3002, 3003, 3005, 3006, 3007, 3008, 3009, 3010]

def random_item_list(item_list, n):
    return random.sample(item_list, n)

user_pid_list = ['test1', 'test2', 'test3', 'test4', 'test5', 'test6', 'test7', 'test8', 'test9', 'test10']
servant_id_list = ['1001', '1002', '1003', '1004', '1005', '1006', '1007', '1008', '1009', '1011']

# 获取test1-test100的pid列表
g = GmTools.GmTools()
user_pid_list_1 = g.creat_pid_list('test1')


server_list = [69]
def batch_use_item(user_list, server_list, msg):
    available_ship_list = list(dict.fromkeys(ship_list))
    for each_server in server_list:
        for each_user in user_list:
            item_list_result = random_item_list(
                available_ship_list, min(10, len(available_ship_list))
            )
            for each_ship_id in item_list_result:
                clientmain = ClientMain.Client(each_user, each_server)
                recv_data_thread = ClientMain.StoppableThread(clientmain.Recv_data)
                recv_data_thread.start()
                token, uid, logints = clientmain.GetAccessToken()
                msg['access_token'] = token
                msg['uid'] = uid
                msg['logints'] = logints
                msg['zoneid'] = each_server
                msg['params']['shipId'] = str(each_ship_id)
                msg['params']['servantId'] = random.choice(servant_id_list)
                return_msg = clientmain.SendMsg(msg)
                return_msg = json.loads(return_msg)
                ts = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(return_msg['ts']))
                print(f'战船id: {return_msg["data"]["shipId"]}, 门客id: {return_msg["data"]["servantId"]}, 用户信息: {return_msg["data"]["userinfo"]}, 时间: {ts}')
                recv_data_thread.stop()
                print(f'当前线程id--->{threading.get_ident()},线程总数量--->{threading.active_count()},所有线程--->{threading.enumerate()}', '\n')
                time.sleep()
    print('======================使用道具完毕=============================')
    recv_data_thread.stop()
    return token, uid, logints, return_msg['data']['userinfo']

if __name__ == '__main__':
    batch_use_item(user_pid_list_1, server_list, warship_equip)


