import hashlib
import importlib.util
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('daily_blog', ROOT/'scripts/daily_blog.py')
blog = importlib.util.module_from_spec(spec)
spec.loader.exec_module(blog)

class DailyBlogTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.posts = root/'content/posts'
        self.posts.mkdir(parents=True)
        self.public = root/'public'
        self.public.mkdir()
        shutil.copytree(ROOT/'content/queue', root/'content/queue')
        shutil.copytree(ROOT/'scripts', root/'scripts')
        self.files = ['2026-12-06-daily-devtech-briefing.md','2026-12-06.md','2026-12-07.md','2026-12-08.md']
        for name in self.files:
            (self.posts/name).write_text('---\ntitle: '+name+'\n---\n\n# 제목\n\n## 이전 글\n\n[원문](https://example.org/)\n',encoding='utf-8')
        self.old = self.snapshot()
        patcher = patch.multiple(blog, ROOT=root, POSTS=self.posts, QUEUE=root/'content/queue', PUBLIC=self.public)
        patcher.start()
        self.addCleanup(patcher.stop)
    def snapshot(self):
        return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in self.posts.glob('*.md')}
    def test_all_four_old_posts_render(self):
        posts = blog.load_posts()
        self.assertEqual(len(posts), 4)
        blog.render(posts)
        for name in self.files:
            self.assertTrue((self.public/(Path(name).stem+'.html')).exists())
        self.assertIn('4편', (self.public/'archive.html').read_text())
        self.assertEqual(self.snapshot(), self.old)
    def test_republished_note_is_featured_and_original_is_preserved(self):
        import json
        note = blog.readjson(blog.QUEUE/'01.json')
        note.update(date='2026-12-08', slug='2026-12-08-note', queue_id='01', mode='편집 기술 노트')
        blog.write(self.posts/'2026-12-08-note.json', json.dumps(note, ensure_ascii=False))
        posts = blog.load_posts()
        self.assertEqual(posts[0]['slug'], '2026-12-08-note')
        self.assertEqual(len(posts), 5)
        blog.publish('2026-12-08', seed_only=True)
        blog.render(blog.load_posts())
        self.assertIn('2026-12-08-note.html', (self.public/'index.html').read_text())
        self.assertTrue((self.public/'2026-12-08.html').exists())
        self.assertEqual(self.snapshot(), self.old)
    def test_brand_assets_and_metadata(self):
        blog.render(blog.load_posts())
        page = (self.public/'index.html').read_text(encoding='utf-8')
        self.assertIn('CODEGRAIN', page)
        self.assertIn('href="favicon.svg"', page)
        self.assertTrue((self.public/'favicon.svg').exists())
        self.assertIn('<title>CODEGRAIN</title>', (self.public/'feed.xml').read_text(encoding='utf-8'))
        self.assertEqual(self.snapshot(), self.old)
    def test_existing_day_no_duplicate(self):
        blog.publish('2026-12-08', seed_only=True)
        self.assertEqual(len(blog.load_posts()),4)
        self.assertEqual(self.snapshot(),self.old)
    def test_seed_and_duplicate(self):
        blog.publish('2026-12-09', seed_only=True)
        blog.publish('2026-12-09', seed_only=True)
        self.assertEqual(len(blog.load_posts()),5)
        blog.render(blog.load_posts())
        self.assertTrue((self.public/'2026-12-09-note.html').exists())
        self.assertEqual(self.snapshot(),self.old)
    def test_ai_failure_falls_back(self):
        blog.publish('2026-12-09', seed_only=True)
        item = dict(title='test',url='https://example.org/a',date='2026-12-09',summary='sample',category='Java',source='test')
        with patch.object(blog,'collect',return_value=[item]), patch.object(blog,'generate',side_effect=TimeoutError):
            blog.publish('2026-12-10')
        post = blog.load_posts()[0]
        self.assertEqual(post['queue_id'],'02')
        self.assertEqual(post['mode'],'편집 기술 노트')
        self.assertEqual(self.snapshot(),self.old)
    def test_queue_exhausted_no_new_post(self):
        for i in range(9,14): blog.publish(f'2026-12-{i:02d}',seed_only=True)
        with self.assertRaises(SystemExit): blog.publish('2026-12-14',seed_only=True)
        self.assertEqual(len(blog.load_posts()),9)
        self.assertEqual(self.snapshot(),self.old)

if __name__ == '__main__': unittest.main()
