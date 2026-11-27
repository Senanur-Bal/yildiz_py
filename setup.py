from setuptools import find_packages, setup

package_name = 'yildiz_py'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='senanurbal',
    maintainer_email='senanurbal38@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
       'console_scripts': [
            'yildiz_ciz = yildiz_py.yildiz_ciz:main',
        ],
    },
)
