import requests

# 请在这里粘贴你的完整API Key
API_KEY = "sk-61f49de2c8ca48f7915311b4bcb0e932"  # 确保完整复制，没有多余空格

def test_api():
    url = "https://api.deepseek.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": "你好"}]
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=10)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            print("✅ API Key有效！")
            print(response.json()["choices"][0]["message"]["content"])
        elif response.status_code == 401:
            print("❌ API Key无效，请检查是否正确复制")
        elif response.status_code == 402:
            print("❌ 账户余额不足，请充值")
        else:
            print(f"错误: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"连接失败: {e}")

if __name__ == "__main__":
    test_api()