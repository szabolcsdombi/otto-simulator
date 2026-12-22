from setuptools import Extension, setup

ext = Extension(
    name='ottosim',
    sources=['ottosim.cpp', 'bullet.cpp'],
    define_macros=[('BT_USE_DOUBLE_PRECISION', None)],
    include_dirs=['bullet'],
)

setup(
    name='ottosim',
    version='0.2.0',
    ext_modules=[ext],
)
