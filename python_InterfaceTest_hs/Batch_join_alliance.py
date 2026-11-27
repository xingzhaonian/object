import ClientMain
import pytest
import threading
import load_data.load_message
import json
import easygui
import time
import GmTools

log_file_Path = 'D:\\' + 'BatchLoginResult.txt'
open(log_file_Path,'w').close()

alliance_id = 8100001

join_alliance_msg = [{"cmd":"alliance.applyalliance","params":{"aid":8100001},"uid":81000021,"ts":1803746682,"logints":1967734795,"rnum":56,"zoneid":81,"access_token":"DAzNzQ2NjgyTjJRM1hbGxpYW5jZS5hcHBseWFsbGlhbmNlWmt","clientts":1803746682}]





user_pid_list = ['test11', 'test21', 'test31', 'test41', 'test51', 'test61', 'test71', 'test81', 'test91']


# 获取test1-test100的pid列表
g = GmTools.GmTools()
user_pid_list_1 = g.creat_pid_list('test1')


server_list = [81]
def batch_join_alliance(user_list, server_list, msg_list):
    for each_server in server_list:
        for each_user in user_list:
            clientmain = ClientMain.Client(each_user, each_server)

            # 不进行服务器ip和端口的重复获取了, 在 Client中已经获取过了, 这里消息体内的端口不起作用
            #server_port = clientmain.ServerInfo(each_server)['port_server']
            #ip_server = clientmain.ServerInfo(each_server)['ip_server']
            recv_data_thread = ClientMain.StoppableThread(clientmain.Recv_data)
            recv_data_thread.start()
            token, uid, logints = clientmain.GetAccessToken()
            for each_msg in msg_list:
                each_msg['uid'] = uid
                each_msg['zoneid'] = each_server
                each_msg['params']['aid'] = alliance_id
                return_msg = clientmain.SendMsg(each_msg)
                return_msg = json.loads(return_msg)
                print(return_msg)
                ts = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(return_msg['ts']))
            recv_data_thread.stop()
            print(f'当前线程id--->{threading.get_ident()},线程总数量--->{threading.active_count()},所有线程--->{threading.enumerate()}', '\n')
    print('======================加入联盟完毕=============================')
    recv_data_thread.stop()
    return token, uid, logints

if __name__ == '__main__':
    batch_join_alliance(user_pid_list, server_list, join_alliance_msg)
