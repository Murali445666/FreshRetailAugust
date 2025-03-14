from setuptools import setup, find_packages

setup(
    name="retail_recommendation_system",
    version="0.1",
    packages=find_packages(),
    install_requires=[
        'flask',
        'flask-sqlalchemy',
        'flask-login',
        'mysql-connector-python',
        'python-dotenv'
    ]
)