from setuptools import setup, find_packages

setup(
    name="rip-ie-scraper",
    version="1.0.0",
    description="A CLI tool to scrape condolences from RIP.ie obituary pages",
    author="Eoin O'Brien",
    author_email="software@eoinobrien.ie",
    py_modules=['rip_scraper'],
    install_requires=[
        'requests>=2.31.0',
        'click>=8.1.0'
    ],
    entry_points={
        'console_scripts': [
            'rip-scraper=rip_scraper:main',
        ],
    },
    python_requires='>=3.8',
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: End Users/Desktop',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
    ],
)