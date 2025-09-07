from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QApplication, QMainWindow, QTableWidget, QTableWidgetItem, QPushButton, QFileDialog
from PyQt5.QtWidgets import QApplication, QMainWindow, QTableWidget, QTableWidgetItem, QMenu, QAction
from PyQt5.QtCore import QThread, pyqtSignal, QSemaphore
from PyQt5.QtCore import Qt
import platform
from PyQt5.QtWidgets import QApplication, QMainWindow, QTableWidgetItem, QPushButton, QTableWidget, QVBoxLayout, QWidget, QSpinBox, QMessageBox
import requests, time, threading, random, os, subprocess, json

def getnamePage(uid):
    res = requests.get("https://www.facebook.com/"+uid).text
    name = res.split('<title>')[1].split('</title>')[0]
    return name
def text_cookies(cookies):
    cookies = cookies.replace(" ", "")
    result = {}
    try:
        for i in cookies.split(';'):
            result.update({i.split('=')[0]: i.split('=')[1]})
        return result
    except(Exception,):
        for i in cookies.split('; '):
            result.update({i.split('=')[0]: i.split('=')[1]})
        return result
def edit_Post(cookies, variables):
    headers={
        'authority': 'www.facebook.com',
        'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
        'accept-language': 'vi',
        'sec-ch-prefers-color-scheme': 'light',
        'sec-ch-ua': '"Chromium";v="106", "Google Chrome";v="106", "Not;A=Brand";v="99"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'document',
        'sec-fetch-mode': 'navigate',
        'sec-fetch-site': 'none',
        'sec-fetch-user': '?1',
        'upgrade-insecure-requests': '1',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/106.0.0.0 Safari/537.36',
        'viewport-width': '1366',
        'cookie': cookies,
    }
    try:
        url_profile = requests.get('https://www.facebook.com/me', headers=headers).url
        getdatainfo = requests.get(url_profile,headers=headers).text
    except:
        return "die"
    try:
        lsd = getdatainfo.split('["LSD",[],{"token":"')[1].split('"')[0]
        fb_dtsg = getdatainfo.split('{"name":"fb_dtsg","value":"')[1].split('"},')[0]
        jazoest = getdatainfo.split('{"name":"jazoest","value":"')[1].split('"},')[0]
    except:
        try:
            lsd = getdatainfo.split('["LSD",[],{"token":"')[1].split('"')[0]
            fb_dtsg = getdatainfo.split(',"f":"')[1].split('","l":null}')[0]
            jazoest = getdatainfo.split('&jazoest=')[1].split('","e":"')[0]
        except:
            return "die"
    try:
        id_page = cookies.split("i_user=")[1].split(";")[0]
    except:
        id_page = cookies.split("i_user=")[1]
    url = "https://www.facebook.com/api/graphql/"
    headers = {
        "Accept": "*/*",
        "Accept-Language": "vi,en-US;q=0.9,en;q=0.8",
        "Connection": "keep-alive",
        "Content-Type": "application/x-www-form-urlencoded",
        "Cookie": cookies,
        "Host": "www.facebook.com",
        "Origin": "https://www.facebook.com",
        "Referer": "https://www.facebook.com/photo/?fbid=113538438460940&set=a.113538471794270",
        "sec-ch-prefers-color-scheme": "dark",
        "sec-ch-ua": '"Chromium";v="128", "Not;A=Brand";v="24", "Google Chrome";v="128"',
        "sec-ch-ua-full-version-list": '"Chromium";v="128.0.6613.120", "Not;A=Brand";v="24.0.0.0", "Google Chrome";v="128.0.6613.120"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": "Windows",
        "sec-ch-ua-platform-version": "17.0.0",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-origin",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
        "X-ASBD-ID": "129477",
        "X-FB-Friendly-Name": "CometMediaViewerPhotoActionsEditMessageMutation",
        "X-FB-LSD": lsd
    }
    data = {
        "av": id_page,
        "__aaid": "0",
        "__user": id_page,
        "__a": "1",
        "__req": "1e",
        "__hs": "19975.HYP:comet_pkg.2.1..2.1",
        "dpr": "1",
        "__ccg": "GOOD",
        "__rev": "1016323120",
        "__s": "rhuk6e:21pkqf:fnzlbm",
        "__hsi": "7412644028997967924",
        "__dyn": "7AzHxqU5a5Q1ryaxG4Vp41twWwIxu13wFwhUngS3qi2K361twYwJyE24wJwpUe8hw6vwb-q7oc81xoswIK1Rwwwg8a8462mcwfG12wOx62G5Usw9m1YwBgK7o6C0Mo4G1hx-3m1mzXw8W58jwGzE8FU5e3ym2SU4i5oe8464-5pUfEe872m7-2K0SEuwPCwLyES0Io88cA0z8c84q58jyUaUcojxK2B08-269wkopg6C13xe3a3G1eKu2a3m7E4-mEbUaU",
        "__csr": "g9LsjnPNQRsAr7mMIR6nkTdbljlbayqnQHtkI-x4DZvO9F6btpmFaWKBIyFlmBVaKTlH9LXhCUC8AKilbAZV4VnyUCqhqWp8iAy-byqjUyrhGAQ8CX-8yWXAK48OAEzHVolB-8Bi-7lKi-Q48yqmi4FVqAAxifLK4k4agS2m3GazJ5x6leagC4p8bayUaEGi8wEwMxG2m3fxa13wUU88520OE8U8U3_w9u2uq7Eoy8nwEwde1gw9m15zo0Amfw2r81782fwdy027-013kw0fml013N04rw4Kg0XS02ce0nK015Nw0hHUmw0NEwam0ku0uu6bzpFO010K",
        "__comet_req": "15",
        "fb_dtsg": fb_dtsg,
        "jazoest": jazoest,
        "lsd": lsd,
        "__spin_r": "1016323120",
        "__spin_b": "trunk",
        "__spin_t": "1725890680",
        "fb_api_caller_class": "RelayModern",
        "fb_api_req_friendly_name": "CometMediaViewerPhotoActionsEditMessageMutation",
        "variables": variables,
        "server_timestamps": "true",
        "doc_id": "8625298757485102"
    }
    try:
        response = requests.post(url, headers=headers, data=data).text
        if "photo_edit_message" in response:
            return True 
        else:
            return False
    except:
        return False

