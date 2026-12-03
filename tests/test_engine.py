import unittest
from engine import Game

class EngineTests(unittest.TestCase):
    def test_clearing_path_and_next_day(self):
        g=Game()
        for action in ('clearing','hut','cattails','prepare'):
            g.choose(action)
        self.assertEqual(g.day,2)
        self.assertEqual(g.scene,'day')
        self.assertGreater(g.resources['wood'],0)
    def test_health_floor_and_end(self):
        g=Game()
        g.heal(-900)
        self.assertEqual(g.health,0)
        self.assertTrue(g.ended)
    def test_craft_deducts_resources_and_actions(self):
        g=Game(scene='day')
        g.resources['wood']=5;g.resources['stone']=5
        g.choose('craft:knife')
        self.assertEqual(g.items['knife'],1)
        self.assertEqual(g.actions,5)
        self.assertEqual(g.resources['stone'],2)
    def test_win(self):
        g=Game(scene='day', discovered_signal=True)
        g.resources['wood']=24;g.resources['coal']=6
        for _ in range(3): g.choose('signal')
        self.assertTrue(g.victory)
        self.assertEqual(g.scene,'won')
if __name__=='__main__': unittest.main()
