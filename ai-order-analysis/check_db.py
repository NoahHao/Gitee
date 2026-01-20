import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.config import DATABASE_URL
from src.models import DatabaseManager, Order, Vendor, OrderVendor
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

def check_database():
    """检查数据库内容"""
    # 创建引擎
    engine = create_engine(DATABASE_URL)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    print("=" * 60)
    print("数据库内容检查")
    print("=" * 60)
    
    # 检查订单
    print("\n【订单统计】")
    orders = session.query(Order).all()
    print(f"订单总数: {len(orders)}")
    
    if orders:
        print(f"\n前5条订单:")
        for i, order in enumerate(orders[:5], 1):
            print(f"{i}. {order.title}")
            print(f"   行业: {order.industry}")
            print(f"   地区: {order.region}")
            print(f"   金额: {order.contract_amount} 万元")
            print()
    
    # 检查厂商
    print("\n【厂商统计】")
    vendors = session.query(Vendor).all()
    print(f"厂商总数: {len(vendors)}")
    
    if vendors:
        print(f"\n所有厂商列表:")
        for i, vendor in enumerate(vendors, 1):
            # 查询该厂商的中标订单数
            win_count = session.query(OrderVendor).filter(
                OrderVendor.vendor_id == vendor.id,
                OrderVendor.is_winner == 1
            ).count()
            
            print(f"{i}. {vendor.name} (中标: {win_count}单)")
    
    # 检查行业分布
    print("\n【行业分布】")
    from sqlalchemy import func
    industry_stats = session.query(
        Order.industry,
        func.count(Order.id).label('count')
    ).group_by(Order.industry).all()
    
    for industry, count in industry_stats:
        print(f"- {industry}: {count}单")
    
    # 检查地域分布
    print("\n【地域分布】")
    region_stats = session.query(
        Order.region,
        func.count(Order.id).label('count')
    ).group_by(Order.region).all()
    
    for region, count in region_stats:
        print(f"- {region}: {count}单")
    
    # 关闭会话
    session.close()
    
    print("\n" + "=" * 60)
    print("检查完成")
    print("=" * 60)

if __name__ == "__main__":
    check_database()
