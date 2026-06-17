from setuptools import find_namespace_packages, setup

with open("cli_anything/slidecraft/README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="cli-anything-slidecraft",
    version="0.1.0",
    description="macOS 原生 PPT 设计与生成框架 — 4 套设计预设 / 12 布局 / 4 序列 / 5 维审查",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/HKUDS/CLI-Anything",
    packages=find_namespace_packages(include=["cli_anything.*"]),
    install_requires=[
        "click>=8.0.0",
        "python-pptx>=1.0.0",
        "Pillow>=10.0.0",
    ],
    extras_require={
        "playwright": ["playwright>=1.40.0"],
        "pdf": ["pdf2image>=1.16.0"],
        "dev": ["pytest>=8.0.0"],
    },
    entry_points={
        "console_scripts": [
            "cli-anything-slidecraft=cli_anything.slidecraft.cli:main",
            "slidecraft=cli_anything.slidecraft.cli:main",
            "sc=cli_anything.slidecraft.cli:main",
        ]
    },
    package_data={
        "cli_anything.slidecraft": [
            "data/presets/*.json",
            "data/sequences/*.json",
        ],
    },
    include_package_data=True,
    python_requires=">=3.10",
    classifiers=[
        "Development Status :: 4 - Beta",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Office/Business",
    ],
)
