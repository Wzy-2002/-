# 导入数据请求模块
import requests
# 导入数据解析模块
import parsel
# 导入执行js代码模块
import execjs
# 导入csv模块
import csv
# 导入时间模块
import time
import random


# 创建文件对象
with open('wenzhou_weather_2024.csv', mode='w', encoding='utf-8-sig', newline='') as f:
    # 字典写入方法
    csv_writer = csv.DictWriter(f, fieldnames=[
        '日期',
        '星期',
        '最高温度',
        '最低温度',
        '天气',
        '风向',
        '风级',

    ])
    # 写入表头
    csv_writer.writeheader()

    """发送请求: 抓包分析找到数据位置, 相关代码都是根据浏览器进行"""
    # 模拟浏览器
    headers = {
        'cookie': 'Hm_lvt_5326a74bb3e3143580750a123a85e7a1=1750000000; HMACCOUNT=BF1234567890ABCD; Hm_lvt_7c50c7060f1f743bccf8c150a646e90a=1750000000; Hm_lvt_ab6a683aa97a52202eab5b3a9042a8d2=1750000000; Hm_lvt_30606b57e40fddacb2c26d2b789efbcb=1750000000;',
        # user-agent 用户代理, 表示浏览器/设备基本身份信息
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }

    # 创建执行JS的环境
    ctx = execjs.compile(open('天气.js', encoding='utf-8').read())

    # 循环爬取2024年1-12月的数据
    for month in range(1, 13):
        # 格式化月份为MM格式
        month_str = str(month).zfill(2)
        year_month = f"2024{month_str}"
        print(f"正在爬取温州{year_month}的天气数据...")

        # 更新referer
        headers['referer'] = f'https://lishi.tianqi.com/wenzhou/{year_month}.html'

        # 请求网址
        url = f'https://lishi.tianqi.com/wenzhou/{year_month}.html'

        try:
            # 发送请求
            response = requests.get(url=url, headers=headers)
            response.raise_for_status()  # 检查请求是否成功

            """获取数据"""
            # 获取响应的文本数据 -> 网页源代码(字符串)
            html = response.text

            """解析数据"""
            # 把获取到html字符串数据, 转成可解析对象
            selector = parsel.Selector(html)
            # 第一次提取: 提取所有天气所在li标签
            lis = selector.css('.inleft .tian_three .thrui li')

            # for循环遍历, 提取列表里面的元素
            for li in lis:
                """提取具体每天信息内容"""
                date = li.css('.th200::text').get().split(' ')
                if not date or len(date) < 2:
                    continue

                date_info = date[0]  # 日期
                date_1 = date[1]  # 星期
                info = li.css('.th140::text').getall()

                if len(info) < 4:
                    continue

                dit = {
                    '日期': date_info,
                    '星期': date_1,
                    '最高温度': info[0].replace('℃', ''),
                    '最低温度': info[1].replace('℃', ''),
                    '天气': info[2],
                    '风向': info[3].split(' ')[0],
                    '风级': info[3].split(' ')[-1] if len(info[3].split(' ')) > 1 else '',

                }
                # 写入数据
                csv_writer.writerow(dit)
                print(dit)

            """python执行js代码"""
            # 获取加密参数
            crypte = ctx.call('GetSign', int(year_month), 'wenzhou')
            # 请求网址: 整个月份数据链接地址
            link = f'https://lishi.tianqi.com/monthdata/wenzhou/{year_month}'
            # 请求参数
            data = {'crypte': crypte}

            # 添加随机延迟，避免请求过快
            time.sleep(random.uniform(1, 3))

            # 发送请求
            link_response = requests.post(url=link, headers=headers, data=data)
            link_response.raise_for_status()  # 检查请求是否成功

            """获取数据"""
            # 获取响应的json数据
            json_data = link_response.json()

            # for循环遍历, 提取列表里面的元素
            for index in json_data:
                # 检查日期是否属于当前月份
                if not index['date_str'].startswith(f"2024-{month_str}"):
                    continue

                dit = {
                    '日期': index['date_str'],
                    '星期': index['week'],
                    '最高温度': str(index['htemp']).replace('℃', ''),
                    '最低温度': str(index['ltemp']).replace('℃', ''),
                    '天气': index['weather'],
                    '风向': index['WD'],
                    '风级': index['WS'],

                }
                # 写入数据
                csv_writer.writerow(dit)
                print(dit)

            print(f"温州{year_month}月数据爬取完成!")
            print("-" * 50)

            # 添加随机延迟，避免请求过快
            time.sleep(random.uniform(2, 5))

        except Exception as e:
            print(f"爬取{year_month}月数据时出错: {e}")
            # 出错时等待更长时间再重试
            time.sleep(10)
            continue

print("温州2024年全年天气数据爬取完成！数据保存到 wenzhou_weather_2024.csv")