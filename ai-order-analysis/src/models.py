"""
数据模型定义
"""
from datetime import datetime
from typing import Optional
from sqlalchemy import (
    create_engine, Column, Integer, String, Float, Date, Text, 
    DateTime, ForeignKey, Numeric
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from pydantic import BaseModel, Field, validator
from decimal import Decimal

Base = declarative_base()


# SQLAlchemy 模型
class Order(Base):
    """订单表"""
    __tablename__ = 'orders'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(500), nullable=False, index=True)  # 项目标题
    budget_amount = Column(Numeric(15, 2))  # 预算金额（万元）
    contract_amount = Column(Numeric(15, 2))  # 合同金额（万元）
    publish_date = Column(Date, index=True)  # 发布日期
    bid_date = Column(Date, index=True)  # 投标日期
    procurement_type = Column(String(50))  # 采购方式（公开招标、竞争性谈判等）
    industry = Column(String(100), index=True)  # 行业分类
    region = Column(String(50), index=True)  # 地区
    source = Column(String(50))  # 数据来源
    source_url = Column(Text)  # 原始URL
    raw_content = Column(Text)  # 原始内容
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # 关联厂商
    vendors = relationship("OrderVendor", back_populates="order")


class Vendor(Base):
    """厂商表"""
    __tablename__ = 'vendors'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False, unique=True, index=True)  # 厂商名称
    industry_focus = Column(String(100))  # 专注行业
    region = Column(String(50))  # 所在地区
    company_type = Column(String(50))  # 公司类型
    contact_info = Column(Text)  # 联系信息（JSON格式）
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # 关联订单
    orders = relationship("OrderVendor", back_populates="vendor")


class OrderVendor(Base):
    """订单-厂商关联表"""
    __tablename__ = 'order_vendors'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    vendor_id = Column(Integer, ForeignKey('vendors.id'), nullable=False)
    is_winner = Column(Integer, default=0)  # 是否中标（0否，1是）
    bid_amount = Column(Numeric(15, 2))  # 投标金额
    winning_amount = Column(Numeric(15, 2))  # 中标金额
    technical_score = Column(Float)  # 技术得分
    price_score = Column(Float)  # 价格得分
    total_score = Column(Float)  # 总分
    created_at = Column(DateTime, default=datetime.now)
    
    # 关联
    order = relationship("Order", back_populates="vendors")
    vendor = relationship("Vendor", back_populates="orders")


# Pydantic 模型（用于数据验证）
class OrderModel(BaseModel):
    """订单数据验证模型"""
    title: str = Field(..., min_length=2, max_length=500, description="项目标题")
    budget_amount: Optional[Decimal] = Field(None, gt=0, description="预算金额（万元）")
    contract_amount: Optional[Decimal] = Field(None, gt=0, description="合同金额（万元）")
    publish_date: Optional[datetime] = None
    bid_date: Optional[datetime] = None
    procurement_type: Optional[str] = None
    industry: Optional[str] = None
    region: Optional[str] = None
    source: str = Field(..., description="数据来源")
    source_url: Optional[str] = None
    raw_content: Optional[str] = None
    
    @validator('title')
    def title_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('标题不能为空')
        return v.strip()
    
    @validator('industry')
    def normalize_industry(cls, v):
        if v:
            return v.strip()
        return None


class VendorModel(BaseModel):
    """厂商数据验证模型"""
    name: str = Field(..., min_length=2, max_length=200, description="厂商名称")
    industry_focus: Optional[str] = None
    region: Optional[str] = None
    company_type: Optional[str] = None
    contact_info: Optional[str] = None
    
    @validator('name')
    def name_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('厂商名称不能为空')
        return v.strip()


# 数据库管理类
class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self, database_url: str):
        self.engine = create_engine(
            database_url,
            echo=False,  # 设置为True可以查看SQL日志
            pool_pre_ping=True,  # 自动检测连接是否可用
        )
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def create_tables(self):
        """创建所有数据表"""
        Base.metadata.create_all(bind=self.engine)
    
    def drop_tables(self):
        """删除所有数据表（慎用）"""
        Base.metadata.drop_all(bind=self.engine)
    
    def get_session(self):
        """获取数据库会话"""
        return self.SessionLocal()
    
    def reset_database(self):
        """重置数据库：删除并重建"""
        self.drop_tables()
        self.create_tables()
