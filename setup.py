from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="agentic-ai-projects",
    version="0.1.0",
    author="Shravan",
    description="Building blocks for learning how AI agents are put together",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/shravan2705/agentic-projects",
    packages=find_packages(exclude=["tests"]),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
    ],
    python_requires=">=3.10",
    install_requires=[
        "pydantic>=2.0.0",
    ],
    extras_require={
        "claude": ["anthropic>=0.125"],
        "openai": ["openai>=1.0.0"],
        "jokes": ["requests>=2.31.0"],
    },
)
