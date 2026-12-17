import unittest
from recommender import MovieRecommender
from app import render

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = MovieRecommender()

    def test_catalogue(self):
        self.assertGreaterEqual(len(self.model.movies),100)
        self.assertEqual(len(self.model.lookup),len(self.model.movies))
        self.assertTrue(all(m["description"] and m["genres"] and None not in m for m in self.model.movies))

    def test_similar_movies(self):
        selected, matches = self.model.recommend("  toy story  ")
        self.assertEqual(selected["title"],"Toy Story")
        self.assertEqual(len(matches),5)
        self.assertNotIn("Toy Story",[m["title"] for m,_ in matches])
        self.assertTrue(all(0 < s <= 1 for _,s in matches))
        self.assertEqual([s for _,s in matches],sorted((s for _,s in matches), reverse=True))

    def test_description(self):
        self.assertEqual(len(self.model.search_description("space astronaut planets")),5)
        self.assertEqual(self.model.search_description("zzzzxxxyyy"),[])

    def test_invalid_title(self):
        with self.assertRaises(ValueError):
            self.model.recommend("Not in the catalogue")

    def test_ui(self):
        self.assertIn("Movies similar to Inception",render(movie="Inception"))
        self.assertIn("Matches for",render(query="college friends"))
        self.assertIn("No matching features",render(query="zzzzxxxyyy"))
        self.assertNotIn("<script>alert",render(query="<script>alert</script>"))

if __name__ == "__main__":
    unittest.main()
