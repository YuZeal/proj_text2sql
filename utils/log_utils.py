import sys, os
from loguru import logger

root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
log_dir = os.path.join(root_dir, "logs")

if not os.path.exists(log_dir):
    os.makedirs(log_dir)


class MyLogger:
    def __init__(self):
        self.logger = logger
        self.logger.remove()  # Remove the default logger
        self.logger.add(sys.stdout, level='DEBUG',
                        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> |"  # 颜色>时间
                        "{process.name} |"  # 进程名
                        "{thread.name} |"  # 线程名
                        "<cyan>{module}</cyan>.<cyan>{function}</cyan>"  # 模块名.方法名
                        ":<cyan>{line}</cyan> |"  # 行号
                        "<level>{level}</level>:"  # 等级
                        "<level>{message}</level>",  # 日志内容
        )

        # 写入文件的日志配置，暂不使用
        # self.logger.add(log_file_path, level='DEBUG', encode='utf-8',
        #                 format="{time:YYYY-MM-DD HH:mm:ss} |"  # 时间
        #                 "{process.name} |"  # 进程名
        #                 "{thread.name} |"  # 线程名
        #                 "{module}.{function}:{line} - {level} - {message}"  # 模块名.方法名:行号 - 等级 - 日志内容
        #                 rotation="10 MB",  # 日志文件达到10MB时自动切割
        #                 retention="7 days",  # 保留7天的日志文件
        #                 )
        
    def get_logger(self):
        return self.logger

log = MyLogger().get_logger()

if __name__ == '__main__':
    log.debug("This is a debug message.")
    log.info("This is an info message.")
    log.warning("This is a warning message.")
    log.error("This is an error message.")
    print('str.pdf'['str.pdf'.rfind('.'):])

    def test():
        try:
            print(3/0)
        except Exception as e:
            # log.error(e)
            log.exception(e)
    test()
