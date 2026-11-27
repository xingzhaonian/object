import requests
import json
import os
import ClientMain
import time 
from bs4 import BeautifulSoup
import random


class GmTools(object):
      # GM 后台地址
      BASE_URL = 'http://192.168.8.83'

      # 凭据文件, 查找顺序: 环境变量 GM_AUTH_FILE > GmTools.py 同目录 > 当前目录 > 用户目录
      AUTH_FILE_NAME = 'gm_auth.json'

      def __init__(self, username=None, password=None) -> None:
            # 登录凭据: 参数 > 环境变量 GM_USERNAME/GM_PASSWORD > gm_auth.json
            self.username = username or os.environ.get('GM_USERNAME') or None
            self.password = password or os.environ.get('GM_PASSWORD') or None

            # cookie 不再硬编码: 从凭据文件读上次的会话, 失效时用账号密码自动重新登录
            self.auth_file = self._find_auth_file()
            saved = self._read_json(self.auth_file) if self.auth_file else {}
            self.username = self.username or saved.get('username') or None
            self.password = self.password or saved.get('password') or None
            cookie = saved.get('cookie')
            self.cooks = {'gdf_gm_session': cookie} if cookie else {}

            self.headers = {
      'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
      'Accept-Language': 'zh-CN,zh;q=0.9,zh-TW;q=0.8',
      'Cache-Control': 'max-age=0',
      'Connection': 'keep-alive',
      'Upgrade-Insecure-Requests': '1',
      'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36',
      }
            self.params = {
      'uid': '79000822',
      'gm': 'local',
      'anyrewards': '',
      'anytarget': '',
      'task_id': '',
      'taskid': '',
      'taskkey': '',
      'taskvalue': '',
      'prisoncost': '',
      'studyatkvalue': '',
      'arrivalcount': '',
      'trade_num': '',
      'conquest_num': '',
      'conquest_tnum': '',
      'punishscore': '',
      'liveness': '',
      'achieveid': '',
      'stage': '',
      'achievevalue': '',
      'warhorserace_hscore': '',
      'warhorserace_score': '',
      'warhorserace_item': '',
      'warhorserace_attack': '',
      'warhorserace_rank': '',
      'acwarhorserace_attack_fuid': '',
      'acwarhorserace_score': '',
      'tctv': [
            '',
            '',
      ],
      'po': [
            '团长',
            '',
      ],
      'alliance_wealth': '',
      'alliance_exp': '',
      'alliance_lv': '',
      'boss_fuben[]': [
            '',
            '',
            '',
            '',
      ],
      'sboss_score': '',
      'boss_score': '',
      'search_num': '',
      'allServerRecharge_num': '',
      'modelname': '',
      'sql_name': '',
      'newyear-1': '',
      'prestige': '',
      'practice_exp': '',
      'monthcard': '',
      'yearcard': '',
      'vip_exp': '',
      'wifeskin_id': '',
      'servantskin_id': '',
      'activeinfo_id': '',
      'activeinfo_value': '',
      'crossdrawphone_buytime': '',
      'kinguid': '',
      'kingname': '',
      'king_st': '',
      'king_et': '',
      'train_lv': '',
      }
            

      # ---------------- GM 登录 / 会话 ----------------

      def _find_auth_file(self):
            path = os.environ.get('GM_AUTH_FILE')
            if path:
                  return path if os.path.exists(path) else None
            here = os.path.dirname(os.path.abspath(__file__))
            for folder in (here, os.getcwd(), os.path.expanduser('~')):
                  candidate = os.path.join(folder, self.AUTH_FILE_NAME)
                  if os.path.exists(candidate):
                        return candidate
            return None

      def _read_json(self, path):
            try:
                  with open(path, 'r', encoding='utf-8') as f:
                        return json.load(f)
            except Exception as e:
                  print(f'读取 {path} 失败: {e}')
                  return {}

      def is_logged_in(self, cookie=None):
            # 用 show_userinfo 探一下: 会话有效返回 200, 失效会被 302 到 /gm/login
            cookie = cookie or self.cooks.get('gdf_gm_session')
            if not cookie:
                  return False
            try:
                  response = requests.get(
                        self.BASE_URL + '/gm/app/role/show_userinfo',
                        params={'uid': '1', 'zid': '', 'gm': 'local'},
                        cookies={'gdf_gm_session': cookie},
                        timeout=15,
                        verify=False,
                        allow_redirects=False,
                  )
            except requests.RequestException as e:
                  print('检查 GM 会话时网络异常:', e)
                  return False
            return response.status_code == 200 and bool(response.text.strip())

      def login(self, username=None, password=None):
            # 用 GM 账号密码登录(/gm/login/submit), 成功后刷新 self.cooks 并写回凭据文件
            username = username or self.username
            password = password or self.password
            if not username or not password:
                  raise RuntimeError(
                        '没有 GM 账号凭据, 无法自动登录。请在 gm_auth.json 里填 username/password, '
                        '或设置环境变量 GM_USERNAME / GM_PASSWORD'
                  )
            
            session = requests.Session()
            session.get(self.BASE_URL + '/gm/login', timeout=15, verify=False)
            response = session.post(
                  self.BASE_URL + '/gm/login/submit',
                  data={'username': username, 'password': password},
                  headers={'Referer': self.BASE_URL + '/gm/login/goto_acc_index'},
                  timeout=15,
                  verify=False,
                  allow_redirects=False,
            )

            # 登录成功后是 302 到平台选择页, 还要再进一次平台, /gm/app/* 才可用
            platform_url = response.headers.get('Location')
            if platform_url:
                  page = session.get(
                        requests.compat.urljoin(self.BASE_URL, platform_url),
                        timeout=15,
                        verify=False,
                        allow_redirects=False,
                  )
                  for link in BeautifulSoup(page.text, 'lxml').find_all('a', href=True):
                        if '/gm/app/' in link['href']:
                              session.get(link['href'], timeout=15, verify=False, allow_redirects=False)
                              break

            cookie = session.cookies.get('gdf_gm_session')

            if not cookie or not self.is_logged_in(cookie):
                  raise RuntimeError(f'GM 自动登录失败(账号 {username}), 请确认账号密码正确, 且该账号允许网页密码登录')

            self.cooks = {'gdf_gm_session': cookie}
            self._cache_cookie(cookie)
            print(f'GM 登录成功(账号 {username}), cookie 已更新')
            return True

      def _cache_cookie(self, cookie):
            # 只回写凭据文件, 密码走环境变量时不落地
            if not self.auth_file:
                  return
            try:
                  data = self._read_json(self.auth_file)
                  data['cookie'] = cookie
                  with open(self.auth_file, 'w', encoding='utf-8') as f:
                        json.dump(data, f, ensure_ascii=False, indent=2)
            except Exception as e:
                  print(f'缓存 cookie 到 {self.auth_file} 失败: {e}')

      def ensure_session(self):
            # 确保 cookie 可用, 失效则自动重新登录
            if self.is_logged_in():
                  return
            print('GM 会话已失效, 尝试自动登录...')
            self.login()

      def _gm_get(self, url, check=True, **kwargs):
            # 带会话的 GET: 被 302 到登录页时自动重登并重试一次
            if check:
                  self.ensure_session()
            kwargs.setdefault('allow_redirects', False)
            kwargs.setdefault('verify', False)
            kwargs.setdefault('timeout', 30)
            response = requests.get(url, cookies=self.cooks, **kwargs)
            if response.status_code in (301, 302, 303, 307):
                  print('GM 会话失效, 自动登录后重试...')
                  self.login()
                  response = requests.get(url, cookies=self.cooks, **kwargs)
            if response.status_code in (301, 302, 303, 307):
                  raise RuntimeError(
                        f"GM 请求仍被重定向(HTTP {response.status_code} -> {response.headers.get('Location')}), 登录状态异常"
                  )
            return response

      # 生成 pid list (一般用于服务器生成的测试账号)
      def creat_pid_list(self, pid):
            result = []
            for i in range(100):
                  num = pid.split('test')[1]
                  num = int(num)
                  num += i
                  result.append('test' + str(num))
            return result


      # 获取pid对应服务器下的 uid(一般用于服务器生成的测试账号)
      def get_uid(self, pid_list, server):
            result = []
            server_list =  []
            if not isinstance(server, list):
                  server_list.append(server)
            server_list.extend(server)
            for k in server_list:
                  for i in pid_list:
                        get_user_info = ClientMain.Client(i, k)
                        user_uid = get_user_info.GetAccessToken()[1]
                        result.append(user_uid)
            return result


      #  批量跳过用户新手引导
      def ContinueBeginnerTools(self, uid_list=[]):
            if not uid_list:
                  print('没有可执行的用户(uid不能为空)')
                  return None
            self.ensure_session()
            
            for each_uid in uid_list:
                  self.params['uid'] = each_uid
                  response = self._gm_get(
                  'http://192.168.8.83/gm/app/testtool/reset_userinfo/1/27',
                  params=self.params,
                  headers=self.headers,
            )
                  result = response.text[1:42] + '}'
                  result = result.encode().decode('unicode_escape')
                  try:
                        result = json.loads(result)
                  except:
                        print(each_uid, '解码失败, 可能执行出错了, 跳过此用户')
                        continue
                  if result['ret'] == 0 and result['msg'] == '保存成功':
                        print(each_uid, '执行成功')
                        

      # 批量清空服务器所有活动
      def ClearAllServerActivity(self, uid=[]):
            if not uid:
                  print('没有可执行的用户(uid不能为空)')
                  return None
            self.ensure_session()
            for each_uid in uid:
                  self.params['uid'] = each_uid
                  respones = self._gm_get(
                        'http://192.168.8.83/gm/app/testtool/ajax_restsqltable/1',
                        headers=self.headers,
                        params=self.params
                  )
                  result = respones.text[1:42] + '}'
                  result = json.loads(result)
                  if result['ret'] == 0 and result['msg'] == '保存成功':
                        print(each_uid, '执行成功')

      def increase_servant_level(self, uid):

            # 批量升级门客
            self.ensure_session()
            cookies = self.cooks

            headers = {
            'Accept': '*/*',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Connection': 'keep-alive',
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'Origin': 'http://192.168.8.83',
            'Referer': 'http://192.168.8.83/gm/app/role/show_servantinfo?uid=69000001&name=test81000002&zid=81&gm=local',
            'User-Agent': 'Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Mobile Safari/537.36',
            'X-Requested-With': 'XMLHttpRequest',
            }

            data = {
            'uid': '69000001',
            'servant_id': 'all',
            'gm': 'local',
            'action': 'update',
            'level': '101',
            'pill': '',
            'type': '1',
            'skillExp': '',
            'abilityExp': '',
            'trainExp': '',
            'abilityLv': '',
            'talentnum': '',
            }
            for each_uid in uid:
                  data['uid'] = each_uid
                  response = requests.post('http://192.168.8.83/gm/app/role/set_servant', cookies=cookies, headers=headers, data=data, verify=False)
                  result = response.text
                  if '0' in result:
                        print(each_uid, '执行成功')

      def query_pid(self, uid):
            # 查询uid对应的pid
            self.ensure_session()   # 批量查询只校验/登录一次
            if isinstance(uid, list):
                  return [self._query_pid_one(each_uid) for each_uid in uid]
            return self._query_pid_one(uid)

      def _query_pid_one(self, uid):
            headers = {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Connection': 'keep-alive',
            'Referer': 'http://192.168.8.83/gm/app/role/show_userinfo?gm=local',
            'Upgrade-Insecure-Requests': '1',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36',
            }

            params = {
            'uid': uid,
            'zid': '',
            'gm': 'local',
            }

            response = self._gm_get(
            self.BASE_URL + '/gm/app/role/show_userinfo',
            params=params,
            headers=headers,
            check=False,
            )

            if not response.text.strip():
                  raise RuntimeError(f"查询 {uid} 时 GM 返回空页面, 会话可能有问题")

            soup = BeautifulSoup(response.text, 'lxml')

            # 定位 id 为 "pid" 的 input 标签
            pid_input = soup.find('input', {'id': 'pid'})
            if pid_input:
                  pid_value = pid_input.get('value')
                  print(f"{uid}的PID为: {pid_value}") 
            else:
                  print(f"未找到 pid 字段(uid={uid}), 页面片段: {response.text[:300]!r}")
                  pid_value = None
            return uid , pid_value
      

      def add_item(self, uid, item_id, item_num):

            if not isinstance(uid, list):
                  uid_list = []
                  uid_list.append(uid)
            else:
                  uid_list = []
                  uid_list.extend(uid)
            if not isinstance(item_id, list):
                  item_id_list = []
                  item_id_list.append(item_id)
            else:
                  item_id_list = []
                  item_id_list.extend(item_id)


            base_headers = {
                  "Accept": "*/*",
                  "Accept-Language": "zh-CN,zh;q=0.9",
                  "Connection": "keep-alive",
                  "Origin": "http://192.168.8.83",
                  "Referer": "http://192.168.8.83/gm/app/role/show_storage?uid=61000010&name=test61000010&zid=61&gm=local",
                  "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36",
                  "X-Requested-With": "XMLHttpRequest",}
            
            cookies = self.cooks
            self.ensure_session()

            for each_uid in uid_list:
                  for each_item in item_id_list:
                        payload = {
                        "uid": "86000001",
                        "gm": "local",
                        "itemNum": "拥有数量",
                        "num": "修改数量",
                        "typename": "1",
                        "num_1001": "1"}

                        payload["uid"] = str(each_uid)
                        del payload["num_1001"]
                        # 物品id
                        splice_id = "num_" + str(each_item)
                        payload[splice_id] = item_num
                        headers_json = base_headers.copy()
                        headers_json["Content-Type"] = "application/json; charset=UTF-8"
                        respone = requests.post('http://192.168.8.83/gm/app/role/update_storage/1', headers=headers_json, cookies=cookies, json=payload, verify=False, timeout=10)
                        #print(respone.text)
                        if '0' in respone.text:
                              print(each_uid, 'success')
                        del payload[splice_id]


      



if __name__ == '__main__':
      g = GmTools()

      # 生成test账号的pid
      pid_list = g.creat_pid_list('test1')

      # 获取test账号的uid
      uid_list = g.get_uid(pid_list, [69])


      # 批量跳过test 账号的新手引导
      #g.ContinueBeginnerTools(uid_list)

      # 批量清除服务器的所有活动, 一般在清理数据库后使用
      #g.ClearAllServerActivity([61000010, 68000002, 71000001, 72000001, 78000002, 81000001, 86000001])


      # 批量升级门客
      #g.increase_servant_level(uid_list)

      # 批量添加道具, 参数1: uid,  参数2: item id,  参数3: item 数量;   如果要给批量门客加批量道具, uid 和 item id 用列表形式传参
      #g.add_item(uid_list, [1181002, 1181004, 1181006, 1181008, 1182002, 1182004, 1182006, 1182008, 1183002, 1183004, 1183006, 1183008, 1183010, 1183012, 1183014, 1183016, 1183018, 1183020], 1)

      # 查询pid
      pid = g.query_pid(81000023)
      print(pid)




