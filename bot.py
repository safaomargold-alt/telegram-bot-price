import requests
import time
import datetime
import os

# Configuration - وەرگرتن لە ڕێکەختەکانی سێرڤەر
BOT_TOKEN = os.environ.get('BOT_TOKEN', "8379527875:AAHCaX_wNeb8FDpGXgR-GnALh53IOQY4iMs")
CHANNEL_ID = os.environ.get('CHANNEL_ID', "-1003323021767")

def is_market_open():
    """پشکنینی ئەوەی کە بازاڕی فۆرێکس کراوە یان نا بە پێی کاتی عێراق (UTC+3)"""
    now = datetime.datetime.utcnow() + datetime.timedelta(hours=3)  # کاتی عێراق UTC+3
    current_time = now.time()
    current_day = now.weekday()  # 0=Monday, 6=Sunday
    
    # کاتی بازاڕی فۆرێکس بە پێی کاتی عێراق (UTC+3)
    market_open = datetime.time(1, 0)   # 01:00 کاتی عێراق (یەکشەممە - 22:00 UTC)
    market_close = datetime.time(0, 0)  # 00:00 کاتی عێراق (هەینیە - 21:00 UTC)
    
    # پشووی هەینیە (شەوی هەینی بۆ یەکشەممە)
    if current_day == 4 and current_time >= market_close:  # هەینیە دوای 00:00
        return False
    elif current_day == 5:  # شەممە
        return False
    elif current_day == 6 and current_time < market_open:  # یەکشەممە پێش 01:00
        return False
    
    # پشووی ڕۆژانە لە کاتژمێر 1:00 تا 2:00 شەوان
    daily_break_start = datetime.time(1, 0)   # 01:00
    daily_break_end = datetime.time(2, 0)     # 02:00
    
    if daily_break_start <= current_time < daily_break_end:
        return False
    
    return True

def format_kilo_price(price):
    try:
        price_int = int(round(price))
        price_str = str(price_int)
        
        if len(price_str) > 2:
            formatted = price_str[:-2] + "," + price_str[-2:]
        else:
            formatted = "0," + price_str.zfill(2)
            
        return formatted
    except Exception as e:
        print(f"Error formatting: {e}")
        return str(int(round(price)))

def get_real_gold_price():
    try:
        print("Connecting to api.gold-api.com/price/XAU...")
        
        url = "https://api.gold-api.com/price/XAU"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json"
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        
        print(f"Response code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Gold data: {data}")
            
            if isinstance(data, dict):
                if 'price' in data:
                    gold_price_ounce = float(data['price'])
                elif 'bid' in data:
                    gold_price_ounce = float(data['bid'])
                elif 'ask' in data:
                    gold_price_ounce = float(data['ask'])
                elif 'last' in data:
                    gold_price_ounce = float(data['last'])
                else:
                    print(f"All gold keys: {list(data.keys())}")
                    return None, None
                
                gold_price_kilo = (gold_price_ounce / 31.1) * 1000
                print(f"Gold price: ${gold_price_ounce:.2f}")
                return gold_price_ounce, gold_price_kilo
            else:
                print("Unknown gold data format")
                return None, None
        else:
            print(f"Gold API error: {response.status_code}")
            return None, None
            
    except Exception as e:
        print(f"Gold connection error: {e}")
        return None, None

def get_silver_price():
    try:
        print("Connecting to api.gold-api.com/price/XAG...")
        
        url = "https://api.gold-api.com/price/XAG"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json"
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        
        print(f"Silver response code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Silver data: {data}")
            
            if isinstance(data, dict):
                silver_price_ounce = float(data['price'])
                elif 'bid' in data:
                    silver_price_ounce = float(data['bid'])
                elif 'ask' in data:
                    silver_price_ounce = float(data['ask'])
                elif 'last' in data:
                    silver_price_ounce = float(data['last'])
                else:
                    print(f"All silver keys: {list(data.keys())}")
                    return None, None
                
                silver_price_kilo = (silver_price_ounce / 31.1) * 1000
                print(f"Silver price: ${silver_price_ounce:.2f}")
                return silver_price_ounce, silver_price_kilo
            else:
                print("Unknown silver data format")
                return None, None
        else:
            print(f"Silver API error: {response.status_code}")
            return None, None
            
    except Exception as e:
        print(f"Silver connection error: {e}")
        return None, None

