"""
主入口文件
"""
import sys
import asyncio
from pathlib import Path
from loguru import logger

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.config import DATABASE_URL, LOG_DIR, KEYWORDS
from src.models import DatabaseManager
from src.collectors.manager import DataCollectorManager
from src.processors import DataProcessor
from src.database import DatabaseHandler
from src.analyzers import CompetitionAnalyzer
from src.notifiers import create_notification_router
from src.reporters import ReportGenerator
from src.scheduler import get_scheduler


def setup_logging():
    """配置日志"""
    import sys
    
    # 移除默认的handler
    logger.remove()
    
    # 添加控制台输出
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="INFO",
        colorize=True
    )
    
    # 添加文件输出
    log_file = LOG_DIR / "ai_order_analysis_{time:YYYY-MM-DD}.log"
    try:
        logger.add(
            log_file,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level="DEBUG",
            rotation="00:00",  # 每天午夜轮转
            retention="30 days"  # 保留30天
        )
    except:
        # 如果文件输出失败，只使用控制台输出
        pass


def init_database():
    """初始化数据库"""
    logger.info("初始化数据库...")
    
    db_manager = DatabaseManager(DATABASE_URL)
    db_manager.create_tables()
    
    logger.info("[OK] 数据库初始化完成")


def collect_data(days: int = 7):
    """
    收集数据（手动触发）
    
    Args:
        days: 收集最近多少天的数据
    """
    logger.info(f"开始收集数据，最近 {days} 天")
    
    # 初始化组件
    collector = DataCollectorManager()
    processor = DataProcessor()
    db_handler = DatabaseHandler(DATABASE_URL)
    
    # 收集数据
    logger.info("步骤1: 收集数据...")
    raw_orders = collector.collect_all(KEYWORDS, days=days)
    logger.info(f"收集到 {len(raw_orders)} 条原始订单")
    
    if not raw_orders:
        logger.warning("未收集到任何数据")
        return
    
    # 处理数据
    logger.info("步骤2: 处理数据...")
    processed_orders = processor.process_orders(raw_orders)
    
    # 保存数据
    logger.info("步骤3: 保存数据...")
    save_stats = db_handler.save_orders(processed_orders)
    
    logger.info("数据收集完成:")
    logger.info(f"  - 新增订单: {save_stats['new_orders']}")
    logger.info(f"  - 更新订单: {save_stats['updated_orders']}")
    logger.info(f"  - 新增厂商: {save_stats['new_vendors']}")


def analyze_vendor(vendor_name: str, days: int = 365):
    """
    分析厂商
    
    Args:
        vendor_name: 厂商名称
        days: 分析最近多少天的数据
    """
    logger.info(f"开始分析厂商: {vendor_name}")
    
    # 初始化组件
    analyzer = CompetitionAnalyzer(DATABASE_URL)
    reporter = ReportGenerator()
    notifier = create_notification_router()
    
    # 分析厂商
    analysis = analyzer.analyze_vendor_portrait(vendor_name, days=days)
    
    if not analysis:
        logger.warning(f"未找到厂商 {vendor_name} 的数据")
        return
    
    # 生成报告
    logger.info("生成报告...")
    report_files = reporter.generate_vendor_portrait_report(
        analysis,
        formats=['html', 'markdown', 'excel']
    )
    
    logger.info("报告已生成:")
    for fmt, file_path in report_files.items():
        logger.info(f"  - {fmt}: {file_path}")
    
    # 生成摘要
    summary = reporter.create_simple_summary(analysis)
    logger.info("\n厂商摘要:")
    logger.info(summary)


def analyze_industry(industry: str, days: int = 365):
    """
    分析行业
    
    Args:
        industry: 行业名称
        days: 分析最近多少天的数据
    """
    logger.info(f"开始分析行业: {industry}")
    
    # 初始化组件
    analyzer = CompetitionAnalyzer(DATABASE_URL)
    notifier = create_notification_router()
    
    # 分析行业
    analysis = analyzer.analyze_industry_competition(industry, days=days)
    
    if not analysis:
        logger.warning(f"未找到行业 {industry} 的数据")
        return
    
    logger.info("\n行业竞争分析结果:")
    logger.info(f"- 市场规模: ¥{analysis['total_market_amount']:.0f} 万元")
    logger.info(f"- 竞争强度: {analysis['competition_level']}")
    logger.info(f"- HHI指数: {analysis['hhi_index']:.0f}")
    
    logger.info("\n厂商排名（TOP10）:")
    for idx, vendor in enumerate(analysis['vendor_ranking'], 1):
        logger.info(f"{idx}. {vendor['name']} - ¥{vendor['total_amount']:.0f} 万元 ({vendor['market_share']:.1f}%)")
    
    # 发送通知
    # notifier.send_analysis_report(analysis, channels=['wechat'])


