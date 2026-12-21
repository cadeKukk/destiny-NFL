"""Tests for the text scraper's author filter (no network access).

Run from the repo root:  python -m unittest discover -s tests
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nfl_mock_draft_scraper import NFLMockDraftScraper


def drafts(*authors):
    return [{'author': author} for author in authors]


class AuthorFilterTest(unittest.TestCase):
    def setUp(self):
        self.scraper = NFLMockDraftScraper()

    def kept(self, *authors):
        return [d['author'] for d in self.scraper.filter_by_authors(drafts(*authors))]

    def test_keeps_target_analysts(self):
        # The target analysts linked from the start page on 2026-12-21 (the only other was Marc Ross)
        authors = ['Charles Davis', 'Chad Reuter', 'Daniel Jeremiah', 'Lance Zierlein',
                   'Bucky Brooks', 'Eric Edholm', 'Dan Parr', 'Gennaro Filice']
        self.assertEqual(self.kept(*authors), authors)

    def test_drops_analysts_not_on_the_list(self):
        self.assertEqual(self.kept('Marc Ross', 'Unknown', ''), [])

    def test_a_shared_first_or_last_name_is_not_enough(self):
        self.assertEqual(self.kept('Charles Robinson', 'Domonique Davis', 'Mike Florio',
                                   'Dan Orlovsky'), [])

    def test_a_name_inside_another_word_is_not_enough(self):
        # "eric" is inside Frederick, "si" inside Simms, "dan" inside Jordan and Dane
        self.assertEqual(self.kept('Frederick Douglass', 'Chris Simms', 'Jordan Reid',
                                   'Dane Brugler', 'Dan Parrish'), [])

    def test_role_run_on_after_the_name_still_matches(self):
        # NFL.com's author link text, read whole, puts the role straight after the name
        self.assertEqual(self.kept('Bucky BrooksNFL.com Analyst', 'Lance ZierleinNFL.com Draft Analyst'),
                         ['Bucky BrooksNFL.com Analyst', 'Lance ZierleinNFL.com Draft Analyst'])

    def test_case_and_spacing_do_not_matter(self):
        self.assertEqual(self.kept('daniel jeremiah', 'By  Cynthia\nFrelund'),
                         ['daniel jeremiah', 'By  Cynthia\nFrelund'])

    def test_keeps_draft_order_and_contents(self):
        items = [{'author': 'Dan Parr', 'picks': [1]}, {'author': 'Marc Ross', 'picks': [2]},
                 {'author': 'Chad Reuter', 'picks': [3]}]
        self.assertEqual(self.scraper.filter_by_authors(items), [items[0], items[2]])


if __name__ == '__main__':
    unittest.main()
