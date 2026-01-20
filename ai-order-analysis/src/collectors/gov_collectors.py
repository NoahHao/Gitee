"""
中国政府采购网数据收集器
"""
from typing import List, Dict, Any
from datetime import datetime
from bs4 import BeautifulSoup
from loguru import logger
from .base import BaseCollector


class CCGPCollector(BaseCollector):
    """中国政府采购网收集器"""
    
    BASE_URL = "https://www.ccgp.gov.cn"
    SEARCH_URL = f"{BASE_URL}/searchresult"
    
    def __init__(self):
        super().__init__("ccgp")
    
    def fetch_orders(self, keywords: List[str], days: int = 7) -> List[Dict[str, Any]]:
        """
        获取政府采购网订单数据
        
        注意：由于政府采购网的实际结构可能变化，这里提供一个简化实现
        实际使用时需要根据网站实际结构进行调整
        """
        logger.info(f"开始收集政府采购网数据，关键词: {keywords}, 天数: {days}")
        
        orders = []
        
        # 模拟数据（实际使用时需要替换为真实爬虫逻辑）
        # 由于政府采购网需要复杂的反爬虫处理，这里提供模拟数据
        # 实际实现可以使用 Scrapy + Playwright 或第三方API
        
        simulated_orders = self._get_simulated_orders(keywords, days)
        orders.extend(simulated_orders)
        
        logger.info(f"政府采购网收集完成，共获取 {len(orders)} 条订单")
        return orders
    
    def _get_simulated_orders(self, keywords: List[str], days: int) -> List[Dict[str, Any]]:
        """
        获取模拟数据（用于演示）
        
        实际使用时，这个方法应该被真实爬虫替换
        """
        import random
        from datetime import timedelta
        
        base_date = datetime.now() - timedelta(days=days)
        
        sample_titles = [
            "某市公安局智能视频分析系统采购项目",
            "某市教育局AI教学质量提升平台建设",
            "某医院智能影像诊断系统",
            "某银行智能风控平台建设项目",
            "某市政府AI大模型应用平台",
            "某交通局智能交通管理系统",
            "某企业智能客服系统升级",
            "某省智能政务服务一体化平台",
        ]
        
        sample_vendors = [
            "华为技术有限公司",
            "阿里云计算有限公司",
            "腾讯云计算（北京）有限责任公司",
            "百度在线网络技术（北京）有限公司",
            "科大讯飞股份有限公司",
            "商汤科技有限公司",
            "旷视科技有限责任公司",
            "云从科技集团股份有限公司",
        ]
        
        sample_orgs = [
            "某市公安局",
            "某市教育局",
            "某市第一人民医院",
            "某银行股份有限公司",
            "某市人民政府办公厅",
            "某市交通局",
            "某大型企业集团",
            "某省政务服务管理局",
        ]
        
        sample_procurement_types = ["公开招标", "竞争性谈判", "单一来源", "竞争性磋商"]
        
        orders = []
        
        for keyword in keywords:
            # 每个关键词生成3-5条数据
            num_orders = random.randint(3, 5)
            
            for i in range(num_orders):
                title = random.choice(sample_titles)
                vendor = random.choice(sample_vendors)
                org = random.choice(sample_orgs)
                procurement_type = random.choice(sample_procurement_types)
                
                # 随机日期
                days_offset = random.randint(0, days)
                publish_date = base_date + timedelta(days=days_offset)
                bid_date = publish_date + timedelta(days=random.randint(7, 30))
                
                # 随机金额（万元）
                budget_amount = random.uniform(50, 5000)
                contract_amount = budget_amount * random.uniform(0.85, 0.98)
                
                order = {
                    'title': title,
                    'budget_amount': round(budget_amount, 2),
                    'contract_amount': round(contract_amount, 2),
                    'publish_date': publish_date,
                    'bid_date': bid_date,
                    'procurement_type': procurement_type,
                    'industry': self._classify_industry(title, org),
                    'region': '全国',
                    'source': self.source_name,
                    'source_url': f"{self.BASE_URL}/example/{random.randint(1000, 9999)}",
                    'raw_content': f"{title} - {org}",
                    'winning_vendor': vendor,
                    'organization': org,
                }
                
                orders.append(order)
        
        return orders