def analyze_trends(days: int = 90):
    """
    分析市场趋势
    
    Args:
        days: 分析最近多少天的数据
    """
    logger.info(f"开始分析市场趋势，最近 {days} 天")
    
    # 初始化组件
    analyzer = CompetitionAnalyzer(DATABASE_URL)
    
    # 分析趋势
    analysis = analyzer.analyze_market_trends(days=days)
    
    if not analysis:
        logger.warning("未找到趋势数据")
        return
    
    logger.info("\n市场趋势分析结果:")
    logger.info(f"- 增长率: {analysis.get('amount_growth_rate', 0):+.1f}%")
    
    logger.info("\n月度趋势:")
    for trend in analysis['monthly_trends']:
        logger.info(f"  {trend['month']}: {trend['order_count']} 单, ¥{trend['total_amount']:.0f} 万元")


def run_scheduler():
    """运行任务调度器"""
    logger.info("启动任务调度器...")
    
    # 获取调度器
    scheduler = get_scheduler()
    
    # 启动
    scheduler.start()
    
    # 列出任务
    jobs = scheduler.list_jobs()
    logger.info("\n已注册的任务:")
    for job in jobs:
        logger.info(f"  - {job['name']} ({job['id']})")
        logger.info(f"    下次运行: {job['next_run_time']}")
    
    logger.info("\n调度器运行中，按 Ctrl+C 停止")
    
    try:
        # 保持运行
        import asyncio
        asyncio.get_event_loop().run_forever()
    except KeyboardInterrupt:
        logger.info("收到停止信号")
        scheduler.shutdown()
        logger.info("调度器已停止")


async def manual_data_collection():
    """手动触发数据收集（异步版本）"""
    scheduler = get_scheduler()
    await scheduler.run_data_collection()


async def manual_weekly_analysis():
    """手动触发周度分析（异步版本）"""
    scheduler = get_scheduler()
    await scheduler.run_weekly_analysis()


def main():
    """主函数"""
    setup_logging()
    
    logger.info("AI订单分析系统")
    logger.info("=" * 50)
    
    # 检查命令行参数
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "init":
            # 初始化数据库
            init_database()
        
        elif command == "collect":
            # 收集数据
            days = int(sys.argv[2]) if len(sys.argv) > 2 else 7
            collect_data(days=days)
        
        elif command == "vendor":
            # 分析厂商
            if len(sys.argv) > 2:
                vendor_name = sys.argv[2]
                days = int(sys.argv[3]) if len(sys.argv) > 3 else 365
                analyze_vendor(vendor_name, days=days)
            else:
                logger.error("请指定厂商名称: python main.py vendor <厂商名称> [天数]")
        
        elif command == "industry":
            # 分析行业
            if len(sys.argv) > 2:
                industry = sys.argv[2]
                days = int(sys.argv[3]) if len(sys.argv) > 3 else 365
                analyze_industry(industry, days=days)
            else:
                logger.error("请指定行业名称: python main.py industry <行业名称> [天数]")
        
        elif command == "trends":
            # 分析趋势
            days = int(sys.argv[2]) if len(sys.argv) > 2 else 90
            analyze_trends(days=days)
        
        elif command == "scheduler":
            # 运行调度器
            run_scheduler()
        
        elif command == "manual-collect":
            # 手动触发数据收集
            asyncio.run(manual_data_collection())
        
        elif command == "manual-analysis":
            # 手动触发周度分析
            asyncio.run(manual_weekly_analysis())
        
        else:
            print_usage()
    else:
        print_usage()


def print_usage():
    """打印使用说明"""
    usage = """
AI订单分析系统 - 使用说明

命令:
    python main.py init                    初始化数据库
    python main.py collect [days]          收集数据（默认7天）
    python main.py vendor <name> [days]    分析厂商
    python main.py industry <name> [days] 分析行业
    python main.py trends [days]          分析市场趋势
    python main.py scheduler              启动任务调度器
    python main.py manual-collect          手动触发数据收集
    python main.py manual-analysis         手动触发周度分析

示例:
    python main.py init
    python main.py collect 30
    python main.py vendor "华为技术有限公司" 365
    python main.py industry "政府" 365
    python main.py trends 90
    python main.py scheduler
"""
    print(usage)


if __name__ == "__main__":
    main()
