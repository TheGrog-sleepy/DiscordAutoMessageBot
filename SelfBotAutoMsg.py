import json
import asyncio
import aiohttp
import random

class ChannelTask:
    def __init__(self, token, channel_id, message, interval_min, interval_max, delay_before_first_send=0):
        self.token = token
        self.channel_id = channel_id
        self.message = message
        self.interval_min = interval_min * 60     # seconds
        self.interval_max = interval_max * 60     # seconds
        self.delay_before_first_send = delay_before_first_send
        self.base_url = "https://discord.com/api/v10"
        self.headers = {
            "Authorization": self.token,
            "Content-Type": "application/json"
        }

    async def send_message(self):
        url = f"{self.base_url}/channels/{self.channel_id}/messages"
        data = {"content": self.message}

        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=data, headers=self.headers) as resp:
                if resp.status in (200, 201):
                    print(f"[Channel {self.channel_id}] Message sent successfully")
                else:
                    text = await resp.text()
                    print(f"[Channel {self.channel_id}] Failed to send message: {resp.status} {text}")

    async def run(self):
        if self.delay_before_first_send > 0:
            print(f"[Channel {self.channel_id}] Waiting {self.delay_before_first_send} seconds before first send")
            await asyncio.sleep(self.delay_before_first_send)

        while True:
            await self.send_message()
            interval = random.uniform(self.interval_min, self.interval_max)
            print(f"[Channel {self.channel_id}] Sleeping for {interval/60:.2f} minutes before next send")
            await asyncio.sleep(interval)


async def main():
    with open("config.json") as f:
        config = json.load(f)

    token = config["token"]
    channels_config = config["channels"]

    if len(channels_config) != 5:
        print(f"Warning: Expected 5 channel slots but found {len(channels_config)}.")

    tasks = []
    for ch_conf in channels_config:
        channel_id = ch_conf["id"]
        message = ch_conf.get("message", "Hello! (default message)")
        interval_min = ch_conf.get("interval_min_minutes", 15)
        interval_max = ch_conf.get("interval_max_minutes", 16)
        delay_first = ch_conf.get("delay_before_first_send_seconds", 0)

        task = ChannelTask(token, channel_id, message, interval_min, interval_max, delay_first)
        tasks.append(asyncio.create_task(task.run()))

    print(f"Started message sending tasks for {len(tasks)} channels.")
    await asyncio.gather(*tasks)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Stopped by user")