def up_avt(cookie, url_png):
    head = {'authority': 'www.facebook.com','accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9','accept-language': 'vi','sec-ch-prefers-color-scheme': 'light','sec-ch-ua': '"Chromium";v="106", "Google Chrome";v="106", "Not;A=Brand";v="99"','sec-ch-ua-mobile': '?0','sec-ch-ua-platform': '"Windows"','sec-fetch-dest': 'document','sec-fetch-mode': 'navigate','sec-fetch-site': 'none','sec-fetch-user': '?1','upgrade-insecure-requests': '1','user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/106.0.0.0 Safari/537.36','viewport-width': '1366',}
    url = requests.get("https://www.facebook.com/me", headers=head, cookies=text_cookies(cookie)).url
    get = requests.get(url, headers=head, cookies=text_cookies(cookie)).text
    try:
        fb = get.split('["DTSGInitialData",[],{"token":"')[1].split('"')[0]
        jazoest = get.split('jazoest=')[1].split('"')[0]
        lsd = get.split('["LSD",[],{"token":"')[1].split('"')[0]
    except:
        return "die"
    try:
        id_page = cookie.split("i_user=")[1].split(";")[0]
    except:
        id_page = cookie.split("i_user=")[1]
    headers = {
        'accept': '*/*',
        'accept-language': 'vi,en-US;q=0.9,en;q=0.8',
        'origin': 'https://web.facebook.com',
        'priority': 'u=1, i',
        'referer': 'https://www.facebook.com/',
        'sec-ch-prefers-color-scheme': 'dark',
        'sec-ch-ua': '"Google Chrome";v="125", "Chromium";v="125", "Not.A/Brand";v="24"',
        'sec-ch-ua-full-version-list': '"Google Chrome";v="125.0.6422.113", "Chromium";v="125.0.6422.113", "Not.A/Brand";v="24.0.0.0"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-model': '""',
        'sec-ch-ua-platform': '"Windows"',
        'sec-ch-ua-platform-version': '"15.0.0"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
        'x-asbd-id': '129477',
        'x-fb-lsd': lsd,
    }

    with open(url_png, "rb") as f:
        data_png = f.read()
    files = {
        'file': ('download2.png', data_png, 'image/png')
    }
    res = requests.post("https://www.facebook.com/profile/picture/upload/?profile_id="+id_page+"&photo_source=57&av="+id_page+"&__aaid=0&__user="+id_page+"&__a=1&__req=w&__hs=19878.HYP%3Acomet_pkg.2.1..2.1&dpr=1&__ccg=EXCELLENT&__rev=1013954007&__s=fkieln%3Ab2plhs%3Ap2dk89&__hsi=7376550458630188768&__dyn=7AzHxqU5a5Q1ryaxG4Vp40C8b8nwgUao4u5QdwSwAyUco5S3O2Saw8i2S1DwUx60p-0LVEtwMw65xO2OU7m2210wEwgo9oO0-E7m4oaEnxO0Bo7O2l2Utwwwi831wiE567Udo5qfK0zEkxe2GewyAG1jwUBwJK2W5olwUwgojUlDw-wUws9ovUaU3qxWm2Sq2-azo2NwwwOg2cwMwhEkxebwHwNxe6Uak0zU8oC1Hg6C13whEeE4WVU8EdouwjUy2-2K&__csr=gqPgXlOPEj4sQnuT5qmAGnmPQDi4sW4NdiWazmYWS-BIh-kL98HFLrLCVavRKFEBfKl97Ca-HpFXhyeJum9AAjZ1eFi99aGJaV-XAzfBQucnBh-udAKbSGXgN2Qm64UC7rF96rGiK48y9KmubhF9UCEW5Fe5FESam9xalDxabz8yu4fGVF4EWUG2auiFu8wyG2q2idxenxibxa9wyCDgtyFpUx1aezoqxe4UpCBxqUgiCyVHgSHwKwFwWyqwHxm2yUK2iUc-2W26K1bwlUfEb9o4mbzo88aEizUpG0To8UG1Aw9O1yw5cwvo5qu2R07Cwdpwdi0M8ow6Nw0i4e03ZN008bG03Z90fZ07qwhU3Jxe5vw1kK08XwOw3Zo46m09_w60w1Oy0gm0abw6swfvxh0cC0cQw0BIw6Twyw1LO1ag0pvwdy0FE3nw0P080oC1-g666pBxnbK09mg&__comet_req=15&fb_dtsg="+fb+"&jazoest="+jazoest+"&lsd="+lsd+"&__spin_r=1013954007&__spin_b=trunk&__spin_t=1717486991", headers=headers, cookies=text_cookies(cookie), files=files).text
    fbid = res.split('"fbid":"')[1].split('"')[0]
    headers = {
        'accept': '*/*',
        'accept-language': 'vi-VN,vi;q=0.9,fr-FR;q=0.8,fr;q=0.7,en-US;q=0.6,en;q=0.5',
        'content-type': 'application/x-www-form-urlencoded',
        'origin': 'https://web.facebook.com',
        'priority': 'u=1, i',
        'referer': 'https://web.facebook.com/',
        'sec-ch-prefers-color-scheme': 'dark',
        'sec-ch-ua': '"Google Chrome";v="125", "Chromium";v="125", "Not.A/Brand";v="24"',
        'sec-ch-ua-full-version-list': '"Google Chrome";v="125.0.6422.113", "Chromium";v="125.0.6422.113", "Not.A/Brand";v="24.0.0.0"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-model': '""',
        'sec-ch-ua-platform': '"Windows"',
        'sec-ch-ua-platform-version': '"15.0.0"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
        'x-asbd-id': '129477',
        'x-fb-friendly-name': 'ProfileCometProfilePictureSetMutation',
        'x-fb-lsd': lsd,
    }
    data = {
        'av': id_page,
        '__aaid': '0',
        '__user': id_page,
        '__a': '1',
        '__req': '5',
        '__hs': '19877.HYP:comet_pkg.2.1..2.1',
        'dpr': '1',
        '__ccg': 'GOOD',
        '__rev': '1013922354',
        '__s': '6v53m9:0m3f4h:8om7pt',
        '__hsi': '7376203562890668633',
        '__dyn': '7AzHK4HwkEng5K8G6EjBAg2owIxu13wFwhUngS3q2ibwNw9G2Saw8i2S1DwUx60GE5O0BU2_CxS320om78c87m221Fwgo9oO0-E4a3a4oaEnxO0Bo7O2l2Utwwwi831wiE567Udo5qfK0zEkxe2GewDG1jxS6FobrwKxm5oe8464-5pUfEe88o4Wm7-2K0-poarCwLyES0Io88cA0z8c84q58jyUaUcojxK2B08-269wkopg6C13whEeE4WVU-4EdouwjUy2-2K',
        '__csr': 'guNAv3ccmIjaBEbjijRcjshkG8LayjbE8mzsyLlsyTnluyYDaCWFQxntTFnOituBh8yA-BRhB8JJkgwTpfxemVeAqqCKGmVV9oHWAGcomUKVahkAax94CAAyF9AnKjGByoyF8GFaAxWKF4awJyVUOcG4bVF8mxmuiaGU98K2222fxWcyU9bCyaG58nwFyofpAqcwSwqAcxy19G68K7EO2DwGzo625o88K0GA3S1Zwam5EmxyE2ww965U4e0WE1iU0h4w142U06am02bm00PA41LDw0TrzEkwUwaF02zod80eTE2ow4eg0ya01Aaw5Kwbi06v80lWwc-',
        '__comet_req': '15',
        'fb_dtsg': fb,
        'jazoest': jazoest,
        'lsd': lsd,
        '__spin_r': '1013922354',
        '__spin_b': 'trunk',
        '__spin_t': '1717406223',
        'fb_api_caller_class': 'RelayModern',
        'fb_api_req_friendly_name': 'ProfileCometProfilePictureSetMutation',
        'variables': '{"input":{"attribution_id_v2":"ProfileCometTimelineListViewRoot.react,comet.profile.timeline.list,via_cold_start,1717478983355,722790,190055527696468,,","caption":"","existing_photo_id":"'+fbid+'","expiration_time":null,"profile_id":"'+id_page+'","profile_pic_method":"EXISTING","profile_pic_source":"TIMELINE","scaled_crop_rect":{"height":0.73098,"width":1,"x":0,"y":0.13451},"skip_cropping":true,"actor_id":"'+id_page+'","client_mutation_id":"1"},"isPage":false,"isProfile":true,"sectionToken":"UNKNOWN","collectionToken":"UNKNOWN","scale":1,"__relay_internal__pv__ProfileGeminiIsCoinFlipEnabledrelayprovider":false}',
        'server_timestamps': 'true',
        'doc_id': '7688976411185467',
    }
    try:
        ress = requests.post("https://www.facebook.com/api/graphql/", headers=headers, data=data, cookies=text_cookies(cookie)).text
        if 'profilePhoto' in ress:
            return {
                "status": True,
                "text": ress
            }
        else:
            return False
    except:
        return False
