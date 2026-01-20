"""
数据库操作模块 - 负责数据的持久化
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from loguru import logger

from src.models import (
    Order, Vendor, OrderVendor, DatabaseManager
)


class DatabaseHandler:
    """数据库处理器"""
    
    def __init__(self, database_url: str):
        self.db_manager = DatabaseManager(database_url)
        self.db_manager.create_tables()
    
    def save_orders(self, orders_data: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        保存订单数据到数据库
        
        Args:
            orders_data: 订单数据列表
            
        Returns:
            保存统计信息
        """
        session = self.db_manager.get_session()
        
        stats = {
            'new_orders': 0,
            'new_vendors': 0,
            'updated_orders': 0,
        }
        
        try:
            for order_data in orders_data:
                try:
                    # 检查订单是否已存在（基于标题和发布日期）
                    existing_order = session.query(Order).filter(
                        Order.title == order_data.get('title'),
                        Order.publish_date == order_data.get('publish_date')
                    ).first()
                    
                    if existing_order:
                        # 更新现有订单
                        self._update_order(existing_order, order_data)
                        stats['updated_orders'] += 1
                    else:
                        # 创建新订单
                        new_order = self._create_order(order_data)
                        session.add(new_order)
                        session.flush()  # 获取订单ID
                        
                        # 处理厂商信息
                        self._process_vendor(session, new_order, order_data)
                        stats['new_orders'] += 1
                    
                    session.commit()
                    
                except Exception as e:
                    session.rollback()
                    logger.error(f"保存订单失败: {order_data.get('title', 'Unknown')}, 错误: {e}")
            
            logger.info(f"数据保存完成: 新增订单 {stats['new_orders']}, 更新订单 {stats['updated_orders']}")
            
        finally:
            session.close()
        
        return stats
    
    def _create_order(self, order_data: Dict[str, Any]) -> Order:
        """创建订单对象"""
        return Order(
            title=order_data.get('title'),
            budget_amount=Decimal(str(order_data.get('budget_amount'))) if order_data.get('budget_amount') else None,
            contract_amount=Decimal(str(order_data.get('contract_amount'))) if order_data.get('contract_amount') else None,
            publish_date=order_data.get('publish_date'),
            bid_date=order_data.get('bid_date'),
            procurement_type=order_data.get('procurement_type'),
            industry=order_data.get('industry'),
            region=order_data.get('region'),
            source=order_data.get('source'),
            source_url=order_data.get('source_url'),
            raw_content=order_data.get('raw_content'),
        )
    
    def _update_order(self, order: Order, order_data: Dict[str, Any]):
        """更新订单对象"""
        order.budget_amount = Decimal(str(order_data.get('budget_amount'))) if order_data.get('budget_amount') else order.budget_amount
        order.contract_amount = Decimal(str(order_data.get('contract_amount'))) if order_data.get('contract_amount') else order.contract_amount
        order.updated_at = datetime.now()
        
        # 可以根据需要更新其他字段
    
    def _process_vendor(self, session: Session, order: Order, order_data: Dict[str, Any]):
        """处理厂商信息"""
        vendor_name = order_data.get('winning_vendor')
        if not vendor_name:
            logger.debug(f"订单 '{order.title}' 没有中标厂商信息")
            return
        
        try:
            # 查找或创建厂商
            vendor = session.query(Vendor).filter(Vendor.name == vendor_name).first()
            
            if not vendor:
                logger.info(f"创建新厂商: {vendor_name}")
                vendor = Vendor(
                    name=vendor_name,
                    industry_focus=order_data.get('industry'),
                    region=order_data.get('region'),
                )
                session.add(vendor)
                session.flush()
                logger.info(f"厂商创建成功: {vendor_name} (ID: {vendor.id})")
            else:
                logger.debug(f"厂商已存在: {vendor_name} (ID: {vendor.id})")
            
            # 创建订单-厂商关联（中标记录）
            winning_amount = Decimal(str(order_data.get('contract_amount'))) if order_data.get('contract_amount') else None
            
            order_vendor = OrderVendor(
                order_id=order.id,
                vendor_id=vendor.id,
                is_winner=1,
                winning_amount=winning_amount,
                bid_amount=winning_amount,
            )
            session.add(order_vendor)
            logger.debug(f"创建订单-厂商关联: 订单ID={order.id}, 厂商ID={vendor.id}")
            
        except Exception as e:
            logger.error(f"处理厂商信息失败: 订单 '{order.title}', 厂商 '{vendor_name}', 错误: {e}")
            raise
    
    def get_orders_by_date_range(
        self, 
        start_date: datetime, 
        end_date: datetime,
        industry: Optional[str] = None
    ) -> List[Order]:
        """
        获取指定日期范围内的订单
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
            industry: 行业筛选（可选）
            
        Returns:
            订单列表
        """
        session = self.db_manager.get_session()
        
        try:
            query = session.query(Order).filter(
                and_(
                    Order.publish_date >= start_date,
                    Order.publish_date <= end_date
                )
            )
            
            if industry:
                query = query.filter(Order.industry == industry)
            
            orders = query.order_by(Order.publish_date.desc()).all()
            return orders
            
        finally:
            session.close()
    
    def get_vendor_orders(self, vendor_name: str, days: int = 365) -> List[Dict[str, Any]]:
        """
        获取指定厂商的订单
        
        Args:
            vendor_name: 厂商名称
            days: 最近多少天
            
        Returns:
            订单数据列表
        """
        from datetime import timedelta
        
        session = self.db_manager.get_session()
        
        try:
            start_date = datetime.now() - timedelta(days=days)
            
            query = session.query(Order).join(OrderVendor).join(Vendor).filter(
                and_(
                    Vendor.name == vendor_name,
                    Order.publish_date >= start_date
                )
            )
            
            orders = query.order_by(Order.publish_date.desc()).all()
            
            # 转换为字典
            result = []
            for order in orders:
                order_dict = {
                    'id': order.id,
                    'title': order.title,
                    'budget_amount': float(order.budget_amount) if order.budget_amount else None,
                    'contract_amount': float(order.contract_amount) if order.contract_amount else None,
                    'publish_date': order.publish_date,
                    'industry': order.industry,
                    'region': order.region,
                    'procurement_type': order.procurement_type,
                }
                result.append(order_dict)
            
            return result
            
        finally:
            session.close()
    
    def get_top_vendors(
        self, 
        limit: int = 10, 
        days: int = 365,
        industry: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        获取中标金额最高的厂商
        
        Args:
            limit: 返回数量
            days: 最近多少天
            industry: 行业筛选（可选）
            
        Returns:
            厂商排名列表
        """
        from datetime import timedelta
        from sqlalchemy import func
        
        session = self.db_manager.get_session()
        
        try:
            start_date = datetime.now() - timedelta(days=days)
            
            query = session.query(
                Vendor.id,
                Vendor.name,
                func.count(OrderVendor.id).label('order_count'),
                func.sum(OrderVendor.winning_amount).label('total_amount')
            ).join(
                OrderVendor, Vendor.id == OrderVendor.vendor_id
            ).join(
                Order, OrderVendor.order_id == Order.id
            ).filter(
                Order.publish_date >= start_date
            ).group_by(
                Vendor.id, Vendor.name
            ).order_by(
                func.sum(OrderVendor.winning_amount).desc()
            )
            
            if industry:
                query = query.filter(Order.industry == industry)
            
            result = query.limit(limit).all()
            
            # 转换为字典
            vendors = []
            for vendor_id, name, count, total_amount in result:
                vendors.append({
                    'vendor_id': vendor_id,
                    'name': name,
                    'order_count': count,
                    'total_amount': float(total_amount) if total_amount else 0,
                })
            
            return vendors
            
        finally:
            session.close()
