"""
报告生成器模块 - 支持多种格式输出
"""
from typing import Dict, Any, Optional
from pathlib import Path
from datetime import datetime
from loguru import logger
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # 非GUI后端
import base64
from io import BytesIO

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False


class ReportGenerator:
    """报告生成器"""
    
    def __init__(self, output_dir: Optional[Path] = None):
        """
        初始化报告生成器
        
        Args:
            output_dir: 输出目录
        """
        if output_dir is None:
            from src.config import EXPORT_DIR
            output_dir = EXPORT_DIR
        
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_vendor_portrait_report(
        self, 
        analysis_data: Dict[str, Any],
        formats: list = ['html', 'markdown']
    ) -> Dict[str, str]:
        """
        生成厂商画像报告
        
        Args:
            analysis_data: 分析数据
            formats: 输出格式列表
            
        Returns:
            生成的文件路径字典
        """
        vendor_name = analysis_data.get('vendor_name', 'unknown')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        results = {}
        
        for fmt in formats:
            try:
                if fmt == 'html':
                    file_path = self._generate_html_vendor_report(analysis_data, vendor_name, timestamp)
                    results['html'] = str(file_path)
                elif fmt == 'markdown':
                    file_path = self._generate_markdown_vendor_report(analysis_data, vendor_name, timestamp)
                    results['markdown'] = str(file_path)
                elif fmt == 'excel':
                    file_path = self._generate_excel_vendor_report(analysis_data, vendor_name, timestamp)
                    results['excel'] = str(file_path)
            except Exception as e:
                logger.error(f"生成{fmt}报告失败: {e}")
        
        logger.info(f"厂商画像报告生成完成: {vendor_name}, 格式: {list(results.keys())}")
        return results
    
    def _generate_html_vendor_report(
        self, 
        data: Dict[str, Any], 
        vendor_name: str, 
        timestamp: str
    ) -> Path:
        """生成HTML厂商报告"""
        html_content = self._render_vendor_html(data)
        
        file_path = self.output_dir / f"vendor_portrait_{vendor_name}_{timestamp}.html"
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return file_path
    
    def _render_vendor_html(self, data: Dict[str, Any]) -> str:
        """渲染厂商HTML内容"""
        vendor_name = data.get('vendor_name', '未知')
        
        html = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>厂商画像分析报告 - {vendor_name}</title>
    <style>
        body {{
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background-color: white;
            padding: 40px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .header {{
            text-align: center;
            border-bottom: 3px solid #4CAF50;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }}
        .header h1 {{
            color: #2c3e50;
            margin: 0;
        }}
        .meta-info {{
            color: #7f8c8d;
            margin-top: 10px;
        }}
        .section {{
            margin-bottom: 30px;
        }}
        .section h2 {{
            color: #34495e;
            border-left: 4px solid #4CAF50;
            padding-left: 15px;
            margin-bottom: 15px;
        }}
        .metrics {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }}
        .metric-card {{
            background-color: #f8f9fa;
            padding: 20px;
            border-radius: 6px;
            text-align: center;
            border: 1px solid #e9ecef;
        }}
        .metric-value {{
            font-size: 28px;
            font-weight: bold;
            color: #4CAF50;
            margin: 10px 0;
        }}
        .metric-label {{
            color: #7f8c8d;
            font-size: 14px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 20px;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background-color: #4CAF50;
            color: white;
            font-weight: bold;
        }}
        tr:hover {{
            background-color: #f5f5f5;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #eee;
            color: #7f8c8d;
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>厂商画像分析报告</h1>
            <div class="meta-info">
                <p><strong>厂商名称：</strong>{vendor_name}</p>
                <p><strong>分析周期：</strong>最近 {data.get('period_days', 0)} 天</p>
                <p><strong>生成时间：</strong>{data.get('analysis_date', '')}</p>
            </div>
        </div>
        
        <div class="section">
            <h2>基础指标</h2>
            <div class="metrics">
                <div class="metric-card">
                    <div class="metric-label">中标订单数</div>
                    <div class="metric-value">{data.get('order_count', 0)}</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">中标总金额</div>
                    <div class="metric-value">¥{data.get('total_amount', 0):.2f}万</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">平均订单金额</div>
                    <div class="metric-value">¥{data.get('avg_amount', 0):.2f}万</div>
                </div>
            </div>
        </div>
        
        <div class="section">
            <h2>行业分布</h2>
            <table>
                <thead>
                    <tr>
                        <th>排名</th>
                        <th>行业</th>
                        <th>订单数</th>
                        <th>占比</th>
                    </tr>
                </thead>
                <tbody>
"""
        for idx, ind in enumerate(data.get('industry_distribution', [])[:10], 1):
            html += f"""
                    <tr>
                        <td>{idx}</td>
                        <td>{ind['industry']}</td>
                        <td>{ind['count']}</td>
                        <td>{ind['percentage']:.1f}%</td>
                    </tr>
"""
        
        html += """
                </tbody>
            </table>
        </div>
        
        <div class="section">
            <h2>地域分布</h2>
            <table>
                <thead>
                    <tr>
                        <th>排名</th>
                        <th>地区</th>
                        <th>订单数</th>
                        <th>占比</th>
                    </tr>
                </thead>
                <tbody>
"""
        for idx, reg in enumerate(data.get('regional_distribution', [])[:10], 1):
            html += f"""
                    <tr>
                        <td>{idx}</td>
                        <td>{reg['region']}</td>
                        <td>{reg['count']}</td>
                        <td>{reg['percentage']:.1f}%</td>
                    </tr>
"""
        
        html += f"""
                </tbody>
            </table>
        </div>
        
        <div class="section">
            <h2>采购方式分布</h2>
            <table>
                <thead>
                    <tr>
                        <th>采购方式</th>
                        <th>订单数</th>
                        <th>占比</th>
                    </tr>
                </thead>
                <tbody>
"""
        for proc_type in data.get('procurement_type_distribution', []):
            html += f"""
                    <tr>
                        <td>{proc_type['procurement_type']}</td>
                        <td>{proc_type['count']}</td>
                        <td>{proc_type['percentage']:.1f}%</td>
                    </tr>
"""
        
        html += f"""
                </tbody>
            </table>
        </div>
        
        <div class="section">
            <h2>订单规模分布</h2>
            <table>
                <thead>
                    <tr>
                        <th>金额区间</th>
                        <th>订单数</th>
                    </tr>
                </thead>
                <tbody>
"""
        for size, count in data.get('amount_distribution', {}).items():
            html += f"""
                    <tr>
                        <td>{size}</td>
                        <td>{count}</td>
                    </tr>
"""
        
        html += f"""
                </tbody>
            </table>
        </div>
        
        <div class="footer">
            <p>本报告由AI订单分析系统自动生成</p>
            <p>生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
    </div>
</body>
</html>
"""
        return html
    
    def _generate_markdown_vendor_report(
        self, 
        data: Dict[str, Any], 
        vendor_name: str, 
        timestamp: str
    ) -> Path:
        """生成Markdown厂商报告"""
        md_content = self._render_vendor_markdown(data)
        
        file_path = self.output_dir / f"vendor_portrait_{vendor_name}_{timestamp}.md"
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        return file_path
    
    def _render_vendor_markdown(self, data: Dict[str, Any]) -> str:
        """渲染厂商Markdown内容"""
        vendor_name = data.get('vendor_name', '未知')
        
        md = f"""# 厂商画像分析报告

## 基本信息

- **厂商名称**: {vendor_name}
- **分析周期**: 最近 {data.get('period_days', 0)} 天
- **生成时间**: {data.get('analysis_date', '')}

## 基础指标

| 指标 | 数值 |
|------|------|
| 中标订单数 | {data.get('order_count', 0)} |
| 中标总金额 | ¥{data.get('total_amount', 0):.2f} 万元 |
| 平均订单金额 | ¥{data.get('avg_amount', 0):.2f} 万元 |

## 行业分布

| 排名 | 行业 | 订单数 | 占比 |
|------|------|--------|------|
"""
        for idx, ind in enumerate(data.get('industry_distribution', [])[:10], 1):
            md += f"| {idx} | {ind['industry']} | {ind['count']} | {ind['percentage']:.1f}% |\n"
        
        md += "\n## 地域分布\n\n| 排名 | 地区 | 订单数 | 占比 |\n|------|------|--------|------|\n"
        for idx, reg in enumerate(data.get('regional_distribution', [])[:10], 1):
            md += f"| {idx} | {reg['region']} | {reg['count']} | {reg['percentage']:.1f}% |\n"
        
        md += "\n## 采购方式分布\n\n| 采购方式 | 订单数 | 占比 |\n|----------|--------|------|\n"
        for proc_type in data.get('procurement_type_distribution', []):
            md += f"| {proc_type['procurement_type']} | {proc_type['count']} | {proc_type['percentage']:.1f}% |\n"
        
        md += "\n## 订单规模分布\n\n| 金额区间 | 订单数 |\n|----------|--------|\n"
        for size, count in data.get('amount_distribution', {}).items():
            md += f"| {size} | {count} |\n"
        
        md += f"\n---\n\n*本报告由AI订单分析系统自动生成*  \n生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        return md
    
    def _generate_excel_vendor_report(
        self, 
        data: Dict[str, Any], 
        vendor_name: str, 
        timestamp: str
    ) -> Path:
        """生成Excel厂商报告"""
        import pandas as pd
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill
        
        file_path = self.output_dir / f"vendor_portrait_{vendor_name}_{timestamp}.xlsx"
        
        with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
            # 基础指标
            metrics_df = pd.DataFrame([
                {'指标': '中标订单数', '数值': data.get('order_count', 0)},
                {'指标': '中标总金额（万元）', '数值': round(data.get('total_amount', 0), 2)},
                {'指标': '平均订单金额（万元）', '数值': round(data.get('avg_amount', 0), 2)},
            ])
            metrics_df.to_excel(writer, sheet_name='基础指标', index=False)
            
            # 行业分布
            if data.get('industry_distribution'):
                industry_df = pd.DataFrame(data['industry_distribution'][:10])
                industry_df.insert(0, '排名', range(1, len(industry_df) + 1))
                industry_df.to_excel(writer, sheet_name='行业分布', index=False)
            
            # 地域分布
            if data.get('regional_distribution'):
                region_df = pd.DataFrame(data['regional_distribution'][:10])
                region_df.insert(0, '排名', range(1, len(region_df) + 1))
                region_df.to_excel(writer, sheet_name='地域分布', index=False)
            
            # 采购方式分布
            if data.get('procurement_type_distribution'):
                proc_df = pd.DataFrame(data['procurement_type_distribution'])
                proc_df.to_excel(writer, sheet_name='采购方式', index=False)
            
            # 订单规模分布
            if data.get('amount_distribution'):
                size_df = pd.DataFrame(list(data['amount_distribution'].items()), columns=['金额区间', '订单数'])
                size_df.to_excel(writer, sheet_name='订单规模', index=False)
        
        return file_path
    
    def create_simple_summary(self, data: Dict[str, Any]) -> str:
        """
        创建精简摘要
        
        Args:
            data: 分析数据
            
        Returns:
            摘要文本
        """
        if 'vendor_name' in data:
            return self._create_vendor_summary(data)
        elif 'industry' in data:
            return self._create_industry_summary(data)
        elif 'monthly_trends' in data:
            return self._create_trend_summary(data)
        else:
            return "未知的数据类型"
    
    def _create_vendor_summary(self, data: Dict[str, Any]) -> str:
        """创建厂商摘要"""
        vendor_name = data.get('vendor_name', '未知')
        
        # 找出最强的行业
        top_industry = data.get('industry_distribution', [{}])[0] if data.get('industry_distribution') else {}
        
        # 找出最强的地区
        top_region = data.get('regional_distribution', [{}])[0] if data.get('regional_distribution') else {}
        
        summary = f"""
## 厂商摘要: {vendor_name}

📊 **核心指标**
- 中标订单: {data.get('order_count', 0)} 单
- 中标金额: ¥{data.get('total_amount', 0):.0f} 万元
- 平均金额: ¥{data.get('avg_amount', 0):.0f} 万元

🏭 **专注领域**
- 主要行业: {top_industry.get('industry', '未知')} ({top_industry.get('percentage', 0):.0f}%)
- 主要地区: {top_region.get('region', '未知')} ({top_region.get('percentage', 0):.0f}%)

💡 **核心竞争力**
- 在 {top_industry.get('industry', '未知')} 行业具有明显优势
- {top_region.get('region', '未知')} 区域市场渗透率高
"""
        return summary
    
    def _create_industry_summary(self, data: Dict[str, Any]) -> str:
        """创建行业摘要"""
        industry = data.get('industry', '未知')
        competition_level = data.get('competition_level', '未知')
        
        # 前三名厂商
        top3 = data.get('vendor_ranking', [])[:3]
        
        summary = f"""
## 行业摘要: {industry}

📈 **市场概况**
- 市场规模: ¥{data.get('total_market_amount', 0):.0f} 万元
- 竞争强度: {competition_level}
- HHI指数: {data.get('hhi_index', 0):.0f}

🏆 **TOP3厂商**
"""
        for idx, vendor in enumerate(top3, 1):
            summary += f"{idx}. {vendor['name']} (份额: {vendor['market_share']:.1f}%)\n"
        
        return summary
    
    def _create_trend_summary(self, data: Dict[str, Any]) -> str:
        """创建趋势摘要"""
        growth_rate = data.get('amount_growth_rate', 0)
        
        # 最新月份
        latest = data.get('monthly_trends', [])[-1] if data.get('monthly_trends') else {}
        
        summary = f"""
## 市场趋势摘要

📊 **整体趋势**
- 增长率: {growth_rate:+.1f}%
"""
        
        if growth_rate > 10:
            summary += "- 市场快速增长 🚀\n"
        elif growth_rate > 0:
            summary += "- 市场稳步增长 📈\n"
        elif growth_rate > -10:
            summary += "- 市场略有下降 📉\n"
        else:
            summary += "- 市场大幅萎缩 ⚠️\n"
        
        summary += f"\n📅 **最新数据（{latest.get('month', '未知')}）**\n"
        summary += f"- 订单数: {latest.get('order_count', 0)}\n"
        summary += f"- 金额: ¥{latest.get('total_amount', 0):.0f} 万元\n"
        
        return summary
