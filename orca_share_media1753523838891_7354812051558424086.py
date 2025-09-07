import requests, re

link = input("Nhập Link: ")
headers = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-language': 'vi',
    'cache-control': 'max-age=0',
    'dpr': '1.25',
    'priority': 'u=0, i',
    'sec-ch-prefers-color-scheme': 'dark',
    'sec-ch-ua': '"Chromium";v="134", "Not:A-Brand";v="24", "Google Chrome";v="134"',
    'sec-ch-ua-full-version-list': '"Chromium";v="134.0.6998.167", "Not:A-Brand";v="24.0.0.0", "Google Chrome";v="134.0.6998.167"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-model': '""',
    'sec-ch-ua-platform': '"Windows"',
    'sec-ch-ua-platform-version': '"17.0.0"',
    'sec-fetch-dest': 'document',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-site': 'same-origin',
    'sec-fetch-user': '?1',
    'upgrade-insecure-requests': '1',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36',
    'viewport-width': '834',
    'cookie': 'datr=NW3lZxhGxhROGnDno8gKYM7z; sb=NW3lZ2GMdACfI-aziRhHsgER; wd=834x756; dpr=1.25',
}

response = requests.get(link, headers=headers).text
user_gr = link.split("groups/")[1].split("/")[0]
id_dau = response.split(r'"wwwURL":"https:\/\/www.facebook.com\/groups\/'+user_gr+r'\/permalink\/')[1].split(r'\/",')[0]
end_cusor = response.split('"data":{"page_info":{"end_cursor":"')[1].split('"')[0]
lsd = response.split('["LSD",[],{"token":"')[1].split('"')[0]
jazoest = response.split('&jazoest=')[1].split('"')[0]
print("https://www.facebook.com/groups/"+user_gr+"/permalink/"+id_dau)
headers = {
    'accept': '*/*',
    'accept-language': 'vi',
    'content-type': 'application/x-www-form-urlencoded',
    'origin': 'https://www.facebook.com',
    'priority': 'u=1, i',
    'referer': 'https://www.facebook.com/groups/HocSinhHN',
    'sec-ch-prefers-color-scheme': 'dark',
    'sec-ch-ua': '"Chromium";v="134", "Not:A-Brand";v="24", "Google Chrome";v="134"',
    'sec-ch-ua-full-version-list': '"Chromium";v="134.0.6998.167", "Not:A-Brand";v="24.0.0.0", "Google Chrome";v="134.0.6998.167"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-model': '""',
    'sec-ch-ua-platform': '"Windows"',
    'sec-ch-ua-platform-version': '"17.0.0"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-origin',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36',
    'x-asbd-id': '359341',
    'x-fb-friendly-name': 'GroupsCometFeedRegularStoriesPaginationQuery',
    'x-fb-lsd': lsd,
    'cookie': 'datr=NW3lZxhGxhROGnDno8gKYM7z; sb=NW3lZ2GMdACfI-aziRhHsgER; wd=834x756; dpr=1.25',
}
for _ in range(3):
    data = {
        'av': '0',
        '__aaid': '0',
        '__user': '0',
        '__a': '1',
        '__req': 'b',
        '__hs': '20174.HYP:comet_loggedout_pkg.2.1...0',
        'dpr': '1',
        '__ccg': 'EXCELLENT',
        '__rev': '1021314078',
        '__s': 'z8lng5:sgytz0:dyfoi0',
        '__hsi': '7486511307644975700',
        '__dyn': '7xeUmwlEnwn8yEqxemh0no6u5U4e1Nxt3odEc8co2qwJyE24wJwpUe8hw2nVE4W0qa321Rw8G11wBz83WwgEcEhwGwQw9m1YwBgao6C0Mo2swlo5qfK0zEkxe2GewbS2SU4i5oe85nxmu3W0Gpo8o1o8bUGdwda3e0Lo4q58jwTwNwLwFg2Xwkoqwqo4eE7W1iBx66awIxW1fy8bUaU2wwgo623C',
        '__csr': 'g9488_NsT5NRiQydsOinZqORHux7Q-OkBptay6KDJb_Qh7dIyrWChaWGOeaJoF9anAJBxG8J1aiueAKFeWHCJqF38HVQqRGrAAKSV8kyCXl114GEG7J7hFAEWiEC7rUN2u5XWCBxS4oe8LwiKfzq_-2a0XE1k82CwHw7NwfN03FE6lbJe6EO8Cjg2aw2Y808hodo98K027O19HwqUKdie12g1dE3jwc60Mo0Aa0Ko14qw2sGg4C1qwbS0e0xC1ayo1B2CyAdIU03i-yA0Moiwj8984-1tFG7E0Su2a09Pw2jo0WNDyHwbO0L8rUC08f4aamo81O8u4823w4-wJw5LwbO0-U3VwMxy1Axq0F9e5EcUK2a322V3F88GAqxm1AybAAotQEKtAyP2ovBG6kq8YOCCw8i2-PwXw44O28sFoddwsb4mUdE7K4UGcyV8ynotc16Nwx22pt1sw2dwqE8E6m7Ufd04uzEy1kwSzo5Sl0lHwqE3ye3zwmz0Xa4oc42mdzjU1aU27w89oW2W1VwcS0Go2Nwnoa6u0O61lBCc0No2ec0iC0wwATB280rBxu2am784904ewnE0kPw4iw23aweW5Uoxi0pm22agS9wTw5swWwePw4fwgo2PK0wUyUzgqj4jxu1Ixt1ij81Agkwai0iuayEbQ1ipUF3oC2B1AE2Ny813Q0iC1ex20i25U7jg4Z2oqo3fw6OOJzEpxp0PhOhglwiIwswoU1c98C3m5p85S3Mwswpotg4Fw6ca0ZawDiryBMG3m0Zo6C0Wo1wo6e',
        '__comet_req': '15',
        'lsd': lsd,
        'jazoest': jazoest,
        '__spin_r': '1021314078',
        '__spin_b': 'trunk',
        '__spin_t': '1743089246',
        'qpl_active_flow_ids': '431626709',
        'fb_api_caller_class': 'RelayModern',
        'fb_api_req_friendly_name': 'GroupsCometFeedRegularStoriesPaginationQuery',
        'variables': '{"count":3,"cursor":"'+end_cusor+'","feedLocation":"GROUP","feedType":"DISCUSSION","feedbackSource":0,"focusCommentID":null,"privacySelectorRenderLocation":"COMET_STREAM","renderLocation":"group","scale":1,"sortingSetting":"CHRONOLOGICAL","stream_initial_count":1,"useDefaultActor":false,"id":"326507177995150","__relay_internal__pv__GHLShouldChangeAdIdFieldNamerelayprovider":false,"__relay_internal__pv__GHLShouldChangeSponsoredDataFieldNamerelayprovider":false,"__relay_internal__pv__IsWorkUserrelayprovider":false,"__relay_internal__pv__FBReels_deprecate_short_form_video_context_gkrelayprovider":false,"__relay_internal__pv__CometFeedStoryDynamicResolutionPhotoAttachmentRenderer_experimentWidthrelayprovider":500,"__relay_internal__pv__CometImmersivePhotoCanUserDisable3DMotionrelayprovider":false,"__relay_internal__pv__WorkCometIsEmployeeGKProviderrelayprovider":false,"__relay_internal__pv__IsMergQAPollsrelayprovider":false,"__relay_internal__pv__FBReelsMediaFooter_comet_enable_reels_ads_gkrelayprovider":false,"__relay_internal__pv__CometUFIReactionsEnableShortNamerelayprovider":false,"__relay_internal__pv__CometUFIShareActionMigrationrelayprovider":true,"__relay_internal__pv__CometIsReplyPagerDisabledrelayprovider":false,"__relay_internal__pv__StoriesArmadilloReplyEnabledrelayprovider":false,"__relay_internal__pv__CometFeedPYMKHScrollInitialPaginationCountrelayprovider":20,"__relay_internal__pv__FBReelsIFUTileContent_reelsIFUPlayOnHoverrelayprovider":false,"__relay_internal__pv__EventCometCardImage_prefetchEventImagerelayprovider":false}',
        'server_timestamps': 'true',
        'doc_id': '9443421362419272',
    }

    html_content = requests.post('https://www.facebook.com/api/graphql/', headers=headers, data=data).text

    pattern = r'"PUBLISHED","url":"https:\\/\\/www\.facebook\.com\\/groups\\/'+user_gr+r'\\/posts\\/(?P<uid>\d+)\\/'

    uids = re.findall(pattern, html_content)
    end_cusor = html_content.split('"end_cursor":"')[1].split('"')[0]
    for uid in uids:
        print("https://www.facebook.com/groups/"+user_gr+"/permalink/"+uid)