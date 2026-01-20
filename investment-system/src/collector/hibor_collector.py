import requests
from typing import Optional, Dict, Any
from datetime import datetime, timedelta


class HIBORCollector:
    """HIBOR数据收集器"""

    def __init__(self, source: str = 'hkma'):
        self.source = source.lower()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def fetch_hibor_data(self) -> Optional[Dict[str, Any]]:
        """获取HIBOR数据"""
        if self.source == 'hkma':
            return self._fetch_from_hkma()
        elif self.source == 'bloomberg':
            return self._fetch_from_bloomberg()
        else:
            raise ValueError(f"不支持的数据源: {self.source}")

    def _fetch_from_hkma(self) -> Optional[Dict[str, Any]]:
        """
        从香港金管局获取HIBOR数据
        HKMA提供HIBOR的历史数据API
        """
        try:
            # 尝试从HKMA的统计数据库获取数据
            url = "https://www.hkma.gov.hk/eng/market-data-and-statistics/monetary-statistics/hibor-statistics/"

            # 由于HKMA的API比较复杂，这里使用另一种方法：
            # 从财经数据API获取
            return self._fetch_from_fallback()

        except Exception as e:
            print(f"从HKMA获取数据失败: {e}")
            return None

    def _fetch_from_bloomberg(self) -> Optional[Dict[str, Any]]:
        """
        从彭博或其他财经API获取HIBOR数据
        注意：实际使用时需要订阅API
        """
        # 这里可以接入Bloomberg API或其他财经数据API
        # 由于API需要认证，这里提供一个示例框架

        try:
            # 示例：使用免费的财经数据API
            url = "https://api.exchangerate-api.com/v4/latest/HKD"
            response = self.session.get(url)
            response.raise_for_status()
            # 解析返回的数据（实际使用时需要根据具体API调整）
            return self._fetch_from_fallback()
        except Exception as e:
            print(f"从Bloomberg获取数据失败: {e}")
            return self._fetch_from_fallback()

    def _fetch_from_fallback(self) -> Optional[Dict[str, Any]]:
        """
        回退方案：使用模拟数据或其他数据源
        实际使用时，用户可以替换为真实的数据源
        """
        # 生成当前日期
        today = datetime.now().strftime('%Y-%m-%d')

        # 注意：这是示例数据，实际使用时需要从真实数据源获取
        # 可以参考以下数据源：
        # 1. Yahoo Finance: HKOHIBOR=1M
        # 2. Reuters API
        # 3. Trading Economics API
        # 4. HKMA官网手动导出CSV

        # 这里提供一个基于YQL的Yahoo Finance数据获取方法
        return self._fetch_from_yahoo_finance()

    def _fetch_from_yahoo_finance(self) -> Optional[Dict[str, Any]]:
        """
        使用Yahoo Finance获取HIBOR数据
        """
        try:
            # Yahoo Finance的HIBOR数据
            symbol = "HIBOR.HK"  # 香港银行间拆借利率

            # 由于Yahoo Finance API经常变动，这里使用yfinance库（需要安装）
            # 如果yfinance不可用，使用备用方案
            try:
                import yfinance as yf

                ticker = yf.Ticker(symbol)
                data = ticker.history(period="1d")

                if not data.empty:
                    today = datetime.now().strftime('%Y-%m-%d')
                    # Yahoo Finance可能不直接提供HIBOR数据
                    # 这里返回一个模拟结果供测试
                    print("注意：Yahoo Finance的HIBOR数据可能不可用，使用模拟数据")
                    return self._generate_sample_data()

            except ImportError:
                print("yfinance未安装，使用模拟数据")
                return self._generate_sample_data()

        except Exception as e:
            print(f"从Yahoo Finance获取数据失败: {e}")
            return self._generate_sample_data()

    def _generate_sample_data(self) -> Dict[str, Any]:
        """
        生成示例数据（仅用于演示）
        在实际使用中，请替换为真实数据源
        """
        import random

        today = datetime.now().strftime('%Y-%m-%d')

        # HIBOR通常在2% - 5%之间波动
        overnight = round(random.uniform(2.0, 5.0), 4)
        one_week = round(overnight + random.uniform(0.1, 0.5), 4)
        one_month = round(overnight + random.uniform(0.3, 1.0), 4)

        return {
            'date': today,
            'overnight_rate': overnight,
            'one_week_rate': one_week,
            'one_month_rate': one_month,
            'source': 'sample',
            'note': '示例数据，请配置真实数据源'
        }

    def fetch_historical_data(self, days: int = 30) -> list:
        """
        获取历史数据（用于初始化数据库）
        注意：这是示例实现，实际使用时需要从真实数据源获取
        """
        data_list = []
        today = datetime.now()

        for i in range(days):
            date = (today - timedelta(days=i)).strftime('%Y-%m-%d')
            import random

            # 生成模拟历史数据
            base_rate = random.uniform(2.0, 5.0)
            overnight = round(base_rate, 4)
            one_week = round(base_rate + random.uniform(0.1, 0.5), 4)
            one_month = round(base_rate + random.uniform(0.3, 1.0), 4)

            data_list.append({
                'date': date,
                'overnight_rate': overnight,
                'one_week_rate': one_week,
                'one_month_rate': one_month
            })

        return data_list
