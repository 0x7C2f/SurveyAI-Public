import os
from setuptools import setup, find_packages, Command

class RunPylint(Command):
    description = 'Run Pylint on all Python source files'
    user_options = []

    def initialize_options(self):
        pass

    def finalize_options(self):
        pass

    def run(self):
        # Run Pylint on the src directory
        os.system('pylint src/')

# Read dependencies from requirements.txt
with open('requirements.txt') as f:
    required = f.read().splitlines()

setup(
    name='surveyai',
    version='0.1.0',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    install_requires=required,
    entry_points={
        'console_scripts': [
            'project_name=main:main',
        ],
    },
    cmdclass={
        'lint': RunPylint,
    },
)
