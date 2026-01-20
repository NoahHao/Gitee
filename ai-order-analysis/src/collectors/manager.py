"""
数据收集管理器 - 统一管理所有数据源
"""
from typing import List, Dict, Any
from loguru import logger
from src.config import DATA_SOURCES
from .base import BaseCollector
from .gov_collectors import CCGPCollector, GuangdongCollector, ZhejiangCollector


class DataCollectorManager:
    """数据收集管理器"""
    
    def __init__(self):
        self.collectors: Dict[str, BaseCollector] = {}
        self._initialize_collectors()
    
    def _initialize_collectors(self):
        """初始化所有可用的数据收集器"""
        collector_classes = {
            'ccgp': CCGPCollector,
            'guangdong': GuangdongCollector,
            'zhejiang': ZhejiangCollector,
        }
        
        for source_name in DATA_SOURCES:
            if source_name in collector_classes:
                try:
                    collector = collector_classes[source_name]()
                    self.collectors[source_name] = collector
                    logger.info(f"✓ 数据收集器初始化成功: {source_name}")
                except Exception as e:
                    logger.error(f"✗ 数据收集器初始化失败: {source_name}, 错误: {e}")
            else:
                logger.warning(f"未知的收集器: {source_name}")
    
    def collect_all(self, keywords: List[str], days: int = 7) -> List[Dict[str, Any]]:
        """
        从所有数据源收集订单数据
        
        Args:
            keywords: 搜索关键词列表
            days: 获取最近多少天的数据
            
        Returns:
            所有订单数据列表
        """
        logger.info(f"开始从所有数据源收集数据，关键词: {keywords}, 天数: {days}")
        
        all_orders = []
        
        for source_name, collector in self.collectors.items():
            try:
                logger.info(f"正在收集: {source_name}")
                orders = collector.fetch_orders(keywords, days)
                all_orders.extend(orders)
                logger.info(f"{source_name} 收集完成，获取 {len(orders)} 条订单")
            except Exception as e:
                logger.error(f"{source_name} 收集失败: {e}")
        
        # 去重（基于标题和发布日期）
        unique_orders = self._deduplicate_orders(all_orders)
        
        logger.info(f"数据收集完成，去重后共 {len(unique_orders)} 条订单")
        return unique_orders
    
    def _deduplicate_orders(self, orders: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        去重订单数据
        
        Args:
            orders: 原始订单列表
            
        Returns:
            去重后的订单列表
        """
        seen = set()
        unique_orders = []
        
        for order in orders:
            # 使用标题+发布日期作为唯一标识
            title = order.get('title', '')
            publish_date = order.get('publish_date')
            
            if publish_date:
                publish_date_str = publish_date.strftime('%Y-%m-%d')
            else:
                publish_date_str = ''
            
            key = f"{title}_{publish_date_str}"
            
            if key not in seen:
                seen.add(key)
                unique_orders.append(order)
        
        return unique_orders
    
    def get_available_sources(self) -> List[str]:
        """获取所有可用的数据源"""
        return list(self.collectors.keys())
