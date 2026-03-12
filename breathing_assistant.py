import sys
import math
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                                QHBoxLayout, QPushButton, QLabel, QSlider, QComboBox)
from PySide6.QtCore import Qt, QTimer, QElapsedTimer, Signal
from PySide6.QtGui import QPainter, QColor, QRadialGradient, QFont, QPen, QBrush


class BreathingCircle(QWidget):
    """呼吸动画圆圈组件"""
    breathing_started = Signal()  # 准备阶段结束，正式开始呼吸时发出
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(400, 400)
        self.setMaximumSize(600, 600)
        
        # 动画参数
        self.current_scale = 0.5  # 当前缩放比例（0.5 = 休息大小）
        self.target_scale = 0.5
        self.phase = "ready"  # ready, preparing, inhale, hold, exhale, hold_empty
        self.phase_progress = 0.0  # 当前阶段进度 0-1
        
        # 颜色和效果
        self.base_color = QColor(100, 200, 255)
        self.inhale_color = QColor(100, 220, 150)  # 柔和绿色
        self.exhale_color = QColor(240, 150, 130)  # 柔和红色/橙色
        self.hold_color = QColor(255, 210, 100)    # 柔和黄色
        
        # 动画定时器
        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self.update_animation)
        
        # 计时器
        self.elapsed_timer = QElapsedTimer()
        self.current_phase_duration = 0  # 当前阶段持续时间（毫秒）
        self.accumulated_time = 0  # 当前阶段已过去的时间
        self.running = False  # 避免首次绘制时 AttributeError，确保 painter.end() 能执行
        
        # 准备阶段闪烁
        self.preparing = False
        self.blink_visible = True
        self.prepare_timer = QTimer(self)
        self.prepare_timer.timeout.connect(self.on_prepare_timeout)
        self.blink_timer = QTimer(self)
        self.blink_timer.timeout.connect(self.toggle_blink)
        
    def start_preparing(self, pattern):
        """开始准备阶段（2秒闪烁）"""
        self.pattern = pattern
        self.preparing = True
        self.phase = "preparing"
        self.blink_visible = True
        self.blink_timer.start(300)  # 每300毫秒切换一次闪烁状态
        self.prepare_timer.start(2000)  # 2秒后进入正式呼吸
        self.update()
        
    def toggle_blink(self):
        """切换闪烁状态"""
        self.blink_visible = not self.blink_visible
        self.update()
        
    def on_prepare_timeout(self):
        """准备阶段结束，开始正式呼吸"""
        self.prepare_timer.stop()
        self.blink_timer.stop()
        self.preparing = False
        self.blink_visible = True
        self.start_animation()
        self.breathing_started.emit()
        
    def start_animation(self):
        """开始呼吸动画"""
        # pattern已经在start_preparing中设置
        self.current_step = 0
        self.phase_progress = 0.0
        self.running = True
        self.accumulated_time = 0
        
        # 初始化第一阶段
        step = self.pattern[0]
        self.phase = step[0]
        self.current_phase_duration = step[1] * 1000  # 转换为毫秒
        self.target_scale = step[2]
        
        self.elapsed_timer.start()
        self.animation_timer.start(16)  # ~60fps
        
    def stop_animation(self):
        """停止动画"""
        self.running = False
        self.preparing = False
        self.animation_timer.stop()
        self.prepare_timer.stop()
        self.blink_timer.stop()
        self.phase = "ready"
        self.current_scale = 0.5
        self.blink_visible = True
        self.update()
        
    def update_animation(self):
        """更新动画状态 - 基于真实时间"""
        if not self.running:
            return
        
        # 获取经过的时间（毫秒）
        delta_time = self.elapsed_timer.elapsed()
        self.elapsed_timer.restart()
        
        self.accumulated_time += delta_time
        
        # 检查是否需要进入下一阶段
        if self.accumulated_time >= self.current_phase_duration:
            self.accumulated_time = 0
            self.current_step = (self.current_step + 1) % len(self.pattern)
            
            # 设置新阶段
            step = self.pattern[self.current_step]
            self.phase = step[0]
            self.current_phase_duration = step[1] * 1000  # 转换为毫秒
            self.target_scale = step[2]
        
        # 计算当前阶段进度 (0-1)
        self.phase_progress = self.accumulated_time / self.current_phase_duration
        
        # 获取上一阶段的缩放值作为起点
        prev_step_index = (self.current_step - 1) % len(self.pattern)
        prev_scale = self.pattern[prev_step_index][2]
        
        # 平滑插值 (ease-in-out)
        t = self.phase_progress
        t = t * t * (3 - 2 * t)  # smoothstep
        self.current_scale = prev_scale + (self.target_scale - prev_scale) * t
        
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        try:
            painter.setRenderHint(QPainter.Antialiasing)
            
            center = self.rect().center()
            base_radius = min(self.width(), self.height()) * 0.35
            
            # 根据阶段选择颜色
            if self.phase == "inhale":
                color = self.inhale_color
                status_text = "吸气"
                instruction = "用鼻子缓慢吸气..."
                sub_text = f"{self.pattern[self.current_step][1]}秒"
            elif self.phase == "hold":
                color = self.hold_color
                status_text = "屏息"
                instruction = "保持住，不要动..."
                sub_text = f"{self.pattern[self.current_step][1]}秒"
            elif self.phase == "exhale":
                color = self.exhale_color
                status_text = "呼气"
                instruction = "用嘴巴缓慢呼气..."
                sub_text = f"{self.pattern[self.current_step][1]}秒"
            elif self.phase == "hold_empty":
                color = self.hold_color
                status_text = "屏息"
                instruction = "保持空虚状态..."
                sub_text = f"{self.pattern[self.current_step][1]}秒"
            elif self.phase == "preparing":
                color = self.base_color
                status_text = "准备" if self.blink_visible else ""
                instruction = "即将开始..."
                sub_text = ""
            else:
                color = self.base_color
                status_text = "准备"
                instruction = "点击开始按钮"
                sub_text = ""
                
            # 计算动态半径
            radius = base_radius * self.current_scale
            
            # 绘制外圈光晕（多层）
            for i in range(3):
                alpha = 25 - i * 8
                glow_radius = radius * (1.08 + i * 0.12)
                glow_color = QColor(color)
                glow_color.setAlpha(alpha)
                painter.setBrush(QBrush(glow_color))
                painter.setPen(Qt.NoPen)
                painter.drawEllipse(center, glow_radius, glow_radius)
            
            # 绘制主圆渐变
            gradient = QRadialGradient(center, radius)
            gradient.setColorAt(0, color.lighter(130))
            gradient.setColorAt(0.6, color)
            gradient.setColorAt(1, color.darker(110))
            
            painter.setBrush(QBrush(gradient))
            painter.setPen(QPen(color.darker(120), 3))
            painter.drawEllipse(center, radius, radius)
            
            # 绘制进度环
            if self.running:
                pen = QPen(QColor(255, 255, 255, 180), 4)
                painter.setPen(pen)
                painter.setBrush(Qt.NoBrush)
                # 绘制进度弧
                start_angle = 90 * 16  # 从顶部开始
                span_angle = -self.phase_progress * 360 * 16
                progress_radius = radius * 0.85
                painter.drawArc(int(center.x() - progress_radius), 
                              int(center.y() - progress_radius),
                              int(progress_radius * 2), int(progress_radius * 2),
                              start_angle, span_angle)
            
            # 绘制状态文字
            painter.setPen(QPen(QColor(50, 50, 50)))
            font = QFont("Microsoft YaHei", 28, QFont.Bold)
            painter.setFont(font)
            
            # 主状态文字
            painter.drawText(self.rect().adjusted(0, -30, 0, 0), 
                            Qt.AlignCenter, status_text)
            
            # 秒数显示
            if sub_text:
                font.setPointSize(16)
                painter.setFont(font)
                painter.setPen(QPen(QColor(100, 100, 100)))
                painter.drawText(self.rect().adjusted(0, 20, 0, 0), 
                               Qt.AlignCenter, sub_text)
            
            # 绘制底部提示文字
            font.setPointSize(13)
            font.setBold(False)
            painter.setFont(font)
            painter.setPen(QPen(QColor(80, 80, 80)))
            text_rect = self.rect().adjusted(0, 80, 0, -20)
            painter.drawText(text_rect, Qt.AlignCenter | Qt.AlignBottom, instruction)
        finally:
            painter.end()


