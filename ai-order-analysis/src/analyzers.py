"""
竞争分析模块 - 分析厂商竞争态势
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from loguru import logger

from src.database import DatabaseHandler


class CompetitionAnalyzer:
    """竞争分析器"""
    
    def __init__(self, database_url: str):
        self.db_handler = DatabaseHandler(database_url)
    
    def analyze_vendor_portrait(self, vendor_name: str, days: int = 365) -> Dict[str, Any]:
        """
        分析厂商画像
        
        Args:
            vendor_name: 厂商名称
            days: 分析最近多少天的数据
            
        Returns:
            厂商画像数据
        """
        logger.info(f"开始分析厂商画像: {vendor_name}")
        
        # 获取厂商订单
        orders = self.db_handler.get_vendor_orders(vendor_name, days)
        
        if not orders:
            logger.warning(f"未找到厂商 {vendor_name} 的订单数据")
            return {}
        
        # 计算各项指标
        portrait = {
            'vendor_name': vendor_name,
            'period_days': days,
            'analysis_date': datetime.now(),
            
            # 基础指标
            'order_count': len(orders),
            'total_amount': sum(o['contract_amount'] for o in orders if o['contract_amount']),
            'avg_amount': 0,
            
            # 行业分布
            'industry_distribution': self._calculate_industry_distribution(orders),
            
            # 地域分布
            'regional_distribution': self._calculate_regional_distribution(orders),
            
            # 采购方式分布
            'procurement_type_distribution': self._calculate_procurement_type_distribution(orders),
            
            # 订单规模分布
            'amount_distribution': self._calculate_amount_distribution(orders),
        }
        
        # 计算平均金额
        valid_amounts = [o['contract_amount'] for o in orders if o['contract_amount']]
        if valid_amounts:
            portrait['avg_amount'] = sum(valid_amounts) / len(valid_amounts)
        
        logger.info(f"厂商画像分析完成: {vendor_name}")
        return portrait
    
    def analyze_industry_competition(self, industry: str, days: int = 365) -> Dict[str, Any]:
        """
        分析行业竞争格局
        
        Args:
            industry: 行业名称
            days: 分析最近多少天的数据
            
        Returns:
            行业竞争分析数据
        """
        logger.info(f"开始分析行业竞争: {industry}")
        
        # 获取行业前10厂商
        top_vendors = self.db_handler.get_top_vendors(limit=10, days=days, industry=industry)
        
        if not top_vendors:
            logger.warning(f"未找到行业 {industry} 的竞争数据")
            return {}
        
        # 计算市场份额
        total_amount = sum(v['total_amount'] for v in top_vendors)
        
        competition_analysis = {
            'industry': industry,
            'period_days': days,
            'analysis_date': datetime.now(),
            
            # 市场规模
            'total_market_amount': total_amount,
            
            # 厂商排名
            'vendor_ranking': [],
            
            # 市场集中度（HHI指数）
            'hhi_index': 0,
            
            # 竞争强度
            'competition_level': self._evaluate_competition_level(top_vendors, total_amount),
        }
        
        # 添加厂商排名和计算HHI
        for vendor in top_vendors:
            market_share = vendor['total_amount'] / total_amount if total_amount > 0 else 0
            vendor['market_share'] = round(market_share * 100, 2)
            competition_analysis['vendor_ranking'].append(vendor)
            competition_analysis['hhi_index'] += (market_share * 100) ** 2
        
        logger.info(f"行业竞争分析完成: {industry}")
        return competition_analysis
    
    def analyze_market_trends(self, days: int = 90) -> Dict[str, Any]:
        """
        分析市场趋势
        
        Args:
            days: 分析最近多少天的数据
            
        Returns:
            市场趋势分析数据
        """
        logger.info(f"开始分析市场趋势，最近 {days} 天")
        
        from datetime import timedelta
        import calendar
        
        # 获取订单数据
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        orders = self.db_handler.get_orders_by_date_range(start_date, end_date)
        
        if not orders:
            logger.warning("未找到市场趋势数据")
            return {}
        
        # 按月分组
        monthly_data = {}
        for order in orders:
            if not order.publish_date:
                continue
            
            month_key = f"{order.publish_date.year}-{order.publish_date.month:02d}"
            
            if month_key not in monthly_data:
                monthly_data[month_key] = {
                    'month': month_key,
                    'order_count': 0,
                    'total_amount': 0,
                    'industry_count': {},
                }
            
            monthly_data[month_key]['order_count'] += 1
            
            if order.contract_amount:
                monthly_data[month_key]['total_amount'] += float(order.contract_amount)
            
            if order.industry:
                if order.industry not in monthly_data[month_key]['industry_count']:
                    monthly_data[month_key]['industry_count'][order.industry] = 0
                monthly_data[month_key]['industry_count'][order.industry] += 1
        
        # 按月份排序
        trend_analysis = {
            'period_days': days,
            'start_date': start_date,
            'end_date': end_date,
            'monthly_trends': sorted(monthly_data.values(), key=lambda x: x['month']),
        }
        
        # 计算增长率
        if len(trend_analysis['monthly_trends']) >= 2:
            last_month = trend_analysis['monthly_trends'][-1]
            prev_month = trend_analysis['monthly_trends'][-2]
            
            if prev_month['total_amount'] > 0:
                trend_analysis['amount_growth_rate'] = round(
                    ((last_month['total_amount'] - prev_month['total_amount']) / prev_month['total_amount']) * 100,
                    2
                )
            else:
                trend_analysis['amount_growth_rate'] = 0
        
        logger.info("市场趋势分析完成")
        return trend_analysis
    
    def _calculate_industry_distribution(self, orders: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """计算行业分布"""
        industry_count = {}
        
        for order in orders:
            industry = order.get('industry', '其他')
            if industry not in industry_count:
                industry_count[industry] = 0
            industry_count[industry] += 1
        
        # 转换为百分比
        total = len(orders)
        distribution = []
        for industry, count in industry_count.items():
            distribution.append({
                'industry': industry,
                'count': count,
                'percentage': round(count / total * 100, 2) if total > 0 else 0
            })
        
        # 按数量排序
        distribution.sort(key=lambda x: x['count'], reverse=True)
        return distribution
    
    def _calculate_regional_distribution(self, orders: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """计算地域分布"""
        region_count = {}
        
        for order in orders:
            region = order.get('region', '其他')
            if region not in region_count:
                region_count[region] = 0
            region_count[region] += 1
        
        total = len(orders)
        distribution = []
        for region, count in region_count.items():
            distribution.append({
                'region': region,
                'count': count,
                'percentage': round(count / total * 100, 2) if total > 0 else 0
            })
        
        distribution.sort(key=lambda x: x['count'], reverse=True)
        return distribution
    
    def _calculate_procurement_type_distribution(self, orders: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """计算采购方式分布"""
        type_count = {}
        
        for order in orders:
            procurement_type = order.get('procurement_type', '未知')
            if procurement_type not in type_count:
                type_count[procurement_type] = 0
            type_count[procurement_type] += 1
        
        total = len(orders)
        distribution = []
        for proc_type, count in type_count.items():
            distribution.append({
                'procurement_type': proc_type,
                'count': count,
                'percentage': round(count / total * 100, 2) if total > 0 else 0
            })
        
        distribution.sort(key=lambda x: x['count'], reverse=True)
        return distribution
    
    def _calculate_amount_distribution(self, orders: List[Dict[str, Any]]) -> Dict[str, int]:
        """计算订单规模分布"""
        distribution = {
            '0-100万': 0,
            '100-500万': 0,
            '500-1000万': 0,
            '1000-5000万': 0,
            '5000万以上': 0,
        }
        
        for order in orders:
            amount = order.get('contract_amount', 0)
            if amount is None:
                continue
            
            if amount < 100:
                distribution['0-100万'] += 1
            elif amount < 500:
                distribution['100-500万'] += 1
            elif amount < 1000:
                distribution['500-1000万'] += 1
            elif amount < 5000:
                distribution['1000-5000万'] += 1
            else:
                distribution['5000万以上'] += 1
        
        return distribution
    
    def _evaluate_competition_level(self, vendors: List[Dict[str, Any]], total_amount: float) -> str:
        """评估竞争强度"""
        if not vendors or total_amount == 0:
            return "未知"
        
        # 计算前3名厂商的市场份额
        top3_share = sum(v['total_amount'] for v in vendors[:3]) / total_amount
        
        # HHI指数
        hhi = sum((v['total_amount'] / total_amount * 100) ** 2 for v in vendors)
        
        if hhi > 2500:
            return "高度集中（垄断型）"
        elif hhi > 1500:
            return "高度集中（寡头型）"
        elif top3_share > 70:
            return "中度集中"
        else:
            return "竞争激烈"
