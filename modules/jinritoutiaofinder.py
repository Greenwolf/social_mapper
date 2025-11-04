from __future__ import print_function

import os
import sys
import traceback
from time import sleep

from bs4 import BeautifulSoup
from pyvirtualdisplay import Display
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.firefox.options import Options


class Jinritoutiaofinder(object):
    timeout = 10

    def __init__(self, showbrowser):
        if sys.platform == "darwin":
            display = Display(visible=0, size=(1600, 1024))
            display.start()
        opts = Options()
        if not showbrowser:
            os.environ['MOZ_HEADLESS'] = '1'
            opts.headless = True
        else:
            opts.headless = False
        firefoxprofile = webdriver.FirefoxProfile()
        firefoxprofile.set_preference("permissions.default.desktop-notification", 1)
        firefoxprofile.set_preference("dom.webnotifications.enabled", 1)
        firefoxprofile.set_preference("dom.push.enabled", 1)
        self.driver = webdriver.Firefox(firefox_profile=firefoxprofile, options=opts)

        self.driver.implicitly_wait(15)
        self.driver.delete_all_cookies()

    def doLogin(self, username, password):
        try:
            self.driver.get("https://sso.toutiao.com/login/")
            self.driver.execute_script('localStorage.clear();')
            sleep(3)

            print("\n[+] Jinritoutiao Login Page loaded successfully [+]")
            
            # 切换到密码登录
            try:
                password_login_btn = self.driver.find_element_by_xpath("//div[contains(text(), '密码登录')]")
                password_login_btn.click()
                sleep(2)
            except:
                print("[-] Could not find password login button [-]")
                
            # 输入用户名
            try:
                username_field = self.driver.find_element_by_xpath("//input[@name='username']")
                username_field.send_keys(username)
                sleep(1)
            except:
                print("[-] Could not find username field [-]")
                traceback.print_exc()
                return False
                
            # 输入密码
            try:
                password_field = self.driver.find_element_by_xpath("//input[@name='password']")
                password_field.send_keys(password)
                sleep(1)
            except:
                print("[-] Could not find password field [-]")
                traceback.print_exc()
                return False
                
            # 点击登录按钮
            try:
                login_btn = self.driver.find_element_by_xpath("//button[contains(text(), '登录')]")
                login_btn.click()
                sleep(5)
            except:
                print("[-] Could not find login button [-]")
                traceback.print_exc()
                return False
                
            # 检查登录是否成功
            if "toutiao.com" in self.driver.current_url:
                print("[+] Jinritoutiao Login Success [+]\n")
                return True
            else:
                print("[-] Jinritoutiao Login Failed [-]\n")
                return False
                
        except Exception as e:
            print("[-] Error during Jinritoutiao login: {}".format(e))
            traceback.print_exc()
            return False

    def getJinritoutiaoProfiles(self, first_name, last_name):
        try:
            # 搜索用户
            url = "https://so.toutiao.com/search?keyword={}+{}".format(first_name, last_name)
            self.driver.get(url)
            sleep(3)
            
            searchresponse = self.driver.page_source.encode('utf-8')
            soupParser = BeautifulSoup(searchresponse, 'html.parser')
            picturelist = []
            
            # 查找用户个人资料
            # 注意：今日头条的HTML结构可能会变化，需要根据实际情况调整
            for element in soupParser.find_all('div', {'class': 'user-info'}):
                try:
                    link = element.find('a')['href']
                    if not link.startswith("http"):
                        link = "https://www.toutiao.com" + link
                        
                    # 获取头像
                    img_element = element.find('img')
                    if img_element:
                        profilepic = img_element['src']
                        picturelist.append([link, profilepic, 1.0])
                        
                except Exception as e:
                    continue
                    
            return picturelist
            
        except Exception as e:
            print('[-] Error on line {}: {}'.format(sys.exc_info()[-1].tb_lineno, e))
            return []

    def sendFriendRequest(self, profile_link):
        try:
            self.driver.get(profile_link)
            sleep(3)
            
            # 查找并点击关注按钮
            # 注意：按钮的类名可能会变化
            follow_btn = self.driver.find_element_by_xpath("//button[contains(text(), '关注')]")
            follow_btn.click()
            sleep(2)
            
            print("[+] Friend request sent successfully to {}".format(profile_link))
            return True
            
        except Exception as e:
            print("[-] Error sending friend request: {}".format(e))
            traceback.print_exc()
            return False

    def sendMessage(self, profile_link, message):
        try:
            self.driver.get(profile_link)
            sleep(3)
            
            # 查找并点击消息按钮
            # 注意：按钮的类名可能会变化
            message_btn = self.driver.find_element_by_xpath("//button[contains(text(), '发消息')]")
            message_btn.click()
            sleep(2)
            
            # 输入消息
            message_field = self.driver.find_element_by_xpath("//textarea[@placeholder='请输入消息']")
            message_field.send_keys(message)
            sleep(1)
            
            # 发送消息
            send_btn = self.driver.find_element_by_xpath("//button[contains(text(), '发送')]")
            send_btn.click()
            sleep(2)
            
            print("[+] Message sent successfully to {}".format(profile_link))
            return True
            
        except Exception as e:
            print("[-] Error sending message: {}".format(e))
            traceback.print_exc()
            return False

    def kill(self):
        self.driver.quit()