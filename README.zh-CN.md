# gsearch

> 一款轻量级命令行工具，可在默认浏览器中打开 Google 搜索结果，并支持网页、图片、新闻和地图搜索。

## 功能

- 搜索网页、Google 图片、Google 新闻或 Google 地图。
- 使用 `--print-url` 输出正确编码的搜索链接，不启动浏览器。
- 支持 Unicode 字符和各种标点符号。
- 支持 Python 3.11 及更高版本，运行时仅使用 Python 标准库。

## 安装

创建虚拟环境，并在其中安装本项目：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
```

安装后，`gsearch` 命令会位于当前虚拟环境中。

## 使用方法

```bash
# 普通网页搜索
gsearch "how to inspect disk usage on Linux"

# 搜索指定的 Google 服务
gsearch --images "mountain landscapes"
gsearch --news "renewable energy"
gsearch --maps "public libraries"

# 只输出搜索链接，不打开浏览器
gsearch --print-url "咖啡 东京 C++"

# 查看所有选项
gsearch --help
```

查询内容可以写成多个命令行参数，程序会用空格将它们连接起来。图片、新闻和地图模式最多只能选择一个；如果未指定模式，则执行普通网页搜索。

## 测试

测试使用 `pytest`。浏览器启动函数会被模拟，因此测试不会访问公网，也不会打开真实浏览器。

```bash
python -m pip install pytest
python -m pytest
```

## 工作原理

`gsearch` 使用 Python 标准库对查询内容进行 URL 编码，然后构建 Google 搜索链接。除非使用 `--print-url`，否则程序会调用 Python 的 `webbrowser` 模块，在默认浏览器中打开该链接。
