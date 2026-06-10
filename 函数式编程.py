# 函数式编程：把函数当作一等公民来使用

# 匿名函数：lambda 表达式

# 普通函数
def add(a, b):
    return a + b

# 等价 lambda
add_lambda = lambda a, b: a + b

print(add(1, 2))       # 3
print(add_lambda(1,2)) # 3


nums = [1, 2, 3, 4]
# 每个数乘2
res = [lambda x: x*2 for x in nums]  # 不推荐，了解即可

# 常用：取字典指定字段（处理接口返回数据、LLM 结果）
users = [{"name": "Tom", "age": 20}, {"name": "Jerry", "age": 18}]
# 提取所有名字
names = list(map(lambda u: u["name"], users))
names = [u["name"] for u in users]  # 推荐，列表推导式更简洁
print(names)  # ['Tom', 'Jerry']










# map、filter、reduce


# 1) map：映射 → 对每个元素执行同一个逻辑
# 语法：map(函数, 可迭代对象)
# 作用：遍历每个元素，调用函数处理，返回新迭代器

nums = [1, 2, 3, 4]
# 所有数字 + 10
new_nums = map(lambda x: x + 10, nums)
# map 返回迭代器，转列表查看
print(new_nums)  # <map object at 0x7f8c8c8c8c8>
print(list(new_nums))  # [11, 12, 13, 14]



# 2) filter：过滤 → 保留满足条件的元素
# 语法：filter(判断函数, 可迭代对象)
# 判断函数返回 True/False，只保留 True 的元素
nums = [1, 2, 3, 4, 5, 6]
# 只保留偶数
even_nums = filter(lambda x: x % 2 == 0, nums)
print(list(even_nums))  # [2, 4, 6]


# 3) reduce：累计运算 → 依次叠加计算（求和、拼接、聚合）
# 需要先导包：from functools import reduce
# 语法：reduce(运算函数, 可迭代对象)
# 流程：先拿前两个元素计算 → 结果和下一个元素计算，直到遍历完毕
from functools import reduce

nums = [1, 2, 3, 4]
# 累加求和
total = reduce(lambda a, b: a + b, nums)
print(total)  # 10

# 字符串拼接（处理多段 Prompt、对话历史）
words = ["Hello", "AI", "Agent"]
sentence = reduce(lambda a, b: f"{a} {b}", words)
# sentence = " ".join(words)  # 推荐，字符串 join 更简洁高效
print(sentence)  # Hello AI Agent




# 3. 函数是一等公民（赋值、传参、返回）
# 函数赋值给变量
def hello():
    print("Hello Agent")

f = hello  # 不要加 ()，加()是调用函数
f()        # Hello Agent

# 函数作为参数传递
def calc(func, a, b):
    # 接收一个函数，内部调用
    return func(a, b)

def mul(x, y):
    return x * y

# 把 mul 传进去
print(calc(mul, 3, 4))  # 12


# 函数返回函数
def outer():
    def inner():
        print("内部函数执行")
    return inner  # 返回函数本身

res = outer()
res()  # 内部函数执行


# 闭包
def make_counter():
    count = 0  # 外层变量

    def counter():
        nonlocal count  # 声明使用外层变量
        count += 1
        return count

    return counter


# 创建两个独立计数器，状态互不干扰
c1 = make_counter()
c2 = make_counter()

print(c1())  # 1
print(c1())  # 2
print(c2())  # 1
c3 = make_counter()
print(c3())