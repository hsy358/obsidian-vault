
"""
Module to expose more detailed version info for the installed `numpy`
"""
version = "2.6.0rc1"
__version__ = version
full_version = version

git_revision = "590ea44bf1bbcf761cdb8e66865a7e118d87cbde"
release = 'dev' not in version and '+' not in version
short_version = version.split("+")[0]