def up_bia(cookie, url_png):
    head = {'authority': 'www.facebook.com','accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9','accept-language': 'vi','sec-ch-prefers-color-scheme': 'light','sec-ch-ua': '"Chromium";v="106", "Google Chrome";v="106", "Not;A=Brand";v="99"','sec-ch-ua-mobile': '?0','sec-ch-ua-platform': '"Windows"','sec-fetch-dest': 'document','sec-fetch-mode': 'navigate','sec-fetch-site': 'none','sec-fetch-user': '?1','upgrade-insecure-requests': '1','user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/106.0.0.0 Safari/537.36','viewport-width': '1366',}
    url = requests.get("https://www.facebook.com/me", headers=head, cookies=text_cookies(cookie)).url
    get = requests.get(url, headers=head, cookies=text_cookies(cookie)).text
    try:
        fb = get.split('["DTSGInitialData",[],{"token":"')[1].split('"')[0]
        jazoest = get.split('jazoest=')[1].split('"')[0]
        lsd = get.split('["LSD",[],{"token":"')[1].split('"')[0]
    except:
        return "die"
    try:
        id_page = cookie.split("i_user=")[1].split(";")[0]
    except:
        id_page = cookie.split("i_user=")[1]
    headers = {
        'accept': '*/*',
        'accept-language': 'vi,en-US;q=0.9,en;q=0.8',
        'origin': 'https://web.facebook.com',
        'priority': 'u=1, i',
        'referer': 'https://www.facebook.com/',
        'sec-ch-prefers-color-scheme': 'dark',
        'sec-ch-ua': '"Google Chrome";v="125", "Chromium";v="125", "Not.A/Brand";v="24"',
        'sec-ch-ua-full-version-list': '"Google Chrome";v="125.0.6422.113", "Chromium";v="125.0.6422.113", "Not.A/Brand";v="24.0.0.0"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-model': '""',
        'sec-ch-ua-platform': '"Windows"',
        'sec-ch-ua-platform-version': '"15.0.0"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
        'x-asbd-id': '129477',
        'x-fb-lsd': lsd,
    }

    with open(url_png, "rb") as f:
        data_png = f.read()
    files = {
        'file': ('download2.png', data_png, 'image/png')
    }
    res = requests.post("https://www.facebook.com/profile/cover/comet_upload/?profile_id="+id_page+"&av="+id_page+"&__aaid=0&__user="+id_page+"&__a=1&__req=o&__hs=19977.HYP%3Acomet_pkg.2.1..2.1&dpr=1&__ccg=EXCELLENT&__rev=1016392472&__s=ceh9gn%3Aszt7cq%3A2y4kk1&__hsi=7413284490400245623&__dyn=7AzHxqU5a5Q1ryaxG4Vp41twWwIxu13wFwhUngS3q2ibwNwnof8boG0x8bo6u3y4o1DU2_CxS320om78bbwto88422y11wBz81s8hwGxu782lwv89kbxS1Fwc61awkovwRwlE-U2exi4UaEW2au1jwUBwJK14xm3y11xfxmu3W3y1MBx_wHwdG7EcVEbUGdwb6223908O3216xi4UK2K364UrwFg2fwxyo6J0qo4e4UcEeE4WVU8EdouwjVqwLwHw&__csr=gjhQI9tjfv6A8D4gxmJdsHsRljWrsGsJrH9cyO95CQyWliA4ieKJsxfuCBKoGBYzGHFaDyaWQGiJahja-GAihuUZXBDKXFV9tXV4VRy7GqV9UKh2et4KbBleF9kQiXwChQGCXoFUC48-fx3Ax2uXyrGiuDAKm8Ch9U-LxeibCBHzax_Qq9GEK5Wy8KEGUhyV8K-UO9HUKcUnzEOcwwK2iup0DxbACxyimEOezohByF8rDwyyUjK2Odxa4azFFe9Dx-22m2-4GwgEdV9e8yUKi1NxWqGUgz8a8e9bDwHwLyoeVUcE7e7UkxS3nzGwKwmo2lw17e360abwuU0jLCw0j6Rwmo03L0w2goeE0-K5E3aw70geQ0bIwbKU3vw1bV0e-08swiU08no0gfw1jq0ccw1tNwTBtU12Oa0eow3gokg0cBE0x50e-0Zrxm0alhEy04IE0Tx0&__comet_req=15&fb_dtsg="+fb+"&jazoest="+jazoest+"&lsd="+lsd+"&__spin_r=1016392472&__spin_b=trunk&__spin_t=1726039799", headers=headers, cookies=text_cookies(cookie), files=files).text
    fbid = res.split('"fbid":"')[1].split('"')[0]
    headers = {
        'accept': '*/*',
        'accept-language': 'vi-VN,vi;q=0.9,fr-FR;q=0.8,fr;q=0.7,en-US;q=0.6,en;q=0.5',
        'content-type': 'application/x-www-form-urlencoded',
        'origin': 'https://web.facebook.com',
        'priority': 'u=1, i',
        'referer': 'https://web.facebook.com/',
        'sec-ch-prefers-color-scheme': 'dark',
        'sec-ch-ua': '"Google Chrome";v="125", "Chromium";v="125", "Not.A/Brand";v="24"',
        'sec-ch-ua-full-version-list': '"Google Chrome";v="125.0.6422.113", "Chromium";v="125.0.6422.113", "Not.A/Brand";v="24.0.0.0"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-model': '""',
        'sec-ch-ua-platform': '"Windows"',
        'sec-ch-ua-platform-version': '"15.0.0"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
        'x-asbd-id': '129477',
        'x-fb-friendly-name': 'ProfileCometCoverPhotoUpdateMutation',
        'x-fb-lsd': lsd,
    }
    data = {
        'av': id_page,
        '__aaid': '0',
        '__user': id_page,
        '__a': '1',
        '__req': '5',
        '__hs': '19877.HYP:comet_pkg.2.1..2.1',
        'dpr': '1',
        '__ccg': 'GOOD',
        '__rev': '1013922354',
        '__s': '6v53m9:0m3f4h:8om7pt',
        '__hsi': '7376203562890668633',
        '__dyn': '7AzHK4HwkEng5K8G6EjBAg2owIxu13wFwhUngS3q2ibwNw9G2Saw8i2S1DwUx60GE5O0BU2_CxS320om78c87m221Fwgo9oO0-E4a3a4oaEnxO0Bo7O2l2Utwwwi831wiE567Udo5qfK0zEkxe2GewDG1jxS6FobrwKxm5oe8464-5pUfEe88o4Wm7-2K0-poarCwLyES0Io88cA0z8c84q58jyUaUcojxK2B08-269wkopg6C13whEeE4WVU-4EdouwjUy2-2K',
        '__csr': 'guNAv3ccmIjaBEbjijRcjshkG8LayjbE8mzsyLlsyTnluyYDaCWFQxntTFnOituBh8yA-BRhB8JJkgwTpfxemVeAqqCKGmVV9oHWAGcomUKVahkAax94CAAyF9AnKjGByoyF8GFaAxWKF4awJyVUOcG4bVF8mxmuiaGU98K2222fxWcyU9bCyaG58nwFyofpAqcwSwqAcxy19G68K7EO2DwGzo625o88K0GA3S1Zwam5EmxyE2ww965U4e0WE1iU0h4w142U06am02bm00PA41LDw0TrzEkwUwaF02zod80eTE2ow4eg0ya01Aaw5Kwbi06v80lWwc-',
        '__comet_req': '15',
        'fb_dtsg': fb,
        'jazoest': jazoest,
        'lsd': lsd,
        '__spin_r': '1013922354',
        '__spin_b': 'trunk',
        '__spin_t': '1717406223',
        'fb_api_caller_class': 'RelayModern',
        'fb_api_req_friendly_name': 'ProfileCometCoverPhotoUpdateMutation',
        'variables': '{"input":{"attribution_id_v2":"ProfileCometTimelineListViewRoot.react,comet.profile.timeline.list,via_cold_start,1726039800760,700087,190055527696468,,","cover_photo_id":"'+fbid+'","focus":{"x":0.5,"y":0.49993570785649993},"target_user_id":"'+id_page+'","actor_id":"'+id_page+'","client_mutation_id":"1"},"scale":1,"contextualProfileContext":null}',
        'server_timestamps': 'true',
        'doc_id': '7221688354540945',
    }
    try:
        ress = requests.post("https://www.facebook.com/api/graphql/", headers=headers, data=data, cookies=text_cookies(cookie)).text
        if 'basic_cover_photo' in ress:
            return {
                "status": True,
                "text": ress
            }
        else:
            return False
    except:
        return False
