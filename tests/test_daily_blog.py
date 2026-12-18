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
    def test_analytics_controls_are_opt_in_on_all_pages(self):
        blog.render(blog.load_posts())
        for page in self.public.glob('*.html'):
            html = page.read_text()
            self.assertIn('id="analytics-allow" hidden', html)
            self.assertIn('id="analytics-deny" hidden', html)
            self.assertNotIn('googletagmanager.com/gtag/js', html)
        self.assertIn('기본적으로 방문 분석 태그를 불러오지 않습니다', (self.public/'privacy.html').read_text())
        script = (self.public/'site.js').read_text()
        self.assertIn('G-MYP2QD3DM5', script)
        self.assertIn('allow_ad_personalization_signals:false', script)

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
        self.assertIn('6년차 금융권 웹 개발자', page)
        self.assertIn('현업에서 배우고, 코드로 기록합니다.', page)
        self.assertIn('href="favicon.svg"', page)
        self.assertTrue((self.public/'favicon.svg').exists())
        self.assertIn('<title>CODEGRAIN</title>', (self.public/'feed.xml').read_text(encoding='utf-8'))
        self.assertEqual(self.snapshot(), self.old)
    def test_four_per_day_and_idempotent(self):
        date = '2026-12-09'
        blog.publish(date, seed_only=True)
        today = [p for p in blog.load_posts() if p['date'] == date]
        self.assertCountEqual([p['category'] for p in today], blog.DAILY_DRAFT_CATEGORIES)
        snapshot = {p.name: p.read_bytes() for p in self.posts.glob('*.json')}
        blog.publish(date, seed_only=True)
        self.assertEqual(snapshot, {p.name: p.read_bytes() for p in self.posts.glob('*.json')})
        blog.render(blog.load_posts())
        for post in today:
            self.assertTrue((self.public/blog.slug(post)).exists())

    def test_findev_is_first_and_does_not_block_draft_generation(self):
        self.assertEqual(blog.CATEGORIES[0], 'FinDev')
        self.assertNotIn('FinDev', blog.missing_categories([], '2026-12-10'))
        blog.render(blog.load_posts())
        archive = (self.public/'archive.html').read_text()
        self.assertLess(archive.index('data-filter="FinDev"'), archive.index('data-filter="AI"'))
        self.assertIn('id="findev-intro"', archive)
        home = (self.public/'index.html').read_text()
        self.assertIn('현업에서 직접 겪은 문제', home)
        self.assertIn('class="category-summary findev-summary"', home)
        self.assertIn('class="pagination"', home)
        self.assertIn('class="pagination"', archive)
        self.assertEqual(home.count('class="post-card"'), len(blog.load_posts()) - 1)

    def test_static_verification_file_survives_render(self):
        verification = self.public/'google-example.html'
        original = b'google-site-verification: google-example.html'
        verification.write_bytes(original)
        blog.render(blog.load_posts())
        self.assertEqual(verification.read_bytes(), original)
        self.assertNotIn(verification.name, (self.public/'sitemap.xml').read_text())

    def test_discovery_and_reader_pages(self):
        posts = blog.load_posts()
        blog.render(posts)
        base = 'https://codegrain-lab.github.io/'
        sitemap = blog.ET.parse(self.public/'sitemap.xml')
        urls = [node.text for node in sitemap.iterfind('.//{*}loc')]
        paths = ['', 'archive.html', 'about.html', 'privacy.html', 'contact.html']
        self.assertCountEqual(urls, [base + path for path in paths + [blog.slug(p) for p in posts]])
        self.assertIn('Sitemap: ' + base + 'sitemap.xml', (self.public/'robots.txt').read_text())
        for page in self.public.glob('*.html'):
            for name in ('privacy.html', 'contact.html', 'about.html'):
                self.assertIn(f'href="{name}"', page.read_text())

    def test_related_prefers_topic_and_excludes_self(self):
        posts = [dict(slug=slug, category='Backend') for slug in
                 ('latest', '2026-12-12-backend', '2026-12-15-backend')]
        self.assertEqual(blog.related_posts(posts[1], posts), [posts[2], posts[0]])

    def test_partial_day_retries_only_missing_category(self):
        frontend = self.posts.parent/'queue/06.json'
        # Both Frontend drafts are withheld on the first run.
        backup = frontend.read_bytes()
        frontend.unlink()
        (frontend.parent/'01.json').unlink()
        date = '2026-12-09'
        blog.publish(date, seed_only=True)
        self.assertEqual(blog.missing_categories(blog.load_posts(), date), ['Frontend'])
        frontend.write_bytes(backup)
        blog.publish(date, seed_only=True)
        self.assertEqual(blog.missing_categories(blog.load_posts(), date), [])
        self.assertEqual(len(list(self.posts.glob('*.json'))), 4)

    def test_generated_article_rejects_unsupported_log_and_prompt_echo(self):
        import json
        item = dict(title='Redis', url='https://example.org/redis', source='Docs',
                    date='2026-12-09', category='Backend', summary='a' * 400)
        for body, error in [('로그에 `Connected to Redis`가 표시된다.', 'Log message'),
                            ('두 시간을 나란히 놓아 보자.', 'prompt example')]:
            response = {'message': {'content': json.dumps({'body': body})}}
            with self.subTest(body=body), patch.object(blog, 'get', return_value=json.dumps(response)):
                with self.assertRaisesRegex(ValueError, error):
                    blog.generate(item)

    def test_model_and_fallback_stay_in_category(self):
        candidate = dict(title='topic', url='https://example.org/topic', category='AI', summary='a'*400)
        with patch.object(blog,'collect',return_value=[candidate]), patch.object(blog,'reference_topics',return_value=[]), patch.object(blog,'generate',side_effect=TimeoutError) as generate:
            blog.publish('2026-12-09')
        generate.assert_called_once_with(candidate)
        self.assertEqual(blog.missing_categories(blog.load_posts(),'2026-12-09'), [])

if __name__ == '__main__': unittest.main()
