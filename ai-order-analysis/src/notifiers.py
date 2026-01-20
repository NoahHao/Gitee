"""
通知系统模块 - 企业微信和邮件通知
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from loguru import logger
import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime


class BaseNotifier(ABC):
    """通知器基类"""
    
    def __init__(self):
        self.enabled = False
    
    @abstractmethod
    def send(self, title: str, content: str) -> bool:
        """
        发送通知
        
        Args:
            title: 标题
            content: 内容
            
        Returns:
            是否发送成功
        """
        pass
    
    def format_message(self, title: str, content: str) -> str:
        """格式化消息"""
        return f"{title}\n\n{content}"


class WeComNotifier(BaseNotifier):
    """企业微信通知器"""
    
    def __init__(self, webhook_url: str, enabled: bool = False):
        super().__init__()
        self.webhook_url = webhook_url
        self.enabled = enabled and webhook_url
    
    def send(self, title: str, content: str) -> bool:
        """发送企业微信通知"""
        if not self.enabled:
            logger.debug("企业微信通知未启用")
            return False
        
        try:
            # 构造Markdown格式消息
            message = self._format_markdown(title, content)
            
            payload = {
                "msgtype": "markdown",
                "markdown": {
                    "content": message
                }
            }
            
            response = requests.post(
                self.webhook_url,
                json=payload,
                timeout=10
            )
            
            response.raise_for_status()
            result = response.json()
            
            if result.get('errcode') == 0:
                logger.info("企业微信通知发送成功")
                return True
            else:
                logger.error(f"企业微信通知发送失败: {result.get('errmsg')}")
                return False
                
        except Exception as e:
            logger.error(f"企业微信通知发送异常: {e}")
            return False
    
    def _format_markdown(self, title: str, content: str) -> str:
        """格式化为Markdown消息"""
        # 企业微信Markdown格式
        message = f"### {title}\n\n"
        
        # 处理内容中的换行
        lines = content.split('\n')
        for line in lines:
            if line.strip():
                message += f"{line}\n\n"
        
        # 添加时间戳
        message += f"\n> 发送时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        return message


class EmailNotifier(BaseNotifier):
    """邮件通知器"""
    
    def __init__(
        self, 
        smtp_host: str, 
        smtp_port: int, 
        sender: str, 
        password: str,
        receivers: List[str],
        enabled: bool = False
    ):
        super().__init__()
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.sender = sender
        self.password = password
        self.receivers = receivers
        
        # 检查是否启用
        self.enabled = enabled and all([
            smtp_host, sender, password, receivers
        ])
    
    def send(self, title: str, content: str) -> bool:
        """发送邮件通知"""
        if not self.enabled:
            logger.debug("邮件通知未启用")
            return False
        
        try:
            # 创建邮件
            msg = MIMEMultipart()
            msg['From'] = self.sender
            msg['To'] = ', '.join(self.receivers)
            msg['Subject'] = f"[AI订单分析] {title}"
            
            # 添加正文
            body = self._format_html(title, content)
            msg.attach(MIMEText(body, 'html', 'utf-8'))
            
            # 发送邮件
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender, self.password)
                server.send_message(msg)
            
            logger.info(f"邮件通知发送成功，收件人: {len(self.receivers)} 人")
            return True
            
        except Exception as e:
            logger.error(f"邮件通知发送异常: {e}")
            return False
    
    def _format_html(self, title: str, content: str) -> str:
        """格式化为HTML邮件"""
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{
                    font-family: 'Microsoft YaHei', Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                }}
                .container {{
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 20px;
                    border: 1px solid #ddd;
                    border-radius: 5px;
                }}
                .header {{
                    background-color: #4CAF50;
                    color: white;
                    padding: 20px;
                    text-align: center;
                    border-radius: 5px 5px 0 0;
                }}
                .content {{
                    padding: 20px;
                }}
                .footer {{
                    text-align: center;
                    color: #999;
                    font-size: 12px;
                    padding: 10px;
                }}
                pre {{
                    background-color: #f5f5f5;
                    padding: 10px;
                    border-radius: 3px;
                    overflow-x: auto;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h2>{title}</h2>
                </div>
                <div class="content">
                    {self._content_to_html(content)}
                </div>
                <div class="footer">
                    <p>发送时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    <p>AI订单分析系统自动发送，请勿回复</p>
                </div>
            </div>
        </body>
        </html>
        """
        return html
    
    def _content_to_html(self, content: str) -> str:
        """将内容转换为HTML"""
        # 简单的文本转HTML
        lines = content.split('\n')
        html_lines = []
        
        in_pre = False
        for line in lines:
            if line.strip().startswith('```'):
                in_pre = not in_pre
                if not in_pre:
                    html_lines.append('</pre>')
                continue
            
            if in_pre:
                if not html_lines[-1].startswith('<pre>'):
                    html_lines.append('<pre>')
                html_lines.append(line)
            else:
                if line.strip():
                    html_lines.append(f'<p>{line}</p>')
        
        if in_pre:
            html_lines.append('</pre>')
        
        return '\n'.join(html_lines)