def get_all_cookie(cookie):
    head = {'authority': 'www.facebook.com','accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9','accept-language': 'vi','sec-ch-prefers-color-scheme': 'light','sec-ch-ua': '"Chromium";v="106", "Google Chrome";v="106", "Not;A=Brand";v="99"','sec-ch-ua-mobile': '?0','sec-ch-ua-platform': '"Windows"','sec-fetch-dest': 'document','sec-fetch-mode': 'navigate','sec-fetch-site': 'none','sec-fetch-user': '?1','upgrade-insecure-requests': '1','user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/106.0.0.0 Safari/537.36','viewport-width': '1366',}
    url = requests.get("https://www.facebook.com/me", headers=head, cookies=text_cookies(cookie)).url
    get = requests.get(url, headers=head, cookies=text_cookies(cookie)).text
    try:
        name_account = get.split('"NAME":"')[1].split('"')[0]
        fb = get.split('["DTSGInitialData",[],{"token":"')[1].split('"')[0]
        jazoest = get.split('jazoest=')[1].split('"')[0]
        lsd = get.split('["LSD",[],{"token":"')[1].split('"')[0]
    except:
        return "die"
    try:
        id_acc = cookie.split("c_user=")[1].split(";")[0]
    except:
        id_acc = cookie.split("c_user=")[1]
    headers = {
        "Accept-Language": "vi,en-US;q=0.9,en;q=0.8",
        "Connection": "keep-alive",
        "Content-Type": "application/x-www-form-urlencoded",
        "Cookie": cookie,
        "Host": "www.facebook.com",
        "Origin": "https://www.facebook.com",
        "Referer": "https://www.facebook.com/",
        "sec-ch-prefers-color-scheme": "dark",
        "sec-ch-ua": '"Google Chrome";v="125", "Chromium";v="125", "Not.A/Brand";v="24"',
        "sec-ch-ua-full-version-list": '"Google Chrome";v="125.0.6422.114", "Chromium";v="125.0.6422.114", "Not.A/Brand";v="24.0.0.0"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-model": '""',
        "sec-ch-ua-platform": '"Windows"',
        "sec-ch-ua-platform-version": '"17.0.0"',
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-origin",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        "X-ASBD-ID": "129477",
        "X-FB-Friendly-Name": "PagesCometLaunchpointUnifiedQueryPagesListRedesignedQuery",
        "X-FB-LSD": "nJ1m47jh105RiMspt-z8Qy"
    }
    data = {
        'av': id_acc,
        '__aaid': '0',
        '__user': id_acc,
        '__a': '1',
        '__req': '5',
        '__hs': '19877.HYP:comet_pkg.2.1..2.1',
        'dpr': '1',
        '__ccg': 'GOOD',
        '__rev': '1013922354',
        '__s': '6v53m9:0m3f4h:8om7pt',
        '__hsi': '7376203562890668633',
        '__dyn': '7AzHK4HwkEng5K8G6EjBAg2owIxu13wFwhUngS3q2ibwNw9G2Saw8i2S1DwUx60GE5O0BU2_CxS320om78c87m221Fwgo9oO0-E4a3a4oaEnxO0Bo7O2l2Utwwwi831wiE567Udo5qfK0zEkxe2GewDG1jxS6FobrwKxm5oe8464-5pUfEe88o4Wm7-2K0-poarCwLyES0Io88cA0z8c84q58jyUaUcojxK2B08-269wkopg6C13whEeE4WVU-4EdouwjUy2-2K',
        '__csr': 'guNAv3ccmIjaBEbjijRcjshkG8LayjbE8mzsyLlsyTnluyYDaCWFQxntTFnOituBh8yA-BRhB8JJkgwTpfxemVeAqqCKGmVV9oHWAGcomUKVahkAax94CAAyF9AnKjGByoyF8GFaAxWKF4awJyVUOcG4bVF8mxmuiaGU98K2222fxWcyU9bCyaG58nwFyofpAqcwSwqAcxy19G68K7EO2DwGzo625o88K0GA3S1Zwam5EmxyE2ww965U4e0WE1iU0h4w142U06am02bm00PA41LDw0TrzEkwUwaF02zod80eTE2ow4eg0ya01Aaw5Kwbi06v80lWwc-',
        '__comet_req': '15',
        'fb_dtsg': fb,
        'jazoest': jazoest,
        'lsd': lsd,
        '__spin_r': '1013922354',
        '__spin_b': 'trunk',
        '__spin_t': '1717406223',
        'fb_api_caller_class': 'RelayModern',
        'fb_api_req_friendly_name': 'PagesCometLaunchpointUnifiedQueryPagesListRedesignedQuery',
        'variables': '{"scale":1}',
        'server_timestamps': 'true',
        'doc_id': '7873239136029702',
    }
    all_cookie = []
    res = requests.post("https://www.facebook.com/api/graphql/", headers=headers, data=data, cookies=text_cookies(cookie)).json()
    data = res["data"]["viewer"]["actor"]["additional_profiles_with_biz_tools"]["edges"]
    for item in data:
        id_page = item['node']['id']
        all_cookie.append(cookie + "i_user=" + str(id_page) + ";")
    feedCursor = res["data"]["viewer"]["actor"]["additional_profiles_with_biz_tools"]["page_info"]["end_cursor"]
    check = res["data"]["viewer"]["actor"]["additional_profiles_with_biz_tools"]["page_info"]["has_next_page"]
    while True:
        if check == True:
            headers = {
                "Accept-Language": "vi,en-US;q=0.9,en;q=0.8",
                "Connection": "keep-alive",
                "Content-Type": "application/x-www-form-urlencoded",
                "Cookie": cookie,
                "Host": "www.facebook.com",
                "Origin": "https://www.facebook.com",
                "Referer": "https://www.facebook.com/",
                "sec-ch-prefers-color-scheme": "dark",
                "sec-ch-ua": '"Google Chrome";v="125", "Chromium";v="125", "Not.A/Brand";v="24"',
                "sec-ch-ua-full-version-list": '"Google Chrome";v="125.0.6422.114", "Chromium";v="125.0.6422.114", "Not.A/Brand";v="24.0.0.0"',
                "sec-ch-ua-mobile": "?0",
                "sec-ch-ua-model": '""',
                "sec-ch-ua-platform": '"Windows"',
                "sec-ch-ua-platform-version": '"17.0.0"',
                "Sec-Fetch-Dest": "empty",
                "Sec-Fetch-Mode": "cors",
                "Sec-Fetch-Site": "same-origin",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
                "X-ASBD-ID": "129477",
                "X-FB-Friendly-Name": "PagesCometLaunchPointUnifiedQueryPagesListRedesignedUpdatedPagesSectionQuery",
                "X-FB-LSD": "nJ1m47jh105RiMspt-z8Qy"
            }
            data = {
                'av': id_acc,
                '__aaid': '0',
                '__user': id_acc,
                '__a': '1',
                '__req': '5',
                '__hs': '19877.HYP:comet_pkg.2.1..2.1',
                'dpr': '1',
                '__ccg': 'GOOD',
                '__rev': '1014018680',
                '__s': '2kq3t5:7ri6fs:flxa75',
                '__hsi': '7377316486695249069',
                '__dyn': '7AzHK4HwkEng5K8G6EjBAg2owIxu13wFwnUW3q2ibwNw9G2Sawba1DwUx60GE3Qwb-q7oc81xoswMwto886C11wBz81s8hwGxu782lwv89kbxS2218wc61awkovwRwlE-U2exi4UaEW2uE5e3ym2SUbElxm1Wxfxmu3W3y261eBx_wHwfCm2CVEbUGdwb61jg2cwMwrUK2K364UrwFg2fwxyo6J0qo4e16wWwjHDzUiwRK6E4-8wLwHw',
                '__csr': 'huwAB998TE9tE_T4TqT4OlsQgIS89mAgg_t-GmBkyd8tWGlmWqzJ_hjrF9fKZF5BBWSduWAVdaiUHKfCVkVKp4yoCcgKjzEkWgu_D-EOnzFogGWKczk8wzxmbK9yEnDxyGxCewFwEGm9xi4VUKbwRxK48bUuw8e68G2G2qEy2ufxS3a1awgE7-2q3q1Owd-0lGewrEG0EU0nBg5a0eNw05t8g0tPx607v81BEco0fVU0Y201Ifw1pW0BE',
                '__comet_req': '15',
                'fb_dtsg': fb,
                'jazoest': jazoest,
                'lsd': lsd,
                '__spin_r': '1014018680',
                '__spin_b': 'trunk',
                '__spin_t': '1717665346',
                'fb_api_caller_class': 'RelayModern',
                'fb_api_req_friendly_name': 'PagesCometLaunchPointUnifiedQueryPagesListRedesignedUpdatedPagesSectionQuery',
                'variables': '{"count":10,"cursor":"'+feedCursor+'","scale":1}',
                'server_timestamps': 'true',
                'doc_id': '7693664663985026',
            }
            res = requests.post('https://web.facebook.com/api/graphql/', cookies=text_cookies(cookie), headers=headers, data=data).json()
            data = res["data"]["viewer"]["actor"]["additional_profiles_with_biz_tools"]["edges"]
            for item in data:
                id_page = item['node']['id']
                all_cookie.append(cookie + "i_user=" + str(id_page) + ";")
            feedCursor = res["data"]["viewer"]["actor"]["additional_profiles_with_biz_tools"]["page_info"]["end_cursor"]
            check = res["data"]["viewer"]["actor"]["additional_profiles_with_biz_tools"]["page_info"]["has_next_page"]
            continue
        else:
            break
    return [
        {
            "name": name_account,
            "all_cookie": all_cookie
        }
    ]