def get_fallback_prices():
    try:
        import random
        current_gold_price = 2185.50
        gold_variation = random.uniform(-10, 10)
        gold_price_ounce = current_gold_price + gold_variation
        gold_price_kilo = (gold_price_ounce / 31.1) * 1000
        
        current_silver_price = 25.80
        silver_variation = random.uniform(-0.5, 0.5)
        silver_price_ounce = current_silver_price + silver_variation
        silver_price_kilo = (silver_price_ounce / 31.1) * 1000
        
        print(f"Fallback prices - Gold: ${gold_price_ounce:.2f}, Silver: ${silver_price_ounce:.2f}")
        return gold_price_ounce, gold_price_kilo, silver_price_ounce, silver_price_kilo
    except:
        return 2185.50, 70250.00, 25.80, 829.50

def send_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {
        "chat_id": CHANNEL_ID,
        "text": text,
        "parse_mode": "HTML"
    }
    
    try:
        response = requests.post(url, data=data, timeout=10)
        return response.status_code == 200
    except Exception as e:
        print(f"Telegram error: {e}")
        return False

# Start
print("=" * 60)
print("Gold & Silver Price Bot")
print("=" * 60)
print("Updates: Every 10 seconds (When market is open)")
print("Source: api.gold-api.com")
print("Timezone: Iraq Time (UTC+3)")
print("Daily break: 1:00 AM - 2:00 AM Iraq Time")
print("To stop: Ctrl + C")
print("=" * 60)

counter = 1
while True:
    try:
        # پشکنینی ئەوەی کە بازاڕ کراوە یان نا بە پێی کاتی عێراق
        if not is_market_open():
            iraq_time = (datetime.datetime.utcnow() + datetime.timedelta(hours=3)).strftime('%H:%M:%S Iraq Time')
            print(f"⏸️ Market closed - Waiting 60 seconds... ({iraq_time})")
            time.sleep(60)
            continue
        
        gold_price_ounce, gold_price_kilo = get_real_gold_price()
        silver_price_ounce, silver_price_kilo = get_silver_price()
        
        if gold_price_ounce is None or silver_price_ounce is None:
            print("Using fallback prices...")
            gold_price_ounce, gold_price_kilo, silver_price_ounce, silver_price_kilo = get_fallback_prices()
        
        formatted_gold_kilo = format_kilo_price(gold_price_kilo)
        formatted_silver_kilo = format_kilo_price(silver_price_kilo)
        
        # کاتی عێراق بەکاربهێنە لە نامەکەدا
        iraq_time = (datetime.datetime.utcnow() + datetime.timedelta(hours=3)).strftime('%H:%M:%S  %d-%m-%Y')
        
        message = f"""<b>Gold</b>

<b>{gold_price_ounce:.2f} $  1 OZ</b>
<b>{formatted_gold_kilo} $  1 KG</b>

─────────────

<b>Silver</b>

<b>{silver_price_ounce:.2f} $  1 OZ</b>
<b>{formatted_silver_kilo} $  1 KG</b>

<b>SAFA JEWELLERY</b>
<b>{iraq_time}</b>"""
        success = send_message(message)
        if success:
            print(f"#{counter} - Sent | Gold: ${gold_price_ounce:.2f} | Silver: ${silver_price_ounce:.2f}")
        else:
            print(f"#{counter} - Failed to send")
        
        counter += 1
        
        print("Waiting 10 seconds...
              ")
        for i in range(10, 0, -1):
            print(f"\r{i} seconds...", end="", flush=True)
            time.sleep(1)
        print("\r" + " " * 20, end="\r")
        
    except KeyboardInterrupt:
        print("\nBot stopped")
        break
    except Exception as e:
        print(f"Error: {e}")
        time.sleep(10)
                if 'price' in data:
