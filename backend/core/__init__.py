import sys


def configure_sqlite3():
    """Use pysqlite3-binary when system SQLite is older than Django 6's 3.37 minimum."""
    try:
        import sqlite3 as std_sqlite3
        if getattr(std_sqlite3, 'sqlite_version_info', (0, 0, 0)) >= (3, 37, 0):
            return False
    except ImportError:
        pass

    try:
        import pysqlite3
        sys.modules['sqlite3'] = pysqlite3
        if hasattr(pysqlite3, 'dbapi2'):
            sys.modules['sqlite3.dbapi2'] = pysqlite3.dbapi2
        return True
    except ImportError:
        return False


def configure_pymysql(pymysql_module=None):
    """Configure PyMySQL to satisfy Django 6.1+ mysqlclient version checks."""
    if pymysql_module is None:
        try:
            import pymysql as pymysql_module
        except ImportError:
            return False

    pymysql_module.version_info = (2, 2, 1, "final", 0)
    pymysql_module.__version__ = "2.2.1"
    pymysql_module.install_as_MySQLdb()
    return True


configure_sqlite3()
configure_pymysql()