def create_message_with_entities(text, name_uid_map, id_bv, id_page):
    ranges = []
    for name, uid in name_uid_map.items():
        offset = text.find(name)
        if offset != -1:
            length = len(name)
            ranges.append({
                "entity": {"id": uid},
                "length": length,
                "offset": offset
            })
    message = {
        "input": {
            "message": {
                "ranges": ranges,
                "text": text
            },
            "photo_id": id_bv,
            "actor_id": id_page,
            "client_mutation_id": "1"
        },
        "scale": 1
    }

    return message

class Worker(QtCore.QThread):
    progress_signal = QtCore.pyqtSignal(int, int, str)

    def __init__(self, cookie_page, row, delay, dungluong, all_link, readnd, slpagetag, semaphore, parent=None):
        super(Worker, self).__init__(parent)
        self.cookie_page = cookie_page
        self.row = row
        self.delay = delay
        self.dungluong = dungluong
        self.all_link = all_link
        self.readnd = readnd
        self.slpagetag = slpagetag
        self.stt_false = 0
        self.stt = 0
        self.semaphore = semaphore

    def run(self):
        self.semaphore.acquire()

        try:

            self.progress_signal.emit(self.row, 5, "Tiến Hành Up Avatar")
            while True:
                upavt = up_avt(self.cookie_page, "page.jpg")
                if "status" in upavt and upavt["status"] == True:
                    self.stt += 1
                    self.progress_signal.emit(self.row, 3, str(self.stt))
                    self.progress_signal.emit(self.row, 5, "Up Avatar Thành Công")
                    time.sleep(3)
                    try:
                        id_page = self.cookie_page.split("i_user=")[1].split(";")[0]
                        id_bv = upavt["text"].split('"profilePhoto":{"url":"')[1].split('"')[0]
                        id_bv = id_bv.split('?fbid=')[1].split('&set')[0]
                    except:
                        id_page = self.cookie_page.split("i_user=")[1]
                    break
                elif upavt == "die":
                    self.progress_signal.emit(self.row, 5, "Cookie Die")
                    return
                else:
                    self.stt_false += 1
                    self.progress_signal.emit(self.row, 4, str(self.stt_false))
                    self.progress_signal.emit(self.row, 5, "Up Avatar Thất Bại")
                if self.stt_false > self.dungluong:
                    self.progress_signal.emit(self.row, 5, f"Đã Dừng Do Lỗi Quá {str(self.dungluong)} Lần")
                    return

                for x in range(int(self.delay), 0, -1):
                    self.progress_signal.emit(self.row, 5, f"Tiếp Tục Up Sau {x} giây.")
                    time.sleep(1)
            for x in range(int(self.delay), 0, -1):
                self.progress_signal.emit(self.row, 5, f"Tiếp Tục Edit Post Sau {x} giây.")
                time.sleep(1)
            if self.slpagetag > len(all_link):
                print(f"Số lượng UID cần lấy ({self.slpagetag}) lớn hơn số lượng UID có sẵn ({len(all_link)}). Lấy toàn bộ UID có sẵn.")
                random_uids = all_link
            else:
                random_uids = random.sample(all_link, self.slpagetag)
            all_name = []
            name_uid_map = {}
            for uid in random_uids:
                name = getnamePage(uid)
                all_name.append(name)
                name_uid_map[name] = uid
                all_link.remove(uid)

            nd_name = "\n".join(all_name)
            gop_nd = self.readnd + "\n" + nd_name
            message_with_entities = create_message_with_entities(gop_nd, name_uid_map, id_bv, id_page)
            variables = json.dumps(message_with_entities, separators=(',', ':'))
            self.stt_false = 0
            while True:
                editpost = edit_Post(self.cookie_page, variables)
                if editpost == True:
                    self.stt += 1
                    self.progress_signal.emit(self.row, 3, str(self.stt))
                    self.progress_signal.emit(self.row, 5, "Up Nội Dung & Tag Uid Done")
                    time.sleep(3)
                    break
                elif editpost == "die":
                    self.progress_signal.emit(self.row, 5, "Cookie Die")
                    return
                else:
                    self.stt_false += 1
                    self.progress_signal.emit(self.row, 4, str(self.stt_false))
                    self.progress_signal.emit(self.row, 5, "Up Nội Dung & Tag Uid Thất Bại")

                if self.stt_false > self.dungluong:
                    self.progress_signal.emit(self.row, 5, f"Đã Dừng Do Lỗi Quá {str(self.dungluong)} Lần")
                    return

                for x in range(int(self.delay), 0, -1):
                    self.progress_signal.emit(self.row, 5, f"Tiếp Tục Up Sau {x} giây.")
                    time.sleep(1)
            for x in range(int(self.delay), 0, -1):
                self.progress_signal.emit(self.row, 5, f"Tiếp Tục Up Bìa Sau {x} giây.")
                time.sleep(1)
            self.stt_false = 0
            while True:
                upavt = up_bia(self.cookie_page, "page.jpg")
                if "status" in upavt and upavt["status"] == True:
                    self.stt += 1
                    self.progress_signal.emit(self.row, 3, str(self.stt))
                    self.progress_signal.emit(self.row, 5, "Up Bìa Thành Công")
                    time.sleep(3)
                    try:
                        id_page = self.cookie_page.split("i_user=")[1].split(";")[0]
                        id_bv = upavt["text"].split('"photo":{"id":"')[1].split('"')[0]
                    except:
                        id_page = self.cookie_page.split("i_user=")[1]
                    break
                elif upavt == "die":
                    self.progress_signal.emit(self.row, 5, "Cookie Die")
                    return
                else:
                    self.stt_false += 1
                    self.progress_signal.emit(self.row, 4, str(self.stt_false))
                    self.progress_signal.emit(self.row, 5, "Up Bìa Thất Bại")

                if self.stt_false > self.dungluong:
                    self.progress_signal.emit(self.row, 5, f"Đã Dừng Do Lỗi Quá {str(self.dungluong)} Lần")
                    return

                for x in range(int(self.delay), 0, -1):
                    self.progress_signal.emit(self.row, 5, f"Tiếp Tục Up Sau {x} giây.")
                    time.sleep(1)

            for x in range(int(self.delay), 0, -1):
                self.progress_signal.emit(self.row, 5, f"Tiếp Tục Edit Post Bìa Sau {x} giây.")
                time.sleep(1)
            if self.slpagetag > len(all_link):
                print(f"Số lượng UID cần lấy ({self.slpagetag}) lớn hơn số lượng UID có sẵn ({len(all_link)}). Lấy toàn bộ UID có sẵn.")
                random_uids = all_link
            else:
                random_uids = random.sample(all_link, self.slpagetag)
            all_name = []
            name_uid_map = {}
            for uid in random_uids:
                name = getnamePage(uid)
                all_name.append(name)
                name_uid_map[name] = uid
                all_link.remove(uid)

            nd_name = "\n".join(all_name)
            gop_nd = self.readnd + "\n" + nd_name
            message_with_entities = create_message_with_entities(gop_nd, name_uid_map, id_bv, id_page)
            variables = json.dumps(message_with_entities, separators=(',', ':'))
            self.stt_false = 0
            while True:
                editpost = edit_Post(self.cookie_page, variables)
                if editpost == True:
                    self.stt += 1
                    self.progress_signal.emit(self.row, 3, str(self.stt))
                    self.progress_signal.emit(self.row, 5, "Up Nội Dung & Tag Uid Done")
                    time.sleep(3)
                    break
                elif editpost == "die":
                    self.progress_signal.emit(self.row, 5, "Cookie Die")
                    return
                else:
                    self.stt_false += 1
                    self.progress_signal.emit(self.row, 4, str(self.stt_false))
                    self.progress_signal.emit(self.row, 5, "Up Nội Dung & Tag Uid Thất Bại")

                if self.stt_false > self.dungluong:
                    self.progress_signal.emit(self.row, 5, f"Đã Dừng Do Lỗi Quá {str(self.dungluong)} Lần")
                    return

                for x in range(int(self.delay), 0, -1):
                    self.progress_signal.emit(self.row, 5, f"Tiếp Tục Up Sau {x} giây.")
                    time.sleep(1)


            self.progress_signal.emit(self.row, 5, "Đã Chạy Xong")
        finally:
            # Giải phóng semaphore sau khi công việc hoàn tất
            self.semaphore.release()

