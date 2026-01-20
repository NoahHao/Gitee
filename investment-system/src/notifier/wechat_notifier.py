import requests
from typing import Dict, Any, Optional


class WeChatNotifier:
    """微信通知器 - 使用Server酱推送"""

    def __init__(self, sendkey: str):
        """
        初始化微信通知器

        Args:
            sendkey: Server酱的SendKey
        """
        self.sendkey = sendkey
        self.api_url = "https://sctapi.ftqq.com/{}.send".format(sendkey)

    def send_message(self, title: str, content: str) -> bool:
        """
        发送微信消息

        Args:
            title: 消息标题
            content: 消息内容

        Returns:
            是否发送成功
        """
        if not self.sendkey:
            print("警告: 未配置Server酱SendKey，无法发送微信通知")
            return False

        try:
            payload = {
                'title': title,
                'desp': content
            }

            response = requests.post(self.api_url, data=payload, timeout=10)
            result = response.json()

            if result.get('code') == 0:
                print("微信通知发送成功")
                return True
            else:
                print(f"微信通知发送失败: {result.get('message', '未知错误')}")
                return False

        except Exception as e:
            print(f"发送微信通知时出错: {e}")
            return False

    def send_investment_signal(self, decision: Dict[str, Any], date: Optional[str] = None) -> bool:
        """
        发送投资决策信号

        Args:
            decision: 决策结果字典
            date: 日期字符串（可选，格式：YYYY-MM-DD）

        Returns:
            是否发送成功
        """
        title = f"投资决策: {decision['recommendation']}"

        content = self._format_decision_message(decision, date)

        return self.send_message(title, content)

    def _format_decision_message(self, decision: Dict[str, Any], date: Optional[str] = None) -> str:
        """
        格式化决策消息

        Args:
            decision: 决策结果字典
            date: 日期字符串（可选）

        Returns:
            格式化后的消息内容
        """
        # 提取日期（从timestamp或参数中）
        if date is None and 'timestamp' in decision:
            # 从timestamp中提取日期
            timestamp = decision['timestamp']
            if ' ' in timestamp:
                date = timestamp.split(' ')[0]
            else:
                date = timestamp

        message_lines = [
            f"## 投资决策报告",
            f"",
            f"**日期**: {date}",
            f"**时间**: {decision.get('timestamp', 'N/A')}",
            f"**当前HIBOR**: {decision['current_value']:.4f}%",
            f"{decision['ma_window']}日均线**: {decision['ma_value']:.4f}%",
            f"",
            f"**信号**: {decision['signal'].upper()}",
            f"**结论**: {decision['conclusion']}",
            f"**建议**: {decision['recommendation']}",
            f"",
            f"---",
            f"系统自动生成，仅供参考"
        ]

        return "\n".join(message_lines)

    def send_alert(self, alert_type: str, message: str) -> bool:
        """
        发送警告消息

        Args:
            alert_type: 警告类型
            message: 警告消息

        Returns:
            是否发送成功
        """
        title = f"[警告] {alert_type}"
        return self.send_message(title, message)

    def test_connection(self) -> bool:
        """
        测试连接

        Returns:
            连接是否成功
        """
        return self.send_message(
            title="投资决策系统测试",
            content="系统连接正常，准备就绪！"
        )
