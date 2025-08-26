from setuptools import find_packages, setup

with open("README.md", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="rechord",
    version="0.1.0",
    author="Betaflag",
    description="AI-powered guitar tablature enhancement tool using Google Gemini",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/betaflag/rechord",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Multimedia :: Sound/Audio",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.9",
    install_requires=[
        "google-genai>=1.31.0",
        "pyyaml>=6.0",
        "click>=8.2.1",
        "python-dotenv>=1.1.1",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "ruff>=0.3.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "rechord=rechord.cli:main",
        ],
    },
)
