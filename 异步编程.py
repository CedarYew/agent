# 安装：pip install aiohttp
import aiohttp
import asyncio


async def fetch_url(url):
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return await response.text()


async def main():
    # 并发执行两个任务，拿到结果
    html1, html2 = await asyncio.gather(
        fetch_url("https://www.baidu.com"),
        fetch_url("https://www.baidu.com")
    )

    # 打印对比结果
    print("equal" if html1 == html2 else "not equal")


# 运行
asyncio.run(main())