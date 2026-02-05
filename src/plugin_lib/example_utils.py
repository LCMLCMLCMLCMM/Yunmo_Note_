"""
云墨笔记插件示例工具库
用于演示库导入功能
"""


def greet(name):
    """问候函数"""
    return f"Hello, {name}! Welcome to Yunmo Note."


def calculate_square(x):
    """计算平方"""
    return x ** 2


def reverse_string(s):
    """反转字符串"""
    return s[::-1]


def get_fibonacci(n):
    """生成斐波那契数列的前n项"""
    if n <= 0:
        return []
    elif n == 1:
        return [0]
    elif n == 2:
        return [0, 1]
    
    fib_seq = [0, 1]
    for i in range(2, n):
        fib_seq.append(fib_seq[i-1] + fib_seq[i-2])
    
    return fib_seq


class Calculator:
    """简单计算器类"""
    
    def add(self, a, b):
        return a + b
    
    def subtract(self, a, b):
        return a - b
    
    def multiply(self, a, b):
        return a * b
    
    def divide(self, a, b):
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b


# 预定义的一些实用函数
def format_bytes(bytes_value):
    """格式化字节数"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_value < 1024.0:
            return f"{bytes_value:.2f}{unit}"
        bytes_value /= 1024.0
    return f"{bytes_value:.2f}PB"


def is_prime(n):
    """判断是否为质数"""
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


# 模块级别的常量
PI = 3.141592653589793
E = 2.718281828459045


if __name__ == "__main__":
    print("This is the example_utils module for Yunmo Note plugins.")
    print(f"PI = {PI}")
    print(f"E = {E}")
    print(f"Greeting: {greet('User')}")
    print(f"Square of 5: {calculate_square(5)}")
    print(f"Reversed 'hello': {reverse_string('hello')}")
    print(f"Fibonacci(10): {get_fibonacci(10)}")
    print(f"Primes up to 20: {[n for n in range(2, 21) if is_prime(n)]}")