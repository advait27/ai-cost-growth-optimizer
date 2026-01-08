"""Setup script for legacy Python packaging systems."""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text()

setup(
    name="cost-growth-optimizer",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="AI-powered optimization framework for strategic portfolio management",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/cost-growth-optimizer",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.9",
    install_requires=[
        "numpy>=1.24.0",
        "pandas>=2.0.0",
        "pyomo>=6.6.0",
        "pydantic>=2.0.0",
        "pyyaml>=6.0",
        "streamlit>=1.28.0",
        "plotly>=5.17.0",
        "scikit-learn>=1.3.0",
        "lightgbm>=4.0.0",
        "xgboost>=2.0.0",
        "joblib>=1.3.0",
        "python-dotenv>=1.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.5.0",
            "isort>=5.12.0",
        ],
        "notebook": [
            "jupyter>=1.0.0",
            "ipykernel>=6.25.0",
            "matplotlib>=3.7.0",
            "seaborn>=0.12.0",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Mathematics",
        "Topic :: Office/Business :: Financial",
    ],
    keywords="optimization portfolio AI decision-support",
    project_urls={
        "Documentation": "https://github.com/yourusername/cost-growth-optimizer/docs",
        "Source": "https://github.com/yourusername/cost-growth-optimizer",
        "Bug Reports": "https://github.com/yourusername/cost-growth-optimizer/issues",
    },
)