class CookieWorker(QThread):
    result_ready = pyqtSignal(int, str, list) 
    update_listacc = pyqtSignal(int, int, str) 
    def __init__(self, row, cookie):
        super().__init__()
        self.row = row
        self.cookie = cookie

    def run(self):
        self.update_listacc.emit(self.row, 4, "Tiến Hành Get Page") 
        all_ck_page = get_all_cookie(self.cookie)
        
        if all_ck_page == "die":
            self.result_ready.emit(self.row, "die", []) 
        else:
            self.result_ready.emit(self.row, "success", all_ck_page)
check_file_cookie = []
all_link = []
class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setObjectName("MainWindow")
        MainWindow.setWindowTitle("TOOL UP AVARTA & BÌA (SET EDIT POST) PAGE FACEBOOK")
        icon = QtGui.QIcon("page.jpg")
        MainWindow.setWindowIcon(icon)
        MainWindow.resize(1458, 416)
        self.centralwidget = QtWidgets.QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")
        self.label = QtWidgets.QLabel(self.centralwidget)
        self.label.setGeometry(QtCore.QRect(10, 20, 71, 16))
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(10)
        font.setBold(False)
        font.setWeight(50)
        self.label.setFont(font)
        self.label.setObjectName("label")
        self.label_2 = QtWidgets.QLabel(self.centralwidget)
        self.label_2.setGeometry(QtCore.QRect(10, 50, 101, 16))
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(10)
        font.setBold(False)
        font.setWeight(50)
        self.label_2.setFont(font)
        self.label_2.setObjectName("label_2")
        self.label_3 = QtWidgets.QLabel(self.centralwidget)
        self.label_3.setGeometry(QtCore.QRect(10, 80, 111, 16))
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(10)
        font.setBold(False)
        font.setWeight(50)
        self.label_3.setFont(font)
        self.label_3.setObjectName("label_3")
        self.label_4 = QtWidgets.QLabel(self.centralwidget)
        self.label_4.setGeometry(QtCore.QRect(10, 110, 121, 16))
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(10)
        font.setBold(False)
        font.setWeight(50)
        self.label_4.setFont(font)
        self.label_4.setObjectName("label_4")
        self.label_5 = QtWidgets.QLabel(self.centralwidget)
        self.label_5.setGeometry(QtCore.QRect(10, 140, 101, 16))
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(10)
        font.setBold(False)
        font.setWeight(50)
        self.label_5.setFont(font)
        self.label_5.setObjectName("label_5")
        self.label_6 = QtWidgets.QLabel(self.centralwidget)
        self.label_6.setGeometry(QtCore.QRect(10, 170, 131, 16))
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(10)
        font.setBold(False)
        font.setWeight(50)
        self.label_6.setFont(font)
        self.label_6.setObjectName("label_6")
        self.mouidlist = QtWidgets.QPushButton(self.centralwidget)
        self.mouidlist.setGeometry(QtCore.QRect(130, 50, 51, 21))
        self.mouidlist.setObjectName("mouidlist")
        self.spinBox = QtWidgets.QSpinBox(self.centralwidget)
        self.spinBox.setGeometry(QtCore.QRect(70, 20, 42, 22))
        self.spinBox.setObjectName("spinBox")
        self.spinBox_2 = QtWidgets.QSpinBox(self.centralwidget)
        self.spinBox_2.setGeometry(QtCore.QRect(140, 110, 42, 22))
        self.spinBox_2.setObjectName("spinBox_2")
        self.spinBox_3 = QtWidgets.QSpinBox(self.centralwidget)
        self.spinBox_3.setGeometry(QtCore.QRect(140, 140, 42, 22))
        self.spinBox_3.setObjectName("spinBox_3")
        self.spinBox_4 = QtWidgets.QSpinBox(self.centralwidget)
        self.spinBox_4.setGeometry(QtCore.QRect(140, 170, 42, 22))
        self.spinBox_4.setObjectName("spinBox_4")
        self.spinBox_5 = QtWidgets.QSpinBox(self.centralwidget)
        self.spinBox_5.setGeometry(QtCore.QRect(140, 80, 42, 22))
        self.spinBox_5.setObjectName("spinBox_5")
        self.label_7 = QtWidgets.QLabel(self.centralwidget)
        self.label_7.setGeometry(QtCore.QRect(120, 20, 61, 21))
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(10)
        font.setBold(True)
        font.setWeight(100)
        self.label_7.setFont(font)
        self.label_7.setObjectName("label_7")
        self.inputnoidung = QtWidgets.QPlainTextEdit(self.centralwidget)
        self.inputnoidung.setGeometry(QtCore.QRect(190, 220, 611, 151))
        self.inputnoidung.setObjectName("inputnoidung")
        self.label_8 = QtWidgets.QLabel(self.centralwidget)
        self.label_8.setGeometry(QtCore.QRect(190, 200, 101, 16))
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(10)
        font.setBold(False)
        font.setWeight(50)
        self.label_8.setFont(font)
        self.label_8.setObjectName("label_8")
        self.listviewaccount = QtWidgets.QTableWidget(self.centralwidget)
        self.listviewaccount.setGeometry(QtCore.QRect(190, 11, 611, 191))
        self.listviewaccount.setObjectName("listviewaccount")
        self.listviewaccount.setColumnCount(5)
        self.listviewaccount.setRowCount(0)
        self.listviewpage = QtWidgets.QTableWidget(self.centralwidget)
        self.listviewpage.setGeometry(QtCore.QRect(810, 10, 641, 361))
        self.listviewpage.setObjectName("listviewpage")
        self.listviewpage.setColumnCount(6)
        self.listviewpage.setRowCount(0)
        self.buttonbatdau = QtWidgets.QPushButton(self.centralwidget)
        self.buttonbatdau.setGeometry(QtCore.QRect(10, 200, 171, 81))
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(14)
        font.setBold(True)
        font.setWeight(75)
        self.buttonbatdau.setFont(font)
        self.buttonbatdau.setObjectName("buttonbatdau")
        self.buttonstop = QtWidgets.QPushButton(self.centralwidget)
        self.buttonstop.setGeometry(QtCore.QRect(10, 290, 171, 81))
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(14)
        font.setBold(True)
        font.setWeight(75)
        self.buttonstop.setFont(font)
        self.buttonstop.setObjectName("buttonstop")
        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QtWidgets.QMenuBar(MainWindow)
        self.menubar.setGeometry(QtCore.QRect(0, 0, 1448, 21))
        self.menubar.setObjectName("menubar")
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QtWidgets.QStatusBar(MainWindow)
        self.statusbar.setObjectName("statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)
        QtCore.QMetaObject.connectSlotsByName(MainWindow)
        #====[ List VIEW ACCOUNT ]======
        self.listviewaccount.setHorizontalHeaderLabels(['#','UID', 'Cookie', 'Tên', 'Trạng Thái'])
        self.listviewaccount.setColumnWidth(0, 30)
        self.listviewaccount.setColumnWidth(1, 100)
        self.listviewaccount.setColumnWidth(2, 155)
        self.listviewaccount.setColumnWidth(3, 100)
        self.listviewaccount.setColumnWidth(4, 200)
        header_checkbox = QtWidgets.QCheckBox()
        header_checkbox.setStyleSheet("margin-left:50%; margin-right:50%;")
        header_checkbox.stateChanged.connect(self.toggle_all_checkboxes)
        
        header_layout = QtWidgets.QHBoxLayout()
        header_layout.addWidget(header_checkbox)
        header_layout.setAlignment(QtCore.Qt.AlignCenter)
        header_layout.setContentsMargins(0, 0, 0, 0)

        header_widget = QtWidgets.QWidget()
        header_widget.setLayout(header_layout)
        self.listviewaccount.setCellWidget(0, 0, header_widget)

        self.checkboxes = []
        for row in range(self.listviewaccount.rowCount()):
            checkbox = QtWidgets.QCheckBox()
            self.checkboxes.append(checkbox)
            self.listviewaccount.setCellWidget(row, 0, checkbox)

        self.listviewaccount.setColumnWidth(0, 50)
        self.listviewaccount.setSelectionMode(QtWidgets.QAbstractItemView.MultiSelection)
        self.listviewaccount.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.listviewaccount.setContextMenuPolicy(Qt.CustomContextMenu)
        self.listviewaccount.customContextMenuRequested.connect(self.showContextMenu)
        #====[ List VIEW PAGE ]======
        self.listviewpage.setHorizontalHeaderLabels(['#','ID Page', 'Cookie', 'Ok', 'Lỗi', 'Trạng Thái'])
        self.listviewpage.setColumnWidth(0, 30)
        self.listviewpage.setColumnWidth(1, 120)
        self.listviewpage.setColumnWidth(2, 180)
        self.listviewpage.setColumnWidth(3, 30)
        self.listviewpage.setColumnWidth(4, 30)
        self.listviewpage.setColumnWidth(5, 200)
        header_checkbox = QtWidgets.QCheckBox()
        header_checkbox.setStyleSheet("margin-left:50%; margin-right:50%;")
        header_checkbox.stateChanged.connect(self.toggle_all_checkboxes_page)
        
        header_layout = QtWidgets.QHBoxLayout()
        header_layout.addWidget(header_checkbox)
        header_layout.setAlignment(QtCore.Qt.AlignCenter)
        header_layout.setContentsMargins(0, 0, 0, 0)

        header_widget = QtWidgets.QWidget()
        header_widget.setLayout(header_layout)
        self.listviewpage.setCellWidget(0, 0, header_widget)

        self.checkboxes_page = []
        for row in range(self.listviewpage.rowCount()):
            checkbox_page = QtWidgets.QCheckBox()
            self.checkboxes_page.append(checkbox_page)
            self.listviewpage.setCellWidget(row, 0, checkbox_page)

        self.listviewpage.setColumnWidth(0, 50)
        self.listviewpage.setSelectionMode(QtWidgets.QAbstractItemView.MultiSelection)
        self.listviewpage.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.listviewpage.setContextMenuPolicy(Qt.CustomContextMenu)
        self.listviewpage.customContextMenuRequested.connect(self.showContextMenu_page)
        #=====[ Các Chức Năng Khác ]=============
        self.mouidlist.clicked.connect(lambda: self.mo_file_uid_link())
        self.buttonbatdau.clicked.connect(lambda: self.start())
        self.buttonstop.clicked.connect(lambda: self.stop())
        #====[ Spin Box ]==========
        self.spinBox.setMinimum(1)
        self.spinBox.setMaximum(50)
        self.spinBox.setValue(1)

        self.spinBox_5.setMinimum(1)
        self.spinBox_5.setMaximum(50)
        self.spinBox_5.setValue(1)

        self.spinBox_3.setMinimum(2)
        self.spinBox_3.setValue(2)

        self.spinBox_4.setMinimum(5)
        self.spinBox.setMaximum(50)
        self.spinBox.setValue(5)
    def retranslateUi(self, MainWindow):
        _translate = QtCore.QCoreApplication.translate
        MainWindow.setWindowTitle(_translate("MainWindow", "TOOL UP AVARTA & BÌA (SET EDIT POST) PAGE FACEBOOK"))
        self.label.setText(_translate("MainWindow", "Số Luồng"))
        self.label_2.setText(_translate("MainWindow", "List Uid Page Tag"))
        self.label_3.setText(_translate("MainWindow", "Số Lượng Page Tag"))
        self.label_4.setText(_translate("MainWindow", "Số Lượng Trên 1 Page"))
        self.label_5.setText(_translate("MainWindow", "Delay Sau Khi Up"))
        self.label_6.setText(_translate("MainWindow", "Dừng Khi Lỗi Liên Tục"))
        self.mouidlist.setText(_translate("MainWindow", "Mở File"))
        self.label_7.setText(_translate("MainWindow", "Tổng:"))
        self.label_8.setText(_translate("MainWindow", "Nội Dung:"))
        self.buttonbatdau.setText(_translate("MainWindow", "Bắt Đầu"))
        self.buttonstop.setText(_translate("MainWindow", "Dừng lại"))
    def start(self):
        if len(check_file_cookie) == 0:
            self.showMessageBox("Thông Báo", "Vui Lòng Add Cookie.")
            return
        if len(all_link) == 0:
            self.showMessageBox("Thông Báo", "Vui Lòng Thêm List Uid Page.")
            return
        readnd = self.inputnoidung.toPlainText()
        if readnd == "":
            self.showMessageBox("Thông Báo", "Vui Lòng Điền Nội Dung.")
            return

        checked_cookies = []
        rows_to_update = []
        for row in range(self.listviewpage.rowCount()):
            checkbox_widget = self.listviewpage.cellWidget(row, 0)
            if isinstance(checkbox_widget, QtWidgets.QCheckBox):
                if checkbox_widget.isChecked():
                    cookie_item = self.listviewpage.item(row, 2)
                    if cookie_item is not None:
                        checked_cookies.append(cookie_item.text())
                        rows_to_update.append(row)
        delay = self.spinBox_3.value()
        dungluong = self.spinBox_4.value()
        slpagetag = self.spinBox_5.value()
        soluong = self.spinBox.value()
        semaphore = QSemaphore(soluong)
        self.workers = []
        for i, cookie_page in enumerate(checked_cookies):
            worker = Worker(cookie_page, rows_to_update[i], delay, dungluong, all_link, readnd, slpagetag, semaphore)
            worker.progress_signal.connect(self.update_listviewpage)
            self.workers.append(worker)
            worker.start()


    def update_listviewpage(self, row, collum, message):
        self.listviewpage.setItem(row, collum, QtWidgets.QTableWidgetItem(message))


    def getAllPage(self):
        self.threads = []
        checked_cookies = []
        rows_to_update = []

        for row in range(self.listviewaccount.rowCount()):
            checkbox_widget = self.listviewaccount.cellWidget(row, 0)
            if isinstance(checkbox_widget, QtWidgets.QCheckBox):
                if checkbox_widget.isChecked():
                    cookie_item = self.listviewaccount.item(row, 2)
                    if cookie_item is not None:
                        checked_cookies.append(cookie_item.text())
                        rows_to_update.append(row)
        for i, cookie in enumerate(checked_cookies):
            thread = CookieWorker(rows_to_update[i], cookie)
            thread.result_ready.connect(self.handle_result) 
            thread.update_listacc.connect(self.updatelissac) 
            thread.start()
            self.threads.append(thread)
    def updatelissac(self, row, collum, message):
        self.listviewaccount.setItem(row, collum, QtWidgets.QTableWidgetItem(message))
    def stop(self):
        print("stop")
    def mo_file_uid_link(self):
        global all_link
        file_path = "file_link.txt"
        if not os.path.exists(file_path):
            with open(file_path, 'w', encoding='utf-8') as file:
                file.write('')
        if platform.system() == "Darwin": 
            subprocess.run(['open', file_path])
        else:
            subprocess.run(['notepad.exe', file_path])

        with open(file_path, 'r', encoding='utf-8') as file:
            data = file.read().splitlines()
        self.label_7.setText("TỔNG: \n" + str(len(data)))
        self.label_7.setStyleSheet("font-size: 10px;")
        all_link = data
    def showMessageBox(self, title, text):
        msg_box = QMessageBox()
        msg_box.setWindowTitle(title)
        msg_box.setText(text)
        msg_box.setIcon(QMessageBox.Icon.Warning)
        font = msg_box.font()
        font.setPointSize(14)
        msg_box.setFont(font)
        msg_box.setStyleSheet("QMessageBox{min-width: 300px;}")
        msg_box.exec()
    def showContextMenu_page(self, position):
        menu = QMenu()
        action_sub1 = QAction("Xóa Hàng")
        action_sub2 = QAction("Xóa Tất Cả")
        action_sub1_2 = QAction("Tắt Tất Cả Tick")
        action_sub2_2 = QAction("Chọn Tất Cả Tick")
        menu.addAction(action_sub1)
        menu.addAction(action_sub2)
        menu.addAction(action_sub1_2)
        menu.addAction(action_sub2_2)
        action_sub1.triggered.connect(self.xoaHang_page)
        action_sub2.triggered.connect(self.xoaTatCa_page)
        action_sub1_2.triggered.connect(self.tatTatCaTick_page)
        action_sub2_2.triggered.connect(self.moTatCaTick)
        menu.exec_(self.listviewpage.viewport().mapToGlobal(position))

    def xoaTatCa_page(self):
        self.listviewpage.setRowCount(0)
    def xoaHang_page(self):
        selected_rows = sorted(set(index.row() for index in self.listviewpage.selectedIndexes()))
        for row in reversed(selected_rows):
            self.listviewpage.removeRow(row)
    def tatTatCaTick_page(self):
        self.toggle_all_checkboxes_page(QtCore.Qt.Unchecked)
    def moTatCaTick_page(self):
        self.toggle_all_checkboxes_page(QtCore.Qt.Checked)
    def showContextMenu(self, position):
        menu = QMenu()
        action1 = QAction("Thêm Cookie")
        menu.addAction(action1)
        acttion2 = QAction("Get Page")
        menu.addAction(acttion2)
        action_sub1 = QAction("Xóa Hàng")
        action_sub2 = QAction("Xóa Tất Cả")
        action_sub1_2 = QAction("Tắt Tất Cả Tick")
        action_sub2_2 = QAction("Chọn Tất Cả Tick")
        menu.addAction(action_sub1)
        menu.addAction(action_sub2)
        menu.addAction(action_sub1_2)
        menu.addAction(action_sub2_2)
        action1.triggered.connect(self.themCookie)
        acttion2.triggered.connect(self.getAllPage)
        action_sub1.triggered.connect(self.xoaHang)
        action_sub2.triggered.connect(self.xoaTatCa)
        action_sub1_2.triggered.connect(self.tatTatCaTick)
        action_sub2_2.triggered.connect(self.moTatCaTick)
        menu.exec_(self.listviewaccount.viewport().mapToGlobal(position))
    
    def handle_result(self, row, status, all_ck_page):
        if status == "die":
            self.listviewaccount.setItem(row, 4, QtWidgets.QTableWidgetItem("Cookie Die"))
        else:
            self.listviewaccount.setItem(row, 3, QtWidgets.QTableWidgetItem(all_ck_page[0]["name"].encode().decode('unicode_escape')))
            self.listviewaccount.setItem(row, 4, QtWidgets.QTableWidgetItem("Get Page Thành Công"))
            for ck in all_ck_page[0]["all_cookie"]:
                if "i_user" in ck:
                    uid_page = ck.split('i_user=')[1].split(';')[0]
                else:
                    uid_page = ""
                
                row_position = self.listviewpage.rowCount()
                self.listviewpage.insertRow(row_position)
                self.listviewpage.setItem(row_position, 1, QtWidgets.QTableWidgetItem(uid_page)) 
                self.listviewpage.setItem(row_position, 2, QtWidgets.QTableWidgetItem(ck)) 
                self.listviewpage.setItem(row_position, 5, QtWidgets.QTableWidgetItem("Bắt Đầu"))
                checkbox = QtWidgets.QCheckBox()
                self.listviewpage.setCellWidget(row_position, 0, checkbox)
            self.toggle_all_checkboxes_page(QtCore.Qt.Checked)

    def xoaTatCa(self):
        self.listviewaccount.setRowCount(0)
    def xoaHang(self):
        selected_rows = sorted(set(index.row() for index in self.listviewaccount.selectedIndexes()))
        for row in reversed(selected_rows):
            self.listviewaccount.removeRow(row)
    def tatTatCaTick(self):
        self.toggle_all_checkboxes(QtCore.Qt.Unchecked)
    def moTatCaTick(self):
        self.toggle_all_checkboxes(QtCore.Qt.Checked)
    def themCookie(self):
        global check_file_cookie
        clipboard = QtWidgets.QApplication.clipboard()
        data = clipboard.text().split("\n")
        check_file_cookie = data
        for item in data:
            if item.strip():
                if "c_user" in item:
                    uid = item.split("c_user=")[1].split(";")[0]
                else:
                    uid = ""
                row_position = self.listviewaccount.rowCount()
                self.listviewaccount.insertRow(row_position)
                self.listviewaccount.setItem(row_position, 1, QtWidgets.QTableWidgetItem(uid))
                self.listviewaccount.setItem(row_position, 2, QtWidgets.QTableWidgetItem(item))
                self.listviewaccount.setItem(row_position, 4, QtWidgets.QTableWidgetItem("Sẵn Sàng"))

                # Thêm checkbox vào mỗi hàng mới
                checkbox = QtWidgets.QCheckBox()
                self.listviewaccount.setCellWidget(row_position, 0, checkbox)

        # Đánh dấu tất cả checkbox sau khi thêm cookie
        self.toggle_all_checkboxes(QtCore.Qt.Checked)
    def toggle_all_checkboxes(self, state):
        for row in range(self.listviewaccount.rowCount()):
            checkbox = self.listviewaccount.cellWidget(row, 0)  # Lấy checkbox từ cột 0
            if checkbox:
                checkbox.setChecked(state == QtCore.Qt.Checked)
    def toggle_all_checkboxes_page(self, state):
        for row in range(self.listviewpage.rowCount()):
            checkbox = self.listviewpage.cellWidget(row, 0)  # Lấy checkbox từ cột 0
            if checkbox:
                checkbox.setChecked(state == QtCore.Qt.Checked)
if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    MainWindow = QtWidgets.QMainWindow()
    ui = Ui_MainWindow()
    ui.setupUi(MainWindow)
    MainWindow.show()
    sys.exit(app.exec_())
