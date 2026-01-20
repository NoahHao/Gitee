from typing import Dict, Any, Optional
from datetime import datetime


class DecisionEngine:
    """投资决策引擎"""

    def __init__(self, ma_window: int = 30, condition: str = 'greater_than'):
        """
        初始化决策引擎

        Args:
            ma_window: 移动平均线窗口期
            condition: 决策条件 ('greater_than' 或 'less_than')
        """
        self.ma_window = ma_window
        self.condition = condition

    def analyze(self, current_value: float, ma_value: float) -> Dict[str, Any]:
        """
        分析当前值与MA值的关系，生成投资结论

        Args:
            current_value: 当前HIBOR值
            ma_value: 移动平均值

        Returns:
            决策结果字典
        """
        # 判断是否满足条件
        signal = self._check_condition(current_value, ma_value)

        # 生成结论
        conclusion = self._generate_conclusion(signal, current_value, ma_value)

        return {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'current_value': current_value,
            'ma_value': ma_value,
            'ma_window': self.ma_window,
            'signal': signal,
            'conclusion': conclusion,
            'recommendation': self._get_recommendation(signal)
        }

    def _check_condition(self, current_value: float, ma_value: float) -> str:
        """
        检查是否满足决策条件

        Returns:
            'buy' (做多) 或 'hold' (持有/观望)
        """
        if self.condition == 'greater_than':
            if current_value > ma_value:
                return 'buy'
            else:
                return 'hold'
        elif self.condition == 'less_than':
            if current_value < ma_value:
                return 'buy'
            else:
                return 'hold'
        else:
            raise ValueError(f"不支持的决策条件: {self.condition}")

    def _generate_conclusion(self, signal: str, current_value: float,
                             ma_value: float) -> str:
        """
        生成投资结论

        Args:
            signal: 信号类型 ('buy' 或 'hold')
            current_value: 当前值
            ma_value: 移动平均值

        Returns:
            结论文本
        """
        if signal == 'buy':
            diff = current_value - ma_value
            diff_pct = (diff / ma_value) * 100

            return (f"做多港股 - 当前HIBOR({current_value:.4f}%) "
                    f"高于{self.ma_window}日均值({ma_value:.4f}%) "
                    f"[+{diff:.4f}%, +{diff_pct:.2f}%]")
        else:
            diff = current_value - ma_value
            diff_pct = (diff / ma_value) * 100

            if diff > 0:
                return (f"观望 - 当前HIBOR({current_value:.4f}%) "
                        f"略高于{self.ma_window}日均值({ma_value:.4f}%) "
                        f"[+{diff:.4f}%, +{diff_pct:.2f}%]")
            else:
                return (f"观望 - 当前HIBOR({current_value:.4f}%) "
                        f"低于{self.ma_window}日均值({ma_value:.4f}%) "
                        f"[{diff:.4f}%, {diff_pct:.2f}%]")

    def _get_recommendation(self, signal: str) -> str:
        """
        获取投资建议

        Args:
            signal: 信号类型

        Returns:
            建议文本
        """
        if signal == 'buy':
            return "做多港股"
        else:
            return "保持观望"

    def validate_data(self, current_value: Optional[float],
                      ma_value: Optional[float]) -> bool:
        """
        验证数据有效性

        Args:
            current_value: 当前值
            ma_value: 移动平均值

        Returns:
            是否有效
        """
        if current_value is None or ma_value is None:
            return False

        if current_value < 0 or ma_value < 0:
            return False

        return True
