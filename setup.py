import os
from setuptools import setup, find_packages

# Read the contents of your README file
this_directory = os.path.abspath(os.path.dirname(__file__))
with open(os.path.join(this_directory, 'README.md'), encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='anchor-ai',
    version='0.1.0',
    author='Veya Noir',
    author_email='theveyanoir@gmail.com',
    description='Reality-Grounded Long-Horizon Planning for AI Agents',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/veyanoir-ai/anchor',  # Placeholder: Update with actual GitHub repo URL
    packages=find_packages(),
    install_requires=[
        'anthropic>=0.19.0', # Or whatever current version is recommended
        'click>=8.0.0',
    ],
    classifiers=[
        'Programming Language :: Python :: 3',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
        'Development Status :: 3 - Alpha',
        'Intended Audience :: Developers',
        'Intended Audience :: Science/Research',
        'Topic :: Scientific/Engineering :: Artificial Intelligence',
    ],
    python_requires='>=3.11',
    entry_points={
        'console_scripts': [
            'anchor=anchor_cli:cli',
        ],
    },
    include_package_data=True,
)
