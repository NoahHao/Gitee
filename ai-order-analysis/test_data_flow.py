import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.config import DATABASE_URL, KEYWORDS
from src.models import DatabaseManager
from src.collectors.manager import DataCollectorManager
from src.processors import DataProcessor
from src.database import DatabaseHandler

def test_data_flow():
    """测试数据流程"""
    print("=" * 60)
    print("测试数据收集和保存流程")
    print("=" * 60)
    
    # 步骤1: 收集数据
    print("\n[步骤1] 收集数据...")
    collector = DataCollectorManager()
    raw_orders = collector.collect_all(KEYWORDS, days=7)
    
    print(f"收集到 {len(raw_orders)} 条原始订单")
    
    if len(raw_orders) == 0:
        print("错误: 没有收集到数据")
        return
    
    # 检查第一条数据是否包含厂商信息
    first_order = raw_orders[0]
    print(f"\n第一条订单示例:")
    print(f"  标题: {first_order.get('title')}")
    print(f"  中标厂商: {first_order.get('winning_vendor', '无')}")
    print(f"  行业: {first_order.get('industry')}")
    print(f"  金额: {first_order.get('contract_amount')} 万元")
    
    # 统计有多少订单包含厂商信息
    orders_with_vendor = [o for o in raw_orders if o.get('winning_vendor')]
    print(f"\n包含厂商信息的订单: {len(orders_with_vendor)} / {len(raw_orders)}")
    
    # 步骤2: 处理数据
    print("\n[步骤2] 处理数据...")
    processor = DataProcessor()
    processed_orders = processor.process_orders(raw_orders)
    
    print(f"处理成功 {len(processed_orders)} 条订单")
    
    # 步骤3: 保存数据
    print("\n[步骤3] 保存数据...")
    db_handler = DatabaseHandler(DATABASE_URL)
    save_stats = db_handler.save_orders(processed_orders)
    
    print(f"数据保存完成:")
    print(f"  - 新增订单: {save_stats['new_orders']}")
    print(f"  - 更新订单: {save_stats['updated_orders']}")
    print(f"  - 新增厂商: {save_stats['new_vendors']}")
    
    # 步骤4: 验证数据
    print("\n[步骤4] 验证数据库...")
    
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from src.models import Order, Vendor, OrderVendor
    from sqlalchemy import func
    
    engine = create_engine(DATABASE_URL)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    # 检查订单
    order_count = session.query(func.count(Order.id)).scalar()
    print(f"  - 订单总数: {order_count}")
    
    # 检查厂商
    vendor_count = session.query(func.count(Vendor.id)).scalar()
    print(f"  - 厂商总数: {vendor_count}")
    
    # 检查关联
    ov_count = session.query(func.count(OrderVendor.id)).scalar()
    print(f"  - 关联记录数: {ov_count}")
    
    # 列出前5个厂商
    vendors = session.query(Vendor).limit(5).all()
    print(f"\n前5个厂商:")
    for i, vendor in enumerate(vendors, 1):
        print(f"  {i}. {vendor.name} (ID: {vendor.id})")
    
    session.close()
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)

if __name__ == "__main__":
    test_data_flow()