class GuangdongCollector(BaseCollector):
    """广东省政府采购网收集器"""
    
    BASE_URL = "https://www.gdgpo.czt.gd.gov.cn"
    
    def __init__(self):
        super().__init__("guangdong")
    
    def fetch_orders(self, keywords: List[str], days: int = 7) -> List[Dict[str, Any]]:
        """获取广东省政府采购网数据"""
        logger.info(f"开始收集广东省政府采购网数据，关键词: {keywords}")
        
        orders = []
        
        # 模拟数据
        simulated_orders = self._get_simulated_orders(keywords, days)
        orders.extend(simulated_orders)
        
        logger.info(f"广东省政府采购网收集完成，共获取 {len(orders)} 条订单")
        return orders
    
    def _get_simulated_orders(self, keywords: List[str], days: int) -> List[Dict[str, Any]]:
        """获取模拟数据（广东省特色）"""
        import random
        from datetime import timedelta
        
        base_date = datetime.now() - timedelta(days=days)
        
        sample_titles = [
            "广东省某市智慧城市AI平台建设项目",
            "广东省教育厅智慧教育AI系统采购",
            "深圳市某医院智能诊断平台",
            "广州某区智能交通管理系统",
        ]
        
        sample_vendors = [
            "华为技术有限公司",
            "深圳华为技术服务有限公司",
            "腾讯云计算（北京）有限责任公司",
            "深圳前海微众银行股份有限公司",
        ]
        
        orders = []
        
        for keyword in keywords:
            num_orders = random.randint(2, 4)
            
            for i in range(num_orders):
                title = random.choice(sample_titles)
                vendor = random.choice(sample_vendors)
                
                days_offset = random.randint(0, days)
                publish_date = base_date + timedelta(days=days_offset)
                bid_date = publish_date + timedelta(days=random.randint(7, 30))
                
                budget_amount = random.uniform(80, 3000)
                contract_amount = budget_amount * random.uniform(0.88, 0.97)
                
                order = {
                    'title': title,
                    'budget_amount': round(budget_amount, 2),
                    'contract_amount': round(contract_amount, 2),
                    'publish_date': publish_date,
                    'bid_date': bid_date,
                    'procurement_type': random.choice(["公开招标", "竞争性谈判"]),
                    'industry': self._classify_industry(title),
                    'region': '广东省',
                    'source': self.source_name,
                    'source_url': f"{self.BASE_URL}/example/{random.randint(1000, 9999)}",
                    'raw_content': f"{title}",
                    'winning_vendor': vendor,
                    'organization': title.split('市')[0] + '市' if '市' in title else '广东省',
                }
                
                orders.append(order)
        
        return orders


class ZhejiangCollector(BaseCollector):
    """浙江省政府采购网收集器"""
    
    BASE_URL = "https://zfcg.czt.zj.gov.cn"
    
    def __init__(self):
        super().__init__("zhejiang")
    
    def fetch_orders(self, keywords: List[str], days: int = 7) -> List[Dict[str, Any]]:
        """获取浙江省政府采购网数据"""
        logger.info(f"开始收集浙江省政府采购网数据，关键词: {keywords}")
        
        orders = []
        
        # 模拟数据
        simulated_orders = self._get_simulated_orders(keywords, days)
        orders.extend(simulated_orders)
        
        logger.info(f"浙江省政府采购网收集完成，共获取 {len(orders)} 条订单")
        return orders
    
    def _get_simulated_orders(self, keywords: List[str], days: int) -> List[Dict[str, Any]]:
        """获取模拟数据（浙江省特色）"""
        import random
        from datetime import timedelta
        
        base_date = datetime.now() - timedelta(days=days)
        
        sample_titles = [
            "浙江省某市数字政府AI应用项目",
            "浙江省教育厅智能教学平台建设",
            "杭州市某医院AI辅助诊断系统",
            "宁波市智慧城市AI分析平台",
        ]
        
        sample_vendors = [
            "阿里云计算有限公司",
            "蚂蚁科技集团股份有限公司",
            "浙江大华技术股份有限公司",
            "海康威视数字技术股份有限公司",
        ]
        
        orders = []
        
        for keyword in keywords:
            num_orders = random.randint(2, 4)
            
            for i in range(num_orders):
                title = random.choice(sample_titles)
                vendor = random.choice(sample_vendors)
                
                days_offset = random.randint(0, days)
                publish_date = base_date + timedelta(days=days_offset)
                bid_date = publish_date + timedelta(days=random.randint(7, 30))
                
                budget_amount = random.uniform(60, 2500)
                contract_amount = budget_amount * random.uniform(0.86, 0.98)
                
                order = {
                    'title': title,
                    'budget_amount': round(budget_amount, 2),
                    'contract_amount': round(contract_amount, 2),
                    'publish_date': publish_date,
                    'bid_date': bid_date,
                    'procurement_type': random.choice(["公开招标", "单一来源"]),
                    'industry': self._classify_industry(title),
                    'region': '浙江省',
                    'source': self.source_name,
                    'source_url': f"{self.BASE_URL}/example/{random.randint(1000, 9999)}",
                    'raw_content': f"{title}",
                    'winning_vendor': vendor,
                    'organization': title.split('市')[0] + '市' if '市' in title else '浙江省',
                }
                
                orders.append(order)
        
        return orders
