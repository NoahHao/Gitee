"""
任务调度模块 - 定时执行数据收集和分析
"""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from typing import Optional, Callable
from loguru import logger
from datetime import datetime

from src.config import DATABASE_URL, UPDATE_SCHEDULE, KEYWORDS
from src.collectors.manager import DataCollectorManager
from src.processors import DataProcessor
from src.database import DatabaseHandler
from src.analyzers import CompetitionAnalyzer
from src.notifiers import create_notification_router
from src.reporters import ReportGenerator


class TaskScheduler:
    """任务调度器"""
    
    def __init__(self):
        self.scheduler = AsyncIOScheduler(timezone='Asia/Shanghai')
        self.data_collector = DataCollectorManager()
        self.data_processor = DataProcessor()
        self.db_handler = DatabaseHandler(DATABASE_URL)
        self.analyzer = CompetitionAnalyzer(DATABASE_URL)
        self.notification_router = create_notification_router()
        self.report_generator = ReportGenerator()
    
    def parse_cron_expression(self, cron_expr: str) -> dict:
        """
        解析cron表达式
        
        Args:
            cron_expr: cron表达式 (分 时 日 月 周)
            
        Returns:
            APScheduler cron触发器参数
        """
        parts = cron_expr.split()
        if len(parts) != 5:
            raise ValueError(f"Invalid cron expression: {cron_expr}")
        
        return {
            'minute': parts[0],
            'hour': parts[1],
            'day': parts[2],
            'month': parts[3],
            'day_of_week': parts[4],
        }
    
    def add_data_collection_job(self, cron_expr: Optional[str] = None):
        """
        添加数据收集任务
        
        Args:
            cron_expr: cron表达式，默认从配置读取
        """
        if cron_expr is None:
            cron_expr = UPDATE_SCHEDULE
        
        cron_params = self.parse_cron_expression(cron_expr)
        
        self.scheduler.add_job(
            self.run_data_collection,
            trigger=CronTrigger(**cron_params),
            id='data_collection',
            name='数据收集任务',
            max_instances=1,
            replace_existing=True
        )
        
        logger.info(f"已添加数据收集任务，调度规则: {cron_expr}")
    
    def add_weekly_analysis_job(self, cron_expr: str = "0 6 * * 1"):
        """
        添加周度分析任务（默认每周一早上6点）
        
        Args:
            cron_expr: cron表达式
        """
        cron_params = self.parse_cron_expression(cron_expr)
        
        self.scheduler.add_job(
            self.run_weekly_analysis,
            trigger=CronTrigger(**cron_params),
            id='weekly_analysis',
            name='周度分析任务',
            max_instances=1,
            replace_existing=True
        )
        
        logger.info(f"已添加周度分析任务，调度规则: {cron_expr}")
    
    async def run_data_collection(self):
        """执行数据收集任务"""
        logger.info("=" * 50)
        logger.info("开始执行数据收集任务")
        logger.info(f"执行时间: {datetime.now()}")
        logger.info("=" * 50)
        
        try:
            # 1. 收集数据
            logger.info("步骤1: 收集数据...")
            raw_orders = self.data_collector.collect_all(KEYWORDS, days=7)
            
            if not raw_orders:
                logger.warning("未收集到任何数据")
                return
            
            logger.info(f"收集到 {len(raw_orders)} 条原始订单")
            
            # 2. 处理数据
            logger.info("步骤2: 处理数据...")
            processed_orders = self.data_processor.process_orders(raw_orders)
            
            # 3. 保存数据
            logger.info("步骤3: 保存数据...")
            save_stats = self.db_handler.save_orders(processed_orders)
            
            logger.info(f"数据保存完成:")
            logger.info(f"  - 新增订单: {save_stats['new_orders']}")
            logger.info(f"  - 更新订单: {save_stats['updated_orders']}")
            logger.info(f"  - 新增厂商: {save_stats['new_vendors']}")
            
            # 4. 发送通知
            if save_stats['new_orders'] > 0:
                notification_content = f"""
**数据收集任务完成**

✅ 执行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📊 收集统计:
- 收集订单: {len(raw_orders)} 条
- 处理成功: {self.data_processor.processed_count} 条
- 处理失败: {self.data_processor.error_count} 条
- 新增订单: {save_stats['new_orders']} 条
- 更新订单: {save_stats['updated_orders']} 条

💾 数据已保存到数据库
"""
                self.notification_router.send(
                    title="数据收集完成",
                    content=notification_content
                )
            
            logger.info("数据收集任务完成")
            
        except Exception as e:
            logger.error(f"数据收集任务执行失败: {e}", exc_info=True)
            
            # 发送错误通知
            error_content = f"""
**数据收集任务失败**

❌ 执行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
❌ 错误信息: {str(e)}
"""
            self.notification_router.send(
                title="数据收集失败",
                content=error_content
            )
    
    async def run_weekly_analysis(self):
        """执行周度分析任务"""
        logger.info("=" * 50)
        logger.info("开始执行周度分析任务")
        logger.info(f"执行时间: {datetime.now()}")
        logger.info("=" * 50)
        
        try:
            # 1. 分析市场趋势
            logger.info("步骤1: 分析市场趋势...")
            trend_analysis = self.analyzer.analyze_market_trends(days=90)
            
            # 2. 分析行业竞争
            logger.info("步骤2: 分析行业竞争...")
            industries = ["政府", "教育", "医疗", "金融", "企业"]
            industry_analyses = []
            
            for industry in industries:
                try:
                    analysis = self.analyzer.analyze_industry_competition(industry, days=90)
                    if analysis:
                        industry_analyses.append(analysis)
                except Exception as e:
                    logger.warning(f"行业 {industry} 分析失败: {e}")
            
            # 3. 分析TOP厂商
            logger.info("步骤3: 分析TOP厂商...")
            top_vendors = self.db_handler.get_top_vendors(limit=5, days=90)
            vendor_analyses = []
            
            for vendor in top_vendors:
                try:
                    analysis = self.analyzer.analyze_vendor_portrait(vendor['name'], days=90)
                    if analysis:
                        vendor_analyses.append(analysis)
                        
                        # 生成报告
                        self.report_generator.generate_vendor_portrait_report(
                            analysis,
                            formats=['html', 'markdown']
                        )
                except Exception as e:
                    logger.warning(f"厂商 {vendor['name']} 分析失败: {e}")
            
            # 4. 生成汇总报告
            logger.info("步骤4: 生成汇总报告...")
            summary_content = self._generate_weekly_summary(
                trend_analysis, industry_analyses, vendor_analyses
            )
            
            # 5. 发送通知
            logger.info("步骤5: 发送通知...")
            self.notification_router.send(
                title="周度分析报告",
                content=summary_content
            )
            
            logger.info("周度分析任务完成")
            
        except Exception as e:
            logger.error(f"周度分析任务执行失败: {e}", exc_info=True)
    
    def _generate_weekly_summary(
        self, 
        trend_analysis: dict,
        industry_analyses: list,
        vendor_analyses: list
    ) -> str:
        """生成周度汇总"""
        summary = "# 周度分析报告\n\n"
        
        # 市场趋势
        if trend_analysis:
            summary += "## 📈 市场趋势\n\n"
            growth_rate = trend_analysis.get('amount_growth_rate', 0)
            summary += f"增长率: {growth_rate:+.1f}%\n\n"
            
            # 最新月份数据
            if trend_analysis.get('monthly_trends'):
                latest = trend_analysis['monthly_trends'][-1]
                summary += f"本月订单: {latest['order_count']} 单\n"
                summary += f"本月金额: ¥{latest['total_amount']:.0f} 万元\n\n"
        
        # 行业竞争
        if industry_analyses:
            summary += "## 🏭 行业竞争\n\n"
            for analysis in industry_analyses[:3]:
                summary += f"### {analysis['industry']}\n"
                summary += f"- 市场规模: ¥{analysis['total_market_amount']:.0f} 万元\n"
                summary += f"- 竞争强度: {analysis['competition_level']}\n"
                
                # TOP厂商
                top3 = analysis.get('vendor_ranking', [])[:3]
                if top3:
                    summary += "- TOP厂商: "
                    summary += ", ".join([v['name'] for v in top3])
                    summary += "\n"
                summary += "\n"
        
        # TOP厂商
        if vendor_analyses:
            summary += "## 🏆 TOP厂商\n\n"
            for analysis in vendor_analyses[:5]:
                summary += f"### {analysis['vendor_name']}\n"
                summary += f"- 中标金额: ¥{analysis['total_amount']:.0f} 万元\n"
                summary += f"- 中标订单: {analysis['order_count']} 单\n"
                
                # 主要行业
                top_industry = analysis.get('industry_distribution', [{}])[0] if analysis.get('industry_distribution') else {}
                if top_industry:
                    summary += f"- 主要行业: {top_industry.get('industry', '未知')} ({top_industry.get('percentage', 0):.0f}%)\n"
                summary += "\n"
        
        summary += f"\n---\n\n*生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*"
        
        return summary
    
    def start(self):
        """启动调度器"""
        # 添加默认任务
        self.add_data_collection_job()
        self.add_weekly_analysis_job()
        
        # 启动调度器
        self.scheduler.start()
        logger.info("任务调度器已启动")
        logger.info(f"已注册任务: {[job.id for job in self.scheduler.get_jobs()]}")
    
    def shutdown(self):
        """关闭调度器"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("任务调度器已关闭")
    
    def list_jobs(self) -> list:
        """列出所有任务"""
        jobs = []
        for job in self.scheduler.get_jobs():
            jobs.append({
                'id': job.id,
                'name': job.name,
                'next_run_time': job.next_run_time,
            })
        return jobs


# 全局调度器实例
scheduler_instance: Optional[TaskScheduler] = None


def get_scheduler() -> TaskScheduler:
    """获取调度器单例"""
    global scheduler_instance
    if scheduler_instance is None:
        scheduler_instance = TaskScheduler()
    return scheduler_instance
