"""
数据收集器基类
"""
import time
import random
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import requests
from bs4 import BeautifulSoup
from loguru import logger
from src.config import USER_AGENT, REQUEST_DELAY, MAX_RETRIES


class BaseCollector(ABC):
    """数据收集器基类"""
    
    def __init__(self, source_name: str):
        self.source_name = source_name
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': USER_AGENT,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        })
    
    @abstractmethod
    def fetch_orders(self, keywords: List[str], days: int = 7) -> List[Dict[str, Any]]:
        """
        获取订单数据
        
        Args:
            keywords: 搜索关键词列表
            days: 获取最近多少天的数据
            
        Returns:
            订单数据列表
        """
        pass
    
    def _make_request(self, url: str, params: Optional[Dict] = None) -> Optional[requests.Response]:
        """
        发送HTTP请求（带重试机制）
        
        Args:
            url: 请求URL
            params: 请求参数
            
        Returns:
            响应对象，失败返回None
        """
        for attempt in range(MAX_RETRIES):
            try:
                # 随机延迟，避免被反爬
                if attempt > 0:
                    delay = random.uniform(REQUEST_DELAY, REQUEST_DELAY * 2)
                    time.sleep(delay)
                else:
                    time.sleep(REQUEST_DELAY)
                
                response = self.session.get(url, params=params, timeout=30)
                response.raise_for_status()
                return response
                
            except requests.exceptions.RequestException as e:
                logger.warning(f"请求失败（尝试 {attempt + 1}/{MAX_RETRIES}）: {url}, 错误: {e}")
                if attempt == MAX_RETRIES - 1:
                    logger.error(f"请求最终失败: {url}")
                    return None
        
        return None
    
    def _parse_html(self, html_content: str) -> BeautifulSoup:
        """解析HTML内容"""
        return BeautifulSoup(html_content, 'lxml')
    
    def _parse_amount(self, amount_str: str) -> Optional[float]:
        """
        解析金额字符串为浮点数（单位：万元）
        
        Args:
            amount_str: 金额字符串，如 "123.45万元"、"1234567.89元"
            
        Returns:
            金额（万元），解析失败返回None
        """
        if not amount_str:
            return None
        
        import re
        
        # 提取数字
        match = re.search(r'([\d,]+\.?\d*)', str(amount_str))
        if not match:
            return None
        
        amount = float(match.group(1).replace(',', ''))
        
        # 根据单位转换
        if '万' in amount_str:
            return amount
        elif '亿' in amount_str:
            return amount * 10000
        elif '元' in amount_str:
            return amount / 10000
        
        return amount
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """
        解析日期字符串
        
        Args:
            date_str: 日期字符串
            
        Returns:
            datetime对象，解析失败返回None
        """
        if not date_str:
            return None
        
        # 常见日期格式
        date_formats = [
            '%Y-%m-%d',
            '%Y/%m/%d',
            '%Y年%m月%d日',
            '%Y.%m.%d',
        ]
        
        for fmt in date_formats:
            try:
                return datetime.strptime(date_str.strip(), fmt)
            except ValueError:
                continue
        
        return None
    
    def _classify_industry(self, title: str, organization: str = "") -> Optional[str]:
        """
        根据标题和机构名称分类行业
        
        Args:
            title: 项目标题
            organization: 机构名称
            
        Returns:
            行业分类
        """
        from src.config import INDUSTRY_CATEGORIES
        
        text = f"{title} {organization}".lower()
        
        for industry, keywords in INDUSTRY_CATEGORIES.items():
            if industry == "其他":
                continue
            for keyword in keywords:
                if keyword.lower() in text:
                    return industry
        
        return "其他"
    
    def _normalize_vendor_name(self, vendor_name: str) -> str:
        """
        规范化厂商名称
        
        Args:
            vendor_name: 原始厂商名称
            
        Returns:
            规范化后的厂商名称
        """
        if not vendor_name:
            return ""
        
        # 去除多余空格和特殊字符
        vendor_name = vendor_name.strip()
        
        # 统一公司后缀
        company_suffixes = ['有限公司', '股份有限公司', '有限责任公司', '集团', '公司']
        for suffix in company_suffixes:
            if vendor_name.endswith(suffix):
                return vendor_name
        
        return vendor_name
