import unittest
import os
from database_manager import DataBase


class TestDataBase(unittest.TestCase):

    def test_1(self):
        db = DataBase("test_database")


        print(db.data)


if __name__ == '__main__':
    unittest.main()