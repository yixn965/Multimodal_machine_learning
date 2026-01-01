"""
日志工具 - 同时输出到终端和文件
"""
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional


class TeeLogger:
    """同时输出到终端和文件的日志类"""
    
    def __init__(self, log_file: str):
        """
        初始化日志记录器
        
        Args:
            log_file: 日志文件路径
        """
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        self.terminal = sys.stdout
        self.log = open(self.log_file, 'w', encoding='utf-8')
    
    def write(self, message):
        """写入消息到终端和文件"""
        self.terminal.write(message)
        self.terminal.flush()
        self.log.write(message)
        self.log.flush()
    
    def flush(self):
        """刷新缓冲区"""
        self.terminal.flush()
        self.log.flush()
    
    def close(self):
        """关闭日志文件"""
        if self.log:
            self.log.close()
            self.log = None
    
    def __enter__(self):
        """上下文管理器入口"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.close()


def setup_logging(output_dir: str = "output", prefix: str = "log") -> TeeLogger:
    """
    设置日志记录
    
    Args:
        output_dir: 输出目录
        prefix: 日志文件前缀
        
    Returns:
        TeeLogger实例
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # 生成带时间戳的文件名
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = output_path / f"{prefix}_{timestamp}.txt"
    
    logger = TeeLogger(str(log_file))
    sys.stdout = logger
    
    return logger