class NotificationRouter:
    """通知路由器 - 统一管理所有通知渠道"""
    
    def __init__(self):
        self.notifiers = {}
    
    def register_notifier(self, name: str, notifier: BaseNotifier):
        """
        注册通知器
        
        Args:
            name: 通知器名称
            notifier: 通知器实例
        """
        self.notifiers[name] = notifier
        logger.info(f"注册通知器: {name}, 启用: {notifier.enabled}")
    
    def send(self, title: str, content: str, channels: Optional[List[str]] = None) -> Dict[str, bool]:
        """
        发送通知到指定渠道
        
        Args:
            title: 通知标题
            content: 通知内容
            channels: 通知渠道列表，None表示发送到所有渠道
            
        Returns:
            各渠道发送结果
        """
        results = {}
        
        # 确定目标渠道
        target_channels = channels if channels else list(self.notifiers.keys())
        
        for channel_name in target_channels:
            if channel_name not in self.notifiers:
                logger.warning(f"未注册的通知渠道: {channel_name}")
                results[channel_name] = False
                continue
            
            notifier = self.notifiers[channel_name]
            results[channel_name] = notifier.send(title, content)
        
        return results
    
    def send_analysis_report(self, analysis_data: Dict[str, Any], channels: Optional[List[str]] = None) -> Dict[str, bool]:
        """
        发送分析报告通知
        
        Args:
            analysis_data: 分析数据
            channels: 通知渠道列表
            
        Returns:
            发送结果
        """
        # 根据分析类型生成标题和内容
        if 'vendor_name' in analysis_data:
            title = f"厂商画像分析报告: {analysis_data['vendor_name']}"
            content = self._format_vendor_portrait(analysis_data)
        elif 'industry' in analysis_data:
            title = f"行业竞争分析报告: {analysis_data['industry']}"
            content = self._format_industry_competition(analysis_data)
        elif 'monthly_trends' in analysis_data:
            title = "市场趋势分析报告"
            content = self._format_market_trends(analysis_data)
        else:
            title = "分析报告"
            content = "分析数据格式未知"
        
        return self.send(title, content, channels)
    
    def _format_vendor_portrait(self, data: Dict[str, Any]) -> str:
        """格式化厂商画像"""
        content = f"""
## 厂商：{data.get('vendor_name', '未知')}

**分析周期**：最近 {data.get('period_days', 0)} 天
**分析时间**：{data.get('analysis_date', '')}

### 基础指标
- 中标订单数：{data.get('order_count', 0)}
- 中标总金额：¥{data.get('total_amount', 0):.2f} 万元
- 平均订单金额：¥{data.get('avg_amount', 0):.2f} 万元

### 行业分布
"""
        for ind in data.get('industry_distribution', [])[:5]:
            content += f"- {ind['industry']}: {ind['count']} 单 ({ind['percentage']:.1f}%)\n"
        
        content += "\n### 地域分布\n"
        for reg in data.get('regional_distribution', [])[:5]:
            content += f"- {reg['region']}: {reg['count']} 单 ({reg['percentage']:.1f}%)\n"
        
        return content
    
    def _format_industry_competition(self, data: Dict[str, Any]) -> str:
        """格式化行业竞争分析"""
        content = f"""
## 行业：{data.get('industry', '未知')}

**分析周期**：最近 {data.get('period_days', 0)} 天
**市场规模**：¥{data.get('total_market_amount', 0):.2f} 万元
**竞争强度**：{data.get('competition_level', '未知')}

### 市场集中度（HHI指数）
{data.get('hhi_index', 0):.1f}

### 厂商排名（TOP10）
"""
        for idx, vendor in enumerate(data.get('vendor_ranking', []), 1):
            content += f"""
{idx}. **{vendor['name']}**
   - 中标金额：¥{vendor['total_amount']:.2f} 万元
   - 订单数量：{vendor['order_count']}
   - 市场份额：{vendor['market_share']:.1f}%
"""
        return content
    
    def _format_market_trends(self, data: Dict[str, Any]) -> str:
        """格式化市场趋势"""
        content = f"""
## 市场趋势分析

**分析周期**：最近 {data.get('period_days', 0)} 天
**增长率**：{data.get('amount_growth_rate', 0):.1f}%

### 月度趋势
"""
        for trend in data.get('monthly_trends', []):
            content += f"""
**{trend['month']}**
- 订单数量：{trend['order_count']}
- 交易金额：¥{trend['total_amount']:.2f} 万元
"""
        return content


def create_notification_router() -> NotificationRouter:
    """
    创建通知路由器（从配置加载）
    
    Returns:
        NotificationRouter实例
    """
    from src.config import (
        WECHAT_WEBHOOK_URL, WECHAT_ENABLED,
        EMAIL_CONFIG, EMAIL_ENABLED
    )
    
    router = NotificationRouter()
    
    # 注册企业微信通知器
    wecom_notifier = WeComNotifier(WECHAT_WEBHOOK_URL, WECHAT_ENABLED)
    router.register_notifier('wechat', wecom_notifier)
    
    # 注册邮件通知器
    email_notifier = EmailNotifier(
        smtp_host=EMAIL_CONFIG['host'],
        smtp_port=EMAIL_CONFIG['port'],
        sender=EMAIL_CONFIG['sender'],
        password=EMAIL_CONFIG['password'],
        receivers=EMAIL_CONFIG['receivers'],
        enabled=EMAIL_ENABLED
    )
    router.register_notifier('email', email_notifier)
    
    return router
