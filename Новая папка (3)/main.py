import asyncio
import os
import aiohttp
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message

# Загружаем переменные окружения
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Функция для запроса погоды
async def get_weather(city: str) -> str:
    url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": WEATHER_API_KEY,
        "units": "metric",  # Температура в Цельсиях
        "lang": "ru"        # Описание на русском
    }
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(url, params=params, timeout=10) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    temp = data['main']['temp']
                    feels_like = data['main']['feels_like']
                    description = data['weather'][0]['description'].capitalize()
                    humidity = data['main']['humidity']
                    wind_speed = data['wind']['speed']
                    
                    # Форматируем красивый ответ
                    return (
                        f"🌍 Город: {data['name']}\n"
                        f"🌡 Температура: {temp:.0f}°C (ощущается как {feels_like:.0f}°C)\n"
                        f"☁️ Погода: {description}\n"
                        f"💧 Влажность: {humidity}%\n"
                        f"💨 Ветер: {wind_speed} м/с"
                    )
                elif response.status == 404:
                    return "❌ Город не найден. Проверьте название."
                else:
                    return "⚠️ Ошибка сервиса погоды. Попробуйте позже."
        except asyncio.TimeoutError:
            return "⏳ Сервер погоды не отвечает. Попробуйте позже."

# Обработчик команды /start
@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Я бот погоды. 🌤\n"
        "Напиши команду `/weather <город>`, чтобы узнать погоду.\n"
        "Пример: `/weather Москва`"
    )

# Обработчик команды /weather
@dp.message(Command("weather"))
async def cmd_weather(message: Message):
    # Извлекаем аргументы после команды
    args = message.text.split(maxsplit=1)
    
    if len(args) < 2:
        await message.answer("Пожалуйста, укажи город. Пример: `/weather Москва`")
        return
    
    city = args[1].strip()
    await message.answer(f"🔍 Ищу погоду в городе {city}...")
    
    weather_info = await get_weather(city)
    await message.answer(weather_info)

# Запуск бота
async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())