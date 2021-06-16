import unittest
from database_manager import DataBase, DataBaseComponent
from dataclasses import asdict


class TestDataBase(unittest.TestCase):

    def test_1(self):
        db = DataBase()
        db.add_component_from_file("test_database/valid_component.yaml")
        d = asdict(db.data[0])
        d.pop("zeta_function")
        self.assertEqual(d, {'name': 'Kanal Stahlblech', 'description': 'Stahlblech, verzinkt, glatt, k=0.07'})

    def test_2(self):
        db = DataBase()
        db.add_component_from_file("test_database/valid_component.yaml")
        self.assertEqual(db.data[0].zeta_function(0), 0.3)

    def test_3(self):
        db = DataBase()
        db.add_component_from_file("test_database/missing_key_component.yaml")
        self.assertFalse(db.data)

    def test_4(self):
        db = DataBase()
        db.add_component_from_file("test_database/unknown_key_component.yaml")
        self.assertFalse(db.data)

    def test_5(self):
        db = DataBase()
        db.add_component_from_file("test_database/spline_component.yaml")
        z = db.data[0].zeta_function
        self.assertEqual([z(0), z(1), z(2)], [1.0, 2.25, 3.0])


if __name__ == '__main__':
    unittest.main()
