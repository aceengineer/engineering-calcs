# ABOUTME: Package setup configuration for engineering calculations library.
# ABOUTME: Enables pip installation and package distribution.

"""
Setup script for eng_calcs package.
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="eng-calcs",
    version="0.1.0",
    author="AceEngineer",
    author_email="info@aceengineer.com",
    description="Engineering calculations library for structural, marine, and pressure vessel analysis",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/aceengineer/engineering-calcs",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Science/Research",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering",
        "Topic :: Scientific/Engineering :: Physics",
    ],
    python_requires=">=3.8",
    install_requires=[],  # No external dependencies for core functionality
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
        ],
    },
    keywords=[
        "engineering",
        "structural",
        "marine",
        "pressure vessel",
        "ASME",
        "beam",
        "column",
        "buckling",
        "Morison",
        "wave loading",
        "hydrostatics",
    ],
    project_urls={
        "Bug Reports": "https://github.com/aceengineer/engineering-calcs/issues",
        "Source": "https://github.com/aceengineer/engineering-calcs",
    },
)
