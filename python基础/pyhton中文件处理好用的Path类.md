---
UID: 20260403205931
tags: 
created: 2026-04-03
---
参考: [pathlib --- 面向对象的文件系统路径 — Python 3.14.3 文档](https://docs.python.org/zh-cn/3/library/pathlib.html)


之前写代码用了很多os.path路径，写得很屎，偶然间发现这个Path类，看起来使用很方便的一个类，遂学习。

详细的在文档里找，在这里直接说一些实际中用到的比较多的方法。日常开发用Path(Path是PurePath的子类)。

PurePath例子，将win路径转换成linux路径
```
from pathlib import Path 
# 只用 Path 就行 
def win_to_linux_path(win_path: str) -> str: 
	# 用 Path 解析 Windows 路径 
	p_win = Path(win_path) 
	# 去掉盘符（如 C: D:） 
	parts = [p for p in p_win.parts if not p.endswith(":")] 
	# 拼接成 Linux 风格路径 
	p_linux = Path(*parts) 
	return str(p_linux)
```
注：解析路径时尽量避免有 .. 的路径，除非确定确实不是软链接而是真实路径。`..` 是跟着真实目录走的，Path 不敢把 foo/../bar 变成 bar。一般情况下Path.resolve()可以解析到真实路径。

Path基础使用例子
```
from pathlib import Path

# 获得一个对象，对其进行迭代可获取对应操作系统下对应的可对其进行I/O操作的PosixPath类。
p = Path('.')

#遍历 文件+文件夹
x for x in p.iterdir()

# 递归列出当前目录下的所有文件 + 文件夹 
p.rglob("*")
#列出所有的.py文件 
p.rglob("*.py)

# 打开一个文件
# 代开纯文本文件（txt、csv、log、md…）
with Path("test.txt").open() as f: 
	f.readline()
q.exists()
q.is_dir()
```

PurePath
```
class pathlib.PurePath(*pathsegments)
一个通用的类，代表当前系统的路径风格
PurePath('foo', 'some/path', 'bar')
# 为空时代表当前目录 = PurePath(".") 
PurePath() 
# 假斜杠和单个点号会被消除，但双点号 ('..') 和打头的双斜杠 ('//') 不会，因为这会出于各种原因改变路径的实际含义 (例如符号链接、UNC 路径等)
```

运算符
```
# /  可以帮助创建子路径
p = PurePath('/etc')
p / 'init.d' / 'apache2'
# 转成字符串
str(p)
```

方法和特征属性

```
# 一个表示驱动器盘符或命名的字符串
PurePath.drive
PurePath.root # 根
PurePath.anchor # driver + anchor

# 所有「上级目录」的列表，索引越小祖先越近
PurePath.parents
# 上一级目录
PurePath.parent
# 注意：如果你想要向上遍历任意文件系统路径，建议首先调用以便解析符号链接并消除 ".." 部分
# 路径最后一段的名字（文件名 / 文件夹名）
PurePath.name
# - 文件 → 文件名
# - 文件夹 → 文件夹名
# - 根路径 → 空

# 所有路径强制换成 `/` 正斜杠格式
PurePath.as_posix()
# 判断是否是绝对路径
PurePath.is_absolute()
# 判断当前路径 是否 在 另一个路径 里面   只能传一个路径（3.14）
PurePath.is_relative_to(other)
# 路径拼接
PurePath.joinpath(*segments)
#  整个路径必须完全匹配
PurePath.full_match(pattern, *, case_sensitive=None)
# 只要尾巴部分匹配就行，不需要从头到尾
PurePath.match(pattern, *, case_sensitive=None)
# 计算相对路径 类似 str(p)  - str(other)
# walk_up=False   自动加 .. 往上找
# 绝对路径 和 相对路径 不能互相算 否则报错
PurePath.relative_to(other, walk_up=False)
# 返回一个新的路径并修改name
PurePath.with_name(name)
# 根据一段新的路径片段，创建一个和原对象 “同类型” 的新路径。
PurePath.with_segments(*pathsegments)
```

| 路径       | .drive | .root | 说明         |
| -------- | ------ | ----- | ---------- |
| `c:\a`   | `c:`   | `\`   | 绝对路径       |
| `c:a`    | `c:`   | `''`  | 相对路径       |
| `/etc`   | `''`   | `/`   | Linux 绝对路径 |
| `//host` | `''`   | `//`  | 特殊双斜杠      |

| 属性            | 结果                | 含义      |
| ------------- | ----------------- | ------- |
| `.name`       | `abc.tar.gz`      | 完整文件名   |
| `.stem`       | `abc.tar`         | 去掉最后后缀  |
| `.suffix`     | `.gz`             | 最后一个扩展名 |
| `.suffixes`   | `['.tar', '.gz']` | 所有扩展名   |
| `.as_posix()` | `home/abc.tar.gz` | 统一斜杠格式  |
|               |                   |         |
`.tar.gz` = 先打包（.tar），再压缩（.gz）

| 路径           | 版本        | `.suffix`    | `.stem`      |
| ------------ | --------- | ------------ | ------------ |
| `.gitignore` | **≤3.13** | `''`         | `.gitignore` |
| `.gitignore` | **≥3.14** | `.gitignore` | `''`         |

| 方法            | 作用    |
| ------------- | ----- |
| `joinpath`    | 拼接路径  |
| `match`       | 尾巴匹配  |
| `full_match`  | 全部匹配  |
| `relative_to` | 取相对路径 |
| `with_name`   | 改文件名  |
| `with_stem`   | 改文件主体 |
| `with_suffix` | 改后缀   |

具体路径Path类

```
# 
```

| 方法                  | 作用                 |
| ------------------- | ------------------ |
| `Path.home()`       | 获取用户家目录（~/）        |
| `Path.cwd()`        | 获取当前工作目录           |
| `path.expanduser()` | 把路径里的 `~` 展开成真实家目录 |

| 方法                           | 作用     | 特点                 |
| ---------------------------- | ------ | ------------------ |
| `path.absolute()`            | 转绝对路径  | 不解析符号链接、不处理 `..`   |
| `path.resolve(strict=False)` | 完全解析路径 | 干掉 `..`、解析符号链接、最干净 |

| 方法                  | 作用            |
| ------------------- | ------------- |
| `path.readlink()`   | 获取符号链接指向的真实路径 |
| `path.symlink_to()` | 创建符号链接（快捷方式）  |

| 方法                | 作用                 | 用法                        |
| ----------------- | ------------------ | ------------------------- |
| `p.open()`        | 打开文件（同内置 `open()`） | `with p.open() as f:`     |
| `p.read_text()`   | 读取文本（自动开关文件）       | `text = p.read_text()`    |
| `p.read_bytes()`  | 取二进制（图片 / 压缩包）     | `data = p.read_bytes()`   |
| `p.write_text()`  | 写入文本（覆盖）           | `p.write_text("hello")`   |
| `p.write_bytes()` | 写入二进制              | `p.write_bytes(b"hello")` |

| 方法             | 作用           | 特点                 |
| -------------- | ------------ | ------------------ |
| Path.iterdir() | 遍历当前目录下的路径条目 | 只一层，不递归            |
| Path.glob()    | 按规则匹配路径条目    | 支持通配符              |
| Path.rglob()   | 递归匹配所有路径条目   | 等价于 `glob('**/*')` |
| Path.walk()    | 完整遍历目录树      | 最强大，可删目录、可过滤       |
条目 = 文件 + 文件夹 + 链接

创建文件和目录

| 方法                 | 说明                      |
| ------------------ | ----------------------- |
| Path.touch()       | 创建空文件，文件已存在时不报错         |
| Path.mkdir()       | 创建目录，parents=True 可递归创建 |
| Path.symlink_to()  | 创建符号链接（快捷方式）            |
| Path.hardlink_to() | 创建硬链接                   |
拷贝、移动和删除

| 方法               | 说明                |
| ---------------- | ----------------- |
| Path.copy()      | 复制文件或目录树，3.14+ 可用 |
| Path.copy_into() | 复制到指定的已存在目录中      |
| Path.rename()    | 重命名或移动文件 / 目录     |
| Path.replace()   | 重命名，存在则直接覆盖       |
| Path.move()      | 移动文件或目录树          |
| Path.move_into() | 移动到指定的已存在目录中      |
| Path.unlink()    | 删除文件或符号链接         |
| Path.rmdir()     | 删除空目录             |

| 方法            | 说明          |
| ------------- | ----------- |
| Path.owner()  | 获取文件所有者用户名  |
| Path.group()  | 获取文件所属组名    |
| Path.chmod()  | 修改文件权限模式    |
| Path.lchmod() | 修改符号链接自身的权限 |


# 实际使用中能用到的一些示例

## 写一个logger例子
一般用来记录操作一些信息的异常

```python
import csv
from datetime import datetime
from pathlib import Path

class CSVLogger:
    def __init__(self, file_path,headers = None):
        self.log_path = Path(file_path).with_suffix(".csv")
        if not self.log_path.exists():
            self.log_path.parent.mkdir(parents=True,exist_ok=True)
            if headers is None:
                headers = ["info", "status", "message"]
            final_headers = ["timestamp"] + headers
            header_line = ",".join(final_headers)+"\n"
            self.log_path.touch() # elegant 
            self.log_path.write_text(header_line,  encoding="utf-8" )

    def log(self, *data):
        timestamp = datetime.now().isoformat(timespec="seconds")
        # csv.writer is more robust than Path.write_text for csv
        with self.log_path.open("a",newline="",encoding="utf-8") as f:
            csv.writer(f).writerow([timestamp,*data])
```

## 写一个简单的对某个文件重命路径的方法
注意： move 和 rename 的区别是 move可以跨磁盘rename不行。
但destpath是sourcpath的parent结点时会报错，rename不会
```python
def move_path(source_path,dest_path):
	# file_path  str | Path   path node
    p = Path(source_path)
    dest_path.parent.mkdir(parents=True,exist_ok=True)
    # move can move between difference disk but if dest_path is source_path parent，move will fail，rename is better
    dest_path = p.move(dest_path)
    return dest_path
def rename_path(source_path,dest_path):
    p = Path(source_path)
    dest_path.parent.mkdir(parents=True,exist_ok=True)
    dest_path = p.rename(dest_path)
    return dest_path
```

## 对文件进行一些操作并记录状况

将符合某类条件的给它挪到另一个目录里,传入一个path和一个pattern，符合pattern的就传入目录，可选的是两种，一种是 复制（copy） ，一种是 移动（文件的 rename）

```python
def move_paths_by_pattern(source_dir,dest_dir,pattern,logger = True, mode: Literal["copy", "move"] = "move"):
    """移动或者复制"""
    for pattern_path in source.rglob(pattern=pattern):
        if not pattern_path.is_file():
            continue
        try:            
            #  follow_symlinks = True  复制软链接的实际文件 ，False 创建符号链接 
            #  python = 3.14   Path.copy()
            case "copy":
                pattern_path.copy(target=dest_path,follow_symlinks=True)
            case _:
                pass
        except Exception as e:
            status = "ERROR"
            message = str(e)
        finally:
            if logger:
                logger.log(pattern_path, status, message)
    if not logger:
        # delete  by unlink
        logger.log_path.unlink()
        return None
    return logger.log_path
        
```