class BreathingAssistant(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("深呼吸辅助工具")
        self.setMinimumSize(500, 700)
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # 标题
        title = QLabel("🫁 深呼吸辅助工具")
        title.setAlignment(Qt.AlignCenter)
        title_font = QFont("Microsoft YaHei", 20, QFont.Bold)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # 呼吸圆圈
        self.circle = BreathingCircle()
        self.circle.breathing_started.connect(self.on_breathing_started)
        layout.addWidget(self.circle, alignment=Qt.AlignCenter)
        
        # 模式选择
        mode_layout = QHBoxLayout()
        mode_label = QLabel("呼吸模式:")
        mode_label.setStyleSheet("font-size: 14px; color: #2c3e50;")
        self.mode_combo = QComboBox()
        self.mode_combo.addItems([
            "4-7-8 镇静呼吸 (19秒/周期)", 
            "盒式呼吸 4-4-4-4 (16秒/周期)", 
            "共振呼吸 5-5 (10秒/周期)",
            "放松呼吸 6-2-8 (16秒/周期)"
        ])
        self.mode_combo.setMinimumHeight(35)
        self.mode_combo.currentIndexChanged.connect(self.on_mode_changed)
        mode_layout.addWidget(mode_label)
        mode_layout.addWidget(self.mode_combo, stretch=1)
        layout.addLayout(mode_layout)
        
        # 控制按钮
        button_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("▶ 开始练习")
        self.start_btn.setMinimumHeight(55)
        self.start_btn.setCursor(Qt.PointingHandCursor)
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #5CB85C;
                color: white;
                border-radius: 27px;
                font-size: 16px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover { background-color: #4CAE4C; }
            QPushButton:pressed { background-color: #449D44; }
            QPushButton:disabled { background-color: #cccccc; }
        """)
        self.start_btn.clicked.connect(self.start_breathing)
        
        self.stop_btn = QPushButton("⏹ 停止")
        self.stop_btn.setMinimumHeight(55)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setCursor(Qt.PointingHandCursor)
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #D9534F;
                color: white;
                border-radius: 27px;
                font-size: 16px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover { background-color: #C9302C; }
            QPushButton:pressed { background-color: #AC2925; }
            QPushButton:disabled { background-color: #cccccc; }
        """)
        self.stop_btn.clicked.connect(self.stop_breathing)
        
        button_layout.addWidget(self.start_btn)
        button_layout.addSpacing(15)
        button_layout.addWidget(self.stop_btn)
        layout.addLayout(button_layout)
        
        # 说明文字
        self.info_label = QLabel(self.get_mode_description(0))
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setWordWrap(True)
        self.info_label.setStyleSheet("""
            QLabel {
                color: #555;
                font-size: 13px;
                padding: 15px;
                background-color: #f8f9fa;
                border-radius: 12px;
                border: 1px solid #e9ecef;
                line-height: 1.5;
            }
        """)
        layout.addWidget(self.info_label)
        
        # 统计信息
        self.stats_label = QLabel("准备开始...")
        self.stats_label.setAlignment(Qt.AlignCenter)
        self.stats_label.setStyleSheet("""
            QLabel {
                color: #888; 
                font-size: 12px;
                padding: 5px;
            }
        """)
        layout.addWidget(self.stats_label)
        
        # 当前模式
        self.current_pattern = self.get_pattern(0)
        
    def get_pattern(self, mode_index):
        """获取呼吸模式 (阶段名称, 持续时间秒, 目标缩放)"""
        # 缩放: 0.5=休息, 1.0=最大吸气
        patterns = [
            # 4-7-8 镇静呼吸
            [("inhale", 4, 1.0), ("hold", 7, 1.0), ("exhale", 8, 0.5)],
            # 盒式呼吸
            [("inhale", 4, 1.0), ("hold", 4, 1.0), ("exhale", 4, 0.5), ("hold_empty", 4, 0.5)],
            # 共振呼吸 5-5
            [("inhale", 5, 1.0), ("exhale", 5, 0.5)],
            # 放松呼吸 6-2-8（吸气6，屏息2，呼气8）
            [("inhale", 6, 1.0), ("hold", 2, 1.0), ("exhale", 8, 0.5)],
        ]
        return patterns[mode_index]
    
    def get_mode_description(self, mode_index):
        descriptions = [
            "🌙 <b>4-7-8 镇静呼吸</b> — 19秒/周期<br>"
            "吸气4秒 → 屏息7秒 → 呼气8秒<br>"
            "适合睡前放松，快速缓解焦虑，呼气时间长触发副交感神经",
            
            "📦 <b>盒式呼吸</b> — 16秒/周期<br>"
            "吸气4秒 → 屏息4秒 → 呼气4秒 → 空肺屏息4秒<br>"
            "提高专注力和心理稳定性，海豹突击队常用技巧",
            
            "🎵 <b>共振呼吸</b> — 10秒/周期<br>"
            "吸气5秒 → 呼气5秒<br>"
            "日常调节最佳，改善心率变异性，可持续长时间练习",
            
            "🌊 <b>放松呼吸</b> — 16秒/周期<br>"
            "吸气6秒 → 屏息2秒 → 呼气8秒<br>"
            "更温和的版本，适合初学者，强调充分呼气释放压力"
        ]
        return descriptions[mode_index]
        
    def on_mode_changed(self, index):
        self.current_pattern = self.get_pattern(index)
        self.info_label.setText(self.get_mode_description(index))
        
    def start_breathing(self):
        self.circle.start_preparing(self.current_pattern)
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.mode_combo.setEnabled(False)
        
        # 计算周期总时长
        total_time = sum(step[1] for step in self.current_pattern)
        self.stats_label.setText(f"准备中... 周期时长: {total_time}秒")
        
    def on_breathing_started(self):
        """准备阶段结束，正式开始呼吸"""
        total_time = sum(step[1] for step in self.current_pattern)
        self.stats_label.setText(f"呼吸练习进行中... 周期时长: {total_time}秒")
        
    def stop_breathing(self):
        self.circle.stop_animation()
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.mode_combo.setEnabled(True)
        self.stats_label.setText("已停止，准备开始...")
        
    def closeEvent(self, event):
        self.circle.stop_animation()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # 设置应用样式
    app.setStyle("Fusion")
    
    # 设置全局字体
    font = QFont("Microsoft YaHei", 10)
    app.setFont(font)
    
    # 设置样式表
    app.setStyleSheet("""
        QMainWindow {
            background-color: #ffffff;
        }
        QComboBox {
            padding: 8px;
            border: 2px solid #ddd;
            border-radius: 8px;
            background-color: white;
            color: #2c3e50;
        }
        QComboBox QAbstractItemView {
            background-color: white;
            color: #2c3e50;
        }
        QComboBox:hover {
            border-color: #5CB85C;
        }
        QComboBox::drop-down {
            border: none;
            width: 30px;
        }
        QLabel {
            color: #333;
        }
    """)
    
    window = BreathingAssistant()
    window.show()
    sys.exit(app.exec())
