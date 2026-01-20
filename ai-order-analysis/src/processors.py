"""
数据处理模块 - 数据清洗和验证
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
from decimal import Decimal
from loguru import logger
from pydantic import ValidationError
from src.models import OrderModel, VendorModel
from src.config import INDUSTRY_CATEGORIES


class DataProcessor:
    """数据处理器"""
    
    def __init__(self):
        self.processed_count = 0
        self.error_count = 0
    
    def process_orders(self, raw_orders: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        处理原始订单数据
        
        Args:
            raw_orders: 原始订单数据列表
            
        Returns:
            处理后的订单数据列表
        """
        logger.info(f"开始处理 {len(raw_orders)} 条订单数据")
        
        processed_orders = []
        
        for order_data in raw_orders:
            try:
                # 数据验证
                validated_order = self._validate_order(order_data)
                if not validated_order:
                    self.error_count += 1
                    continue
                
                # 数据清洗
                cleaned_order = self._clean_order(validated_order)
                
                processed_orders.append(cleaned_order)
                self.processed_count += 1
                
            except Exception as e:
                logger.error(f"处理订单失败: {order_data.get('title', 'Unknown')}, 错误: {e}")
                self.error_count += 1
        
        logger.info(f"数据处理完成: 成功 {self.processed_count} 条, 失败 {self.error_count} 条")
        return processed_orders
    
    def _validate_order(self, order_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        验证订单数据
        
        Args:
            order_data: 原始订单数据
            
        Returns:
            验证后的数据，验证失败返回None
        """
        try:
            # 转换为Pydantic模型进行验证
            order_model = OrderModel(
                title=order_data.get('title', ''),
                budget_amount=Decimal(str(order_data.get('budget_amount'))) if order_data.get('budget_amount') else None,
                contract_amount=Decimal(str(order_data.get('contract_amount'))) if order_data.get('contract_amount') else None,
                publish_date=order_data.get('publish_date'),
                bid_date=order_data.get('bid_date'),
                procurement_type=order_data.get('procurement_type'),
                industry=order_data.get('industry'),
                region=order_data.get('region'),
                source=order_data.get('source', ''),
                source_url=order_data.get('source_url'),
                raw_content=order_data.get('raw_content'),
            )
            
            # 转换回字典
            return order_model.dict()
            
        except ValidationError as e:
            logger.warning(f"订单数据验证失败: {order_data.get('title', 'Unknown')}, 错误: {e}")
            return None
    
    def _clean_order(self, order_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        清洗订单数据
        
        Args:
            order_data: 已验证的订单数据
            
        Returns:
            清洗后的订单数据
        """
        # 标准化行业分类
        industry = order_data.get('industry')
        if not industry or industry == "其他":
            industry = self._reclassify_industry(order_data)
            order_data['industry'] = industry
        
        # 确保金额为正数
        if order_data.get('budget_amount') and order_data['budget_amount'] <= 0:
            order_data['budget_amount'] = None
        
        if order_data.get('contract_amount') and order_data['contract_amount'] <= 0:
            order_data['contract_amount'] = None
        
        # 确保日期格式正确
        publish_date = order_data.get('publish_date')
        if isinstance(publish_date, datetime):
            order_data['publish_date'] = publish_date
        
        bid_date = order_data.get('bid_date')
        if isinstance(bid_date, datetime):
            order_data['bid_date'] = bid_date
        
        return order_data
    
    def _reclassify_industry(self, order_data: Dict[str, Any]) -> str:
        """
        重新分类行业
        
        Args:
            order_data: 订单数据
            
        Returns:
            行业分类
        """
        title = order_data.get('title', '')
        organization = order_data.get('organization', '')
        
        text = f"{title} {organization}".lower()
        
        for industry, keywords in INDUSTRY_CATEGORIES.items():
            if industry == "其他":
                continue
            for keyword in keywords:
                if keyword.lower() in text:
                    return industry
        
        return "其他"
    
    def extract_vendor(self, order_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        从订单数据中提取厂商信息
        
        Args:
            order_data: 订单数据
            
        Returns:
            厂商信息字典
        """
        vendor_name = order_data.get('winning_vendor')
        if not vendor_name:
            return None
        
        try:
            vendor_model = VendorModel(
                name=vendor_name,
                industry_focus=order_data.get('industry'),
                region=order_data.get('region'),
            )
            
            return vendor_model.dict()
            
        except ValidationError as e:
            logger.warning(f"厂商数据验证失败: {vendor_name}, 错误: {e}")
            return None
    
    def get_statistics(self) -> Dict[str, int]:
        """
        获取处理统计信息
        
        Returns:
            统计信息字典
        """
        return {
            'processed': self.processed_count,
            'errors': self.error_count,
            'total': self.processed_count + self.error_count,
        }
