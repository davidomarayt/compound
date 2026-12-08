import pytest
import hashlib
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

from PIL import Image, ImageDraw

from scripts import news_images


class _Response:
    def __init__(self, payload):
        self._payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self._payload


class _Client:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def get(self, *args, **kwargs):
        return _Response(self.payload)


def test_explicit_image_query_preserves_pexels_relevance_order(monkeypatch):
    photos = [{"id": 101}, {"id": 202}, {"id": 303}]
    monkeypatch.setattr(news_images.httpx, "Client", lambda **kwargs: _Client({"photos": photos}))
    news_images.USED_PEXELS_PHOTO_IDS.clear()

    photo = news_images.pexels_photo(
        "pickleball paddle ball court",
        "fake-key",
        "pickleball-ireland",
        prefer_ranked=True,
    )

    assert photo["id"] == 101


def test_evergreen_explicit_query_never_gets_generic_fallback(tmp_path, monkeypatch):
    article = tmp_path / "pickleball-ireland.md"
    article.write_text(
        """---
title: "Pickleball in Ireland"
slug: pickleball-ireland
pillar: happiness
draft: false
publication_status: published
news_image_query: "pickleball paddle ball on court"
---

Body.
""",
        encoding="utf-8",
    )

    monkeypatch.setattr(news_images, "pexels_photo", lambda *args, **kwargs: None)

    result = news_images.process(article, "fake-key")
    updated = article.read_text(encoding="utf-8")

    assert result.startswith("skip:evergreen-topic-image-unavailable:")
    assert "\nimage:" not in updated
    assert "image_credit:" not in updated


def test_failed_pinned_evergreen_does_not_substitute_generic_photo(tmp_path, monkeypatch):
    article = tmp_path / "pickleball-ireland.md"
    article.write_text(
        """---
title: "Pickleball in Ireland"
slug: pickleball-ireland
pillar: happiness
draft: false
publication_status: published
news_image_query: "pickleball paddle ball on court"
pexels_photo_id: "38208389"
---

Body.
""",
        encoding="utf-8",
    )

    def fail(*args, **kwargs):
        raise RuntimeError("temporary Pexels failure")

    monkeypatch.setattr(news_images, "pexels_photo_by_id", fail)
    monkeypatch.setattr(news_images, "download", fail)

    result = news_images.process(article, "fake-key")
    updated = article.read_text(encoding="utf-8")

    assert result == "skip:pinned-fetch-failed-no-image"
    assert "\nimage:" not in updated


def test_pinned_evergreen_recovers_same_photo_from_cdn_if_api_rate_limited(tmp_path, monkeypatch):
    article = tmp_path / "pickleball-ireland.md"
    article.write_text(
        '''---
title: "Pickleball in Ireland"
slug: pickleball-ireland
pillar: happiness
draft: false
publication_status: published
pexels_photo_id: "38208389"
---

Body.
''',
        encoding="utf-8",
    )

    def api_failed(*args, **kwargs):
        raise RuntimeError("Pexels API 429")

    downloads = []

    def fake_download(url, dest):
        downloads.append(url)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b"fake jpeg test bytes")

    monkeypatch.setattr(news_images, "pexels_photo_by_id", api_failed)
    monkeypatch.setattr(news_images, "download", fake_download)
    monkeypatch.setattr(news_images, "STATIC", tmp_path / "static")

    result = news_images.process(article, "fake-key")
    updated = article.read_text(encoding="utf-8")

    assert result == "pexels-pinned-direct:38208389"
    assert "https://images.pexels.com/photos/38208389/pexels-photo-38208389.jpeg" in downloads[0]
    assert news_images.parse(article)[0]["image"] == "/static/images/evergreen/pickleball-ireland.jpg"


def test_automated_earnings_never_receive_images_even_when_forced(tmp_path, monkeypatch):
    article = tmp_path / "len-earnings-fy2026-q3.md"
    original = """---
title: 'Lennar (LEN) Earnings'
slug: len-earnings-fy2026-q3
pillar: wealth
publication_status: published
tags: [earnings, automated-earnings, stocks]
hero_image_url: https://example.com/some-kitchen.jpg
---

Earnings text only.
"""
    article.write_text(original, encoding="utf-8")

    def unexpected(*args, **kwargs):
        raise AssertionError("Image lookup/download must not run for automated earnings")

    monkeypatch.setattr(news_images, "download", unexpected)
    monkeypatch.setattr(news_images, "pexels_photo", unexpected)
    monkeypatch.setattr(news_images, "fallback_image", unexpected)

    assert news_images.process(article, "fake-key", force=False) == "skip:automated-earnings-text-only"
    assert news_images.process(article, "fake-key", force=True) == "skip:automated-earnings-text-only"
    assert article.read_text(encoding="utf-8") == original


def test_stock_article_requires_company_photo(tmp_path, monkeypatch):
    doc = tmp_path / "merger.md"
    doc.write_text(
        "---\ntitle: Will Tesla and SpaceX merge?\nslug: merger\n"
        "pillar: wealth\ntags: [stocks, tesla, spacex]\n"
        "publication_status: published\n---\nResearch.",
        encoding="utf-8",
    )
    monkeypatch.setattr(news_images, "STATIC", tmp_path / "static")
    with pytest.raises(ValueError, match="company-specific photograph"):
        news_images.process(doc, "")
    assert "image:" not in doc.read_text(encoding="utf-8")


def test_stock_article_pinned_image_and_no_inheritance_keyword(tmp_path, monkeypatch):
    meta = {"title": "Will Tesla and SpaceX Merge in 2027?", "slug": "merger", "pillar": "wealth", "tags": ["stocks"]}
    assert news_images._local_photo_for(meta)["file"] != "tax-paperwork.jpg"
    doc = tmp_path / "merger.md"
    doc.write_text(
        "---\ntitle: Will Tesla and SpaceX merge?\nslug: merger\n"
        "pillar: wealth\ntags: [stocks, tesla, spacex]\n"
        "publication_status: published\n"
        "hero_image_url: https://www.nasa.gov/test-image.jpg\n"
        "hero_image_alt: SpaceX rocket photographed in flight\n"
        "hero_image_credit: NASA photographer\n"
        "hero_image_source: https://www.nasa.gov/\n"
        "---\nResearch.",
        encoding="utf-8",
    )
    monkeypatch.setattr(news_images, "STATIC", tmp_path / "static")
    def stub_download(url, dest):
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b"sample-jpeg")
    monkeypatch.setattr(news_images, "download", stub_download)
    assert news_images.process(doc, "") == "pinned-url"
    assert "/static/images/evergreen/merger.jpg" in doc.read_text(encoding="utf-8")
    assert "NASA photographer" in doc.read_text(encoding="utf-8")


def test_inject_fields_replaces_wrapped_and_block_scalars(tmp_path):
    p = tmp_path / 'story.md'
    p.write_text('---\ntitle: Story\nimage_alt: old text\n  continued text\nimage_credit: |\n  Old credit\n  second line\nsources:\n- url: https://example.com\n---\nBody stays exactly.\n')
    _, raw, match = news_images.parse(p)
    news_images.inject_fields(p, raw, match, {'image_alt': 'New alt', 'image_credit': 'New credit'})
    meta, updated, _ = news_images.parse(p)
    assert meta['image_alt'] == 'New alt'
    assert meta['image_credit'] == 'New credit'
    assert meta['sources'] == [{'url': 'https://example.com'}]
    assert updated.endswith('Body stays exactly.\n')


def test_cache_restores_assets_without_network_and_invalidates_source(tmp_path, monkeypatch):
    from PIL import Image
    static = tmp_path / 'static'
    monkeypatch.setattr(news_images, 'STATIC', static)
    cache = tmp_path / 'cache'
    p = tmp_path / 'story.md'
    original = '---\ntitle: Story\nslug: story\nhero_image_url: https://example.com/one.jpg\n---\nBody.\n'
    p.write_text(original)
    calls = []
    def processor(path, api_key, force=False):
        calls.append(path.read_text())
        asset = static / 'images/story.jpg'
        asset.parent.mkdir(parents=True, exist_ok=True)
        Image.new('RGB', (30, 20), 'blue').save(asset)
        _, raw, match = news_images.parse(path)
        news_images.inject_fields(path, raw, match, {'image': '/static/images/story.jpg', 'social_image': '/static/images/story.jpg'})
        return 'pinned-url'
    monkeypatch.setattr(news_images, 'process', processor)
    assert news_images.process_cached(p, '', cache) == 'pinned-url'
    processed = p.read_text()
    (static / 'images/story.jpg').unlink()
    p.write_text(original)
    assert news_images.process_cached(p, '', cache) == 'skip:cached-images'
    assert len(calls) == 1 and p.read_text() == processed
    assert (static / 'images/story.jpg').is_file()
    p.write_text(original.replace('one.jpg', 'two.jpg'))
    assert news_images.process_cached(p, '', cache) == 'pinned-url'
    assert len(calls) == 2
    # A corrupt cached blob cannot pass as a successfully reused photograph.
    import json
    record = json.loads(next(cache.glob('*.json')).read_text())
    for entry in cache.glob('*.json'):
        for asset in json.loads(entry.read_text())['assets']:
            (cache / asset['sha']).write_bytes(b'corrupt')
    p.write_text(original)
    assert news_images.process_cached(p, '', cache) == 'pinned-url'
    assert len(calls) == 3


def test_pinned_photo_cache_survives_article_copy_edit_without_network(tmp_path, monkeypatch):
    from PIL import Image
    static = tmp_path / "static"
    cache = tmp_path / "verified-cache"
    monkeypatch.setattr(news_images, "STATIC", static)
    doc = tmp_path / "company.md"
    front = (
        "---\\ntitle: Company research\\nslug: company\\n"
        "hero_image_url: https://example.org/approved-photo.jpg\\n"
        "hero_image_alt: Approved archival company photograph\\n"
        "hero_image_credit: Named photographer / CC BY 2.0\\n"
        "hero_image_source: https://example.org/licence-record\\n"
        "---\\n"
    ).replace("\\n", "\n")
    doc.write_text(front + "Original body.", encoding="utf-8")

    def first_fetch(path, api_key, force=False):
        asset = static / "images/evergreen/company.jpg"
        asset.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (1200, 700)).save(asset)
        _, raw, match = news_images.parse(path)
        news_images.inject_fields(path, raw, match, {
            "image": "/static/images/evergreen/company.jpg",
            "social_image": "/static/images/evergreen/company.jpg",
            "image_alt": "Approved archival company photograph",
            "image_credit": "Named photographer / CC BY 2.0",
            "image_source": "https://example.org/licence-record",
        })
        return "pinned-url"

    monkeypatch.setattr(news_images, "process", first_fetch)
    assert news_images.process_cached(doc, "", cache) == "pinned-url"
    (static / "images/evergreen/company.jpg").unlink()
    doc.write_text(front + "Updated article body.", encoding="utf-8")

    def network_must_not_run(*args, **kwargs):
        raise AssertionError("Source-perfect approved photo should be restored without downloading")

    monkeypatch.setattr(news_images, "process", network_must_not_run)
    assert news_images.process_cached(doc, "", cache) == "skip:restored-approved-pinned-image"
    updated = doc.read_text(encoding="utf-8")
    assert "Updated article body." in updated
    assert "Original body." not in updated
    assert "Named photographer / CC BY 2.0" in updated
    with Image.open(static / "images/evergreen/company.jpg") as photo:
        assert photo.size == (1200, 700)


def test_pinned_photo_cache_rejects_changed_licence_provenance(tmp_path, monkeypatch):
    from PIL import Image
    static = tmp_path / "static"
    cache = tmp_path / "cache"
    monkeypatch.setattr(news_images, "STATIC", static)
    cache.mkdir()
    asset = static / "images/evergreen/company.jpg"
    asset.parent.mkdir(parents=True)
    Image.new("RGB", (1000, 600)).save(asset)
    import hashlib
    import json
    data = asset.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    (cache / sha).write_bytes(data)
    saved = ("---\\nslug: company\\nhero_image_url: https://example.org/photo.jpg\\n"
             "hero_image_alt: Accurate\\nhero_image_credit: Alice / CC BY\\n"
             "hero_image_source: https://example.org/record\\n"
             "image: /static/images/evergreen/company.jpg\\n"
             "social_image: /static/images/evergreen/company.jpg\\n"
             "image_alt: Accurate\\nimage_credit: Alice / CC BY\\n"
             "image_source: https://example.org/record\\n---\\nBody.").replace("\\n", "\n")
    (cache / "prior.json").write_text(json.dumps({
        "processed": saved,
        "assets": [{"path": "images/evergreen/company.jpg", "sha": sha}],
    }))
    asset.unlink()
    doc = tmp_path / "company.md"
    doc.write_text(saved.replace("Alice / CC BY", "Bob / CC BY", 1))
    assert not news_images.restore_pinned_photo_from_cache(doc, cache)
    assert not asset.exists()


@pytest.fixture
def pinned_portrait(tmp_path, monkeypatch):
    static = tmp_path / "static"
    monkeypatch.setattr(news_images, "STATIC", static)
    article = tmp_path / "portrait.md"
    asset = static / "images/evergreen/portrait.jpg"
    downloads = []

    # The red subject is near the top of an upright portrait. Store it sideways
    # with EXIF orientation, in CMYK, to exercise real photographic input.
    portrait = Image.new("CMYK", (800, 1600), (255, 255, 0, 0))
    ImageDraw.Draw(portrait).rectangle((0, 0, 799, 199), fill=(0, 255, 255, 0))
    stored = portrait.transpose(Image.Transpose.ROTATE_90)
    exif = stored.getexif()
    exif[274] = 6
    buffer = BytesIO()
    stored.save(buffer, format="JPEG", exif=exif)
    source_bytes = buffer.getvalue()

    def download(url, destination):
        downloads.append(url)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(source_bytes)

    def write_article(crop_yaml=None, body="Original body."):
        crop = "" if crop_yaml is None else f"hero_image_crop_y: {crop_yaml}\n"
        article.write_text(
            "---\ntitle: Portrait research\nslug: portrait\n"
            "publication_status: published\nrequire_pinned_hero: true\n"
            "hero_image_url: https://example.org/approved-portrait.jpg\n"
            "hero_image_alt: Archival company portrait\n"
            "hero_image_credit: Photographer / CC BY 4.0\n"
            "hero_image_source: https://example.org/licence-record\n"
            "image: /static/images/evergreen/portrait.jpg\n"
            + crop + "---\n" + body,
            encoding="utf-8",
        )

    monkeypatch.setattr(news_images, "download", download)
    return SimpleNamespace(
        article=article, asset=asset, cache=tmp_path / "cache",
        downloads=downloads, source_bytes=source_bytes, write_article=write_article,
    )


def test_pinned_top_crop_preserves_portrait_subject_after_exif_rotation(pinned_portrait):
    photo = pinned_portrait
    photo.write_article("0.0")

    assert news_images.process(photo.article, "") == "pinned-url"

    with Image.open(photo.asset) as result:
        assert result.size == (1600, 900)
        assert result.mode == "RGB" and result.format == "JPEG"
        assert result.getexif().get(274, 1) == 1
        red, green, blue = result.getpixel((800, 100))
        assert red > 200 and green < 50 and blue < 50
        # A centre crop would lose the top subject; the lower part stays blue.
        red, green, blue = result.getpixel((800, 800))
        assert blue > 200 and red < 50 and green < 50
    meta = news_images.parse(photo.article)[0]
    assert meta["hero_image_url"] == "https://example.org/approved-portrait.jpg"
    assert meta["image"] == meta["social_image"] == "/static/images/evergreen/portrait.jpg"
    assert meta["image_credit"] == "Photographer / CC BY 4.0"


def test_pinned_photo_without_crop_keeps_original_download_bytes(pinned_portrait):
    photo = pinned_portrait
    photo.write_article()

    assert news_images.process(photo.article, "") == "pinned-url"
    assert photo.asset.read_bytes() == photo.source_bytes


@pytest.fixture
def pinned_checkout(pinned_portrait):
    photo = pinned_portrait
    photo.write_article()
    photo.asset.parent.mkdir(parents=True)
    with Image.open(BytesIO(photo.source_bytes)) as original:
        original.thumbnail((120, 120))
        original.convert("RGB").save(photo.asset, format="JPEG")
    committed = photo.asset.read_bytes()
    assert committed != photo.source_bytes
    assert news_images.process_cached(photo.article, "", photo.cache) == "pinned-url"
    assert len(photo.downloads) == 1
    assert photo.asset.read_bytes() == photo.source_bytes
    return photo, committed


@pytest.mark.parametrize("body", ["Original body.", "Edited body."])
def test_fresh_checkout_of_committed_thumbnail_reuses_verified_photo(pinned_checkout, body):
    photo, committed = pinned_checkout
    # A runner restores the cache alongside a fresh checkout of both tracked files.
    # Repeat to exercise the exact entry saved after a successful copy-edit restore.
    for _ in range(2):
        photo.write_article(body=body)
        photo.asset.write_bytes(committed)
        news_images.process_cached(photo.article, "", photo.cache)
        assert len(photo.downloads) == 1
        assert photo.asset.read_bytes() == photo.source_bytes
        assert photo.article.read_text().endswith(body)
        assert news_images.parse(photo.article)[0]["image_source"] == "https://example.org/licence-record"


@pytest.mark.parametrize("body", ["Original body.", "Edited body."])
def test_changed_checkout_artwork_is_reprocessed(pinned_checkout, body):
    photo, _ = pinned_checkout
    photo.write_article(body=body)
    Image.new("RGB", (72, 48), "green").save(photo.asset, format="JPEG")
    assert news_images.process_cached(photo.article, "", photo.cache) == "pinned-url"
    assert len(photo.downloads) == 2
    assert photo.asset.read_bytes() == photo.source_bytes


def test_committed_thumbnail_cannot_restore_corrupt_approved_blob(pinned_checkout):
    photo, committed = pinned_checkout
    blob = photo.cache / hashlib.sha256(photo.source_bytes).hexdigest()
    # A different valid JPEG must fail digest verification even though it decodes.
    blob.write_bytes(committed)
    photo.write_article()
    photo.asset.write_bytes(committed)
    assert news_images.process_cached(photo.article, "", photo.cache) == "pinned-url"
    assert len(photo.downloads) == 2
    assert photo.asset.read_bytes() == blob.read_bytes() == photo.source_bytes


def test_committed_thumbnail_cannot_restore_changed_photo_credit(pinned_checkout):
    photo, committed = pinned_checkout
    photo.write_article()
    photo.article.write_text(photo.article.read_text().replace("Photographer / CC BY 4.0", "Updated credit"))
    photo.asset.write_bytes(committed)
    assert news_images.process_cached(photo.article, "", photo.cache) == "pinned-url"
    assert len(photo.downloads) == 2
    assert news_images.parse(photo.article)[0]["image_credit"] == "Updated credit"


@pytest.mark.parametrize(
    "tag,expected,download_count",
    [("automated-earnings", "skip:automated-earnings-text-only", 1), ("mag7-research", "pinned-url", 2)],
)
def test_changed_article_policy_precedes_pinned_photo_restore(pinned_checkout, tag, expected, download_count):
    photo, committed = pinned_checkout
    photo.write_article()
    frontmatter = photo.article.read_text().replace("slug: portrait\n", f"slug: portrait\ntags: [{tag}]\n")
    photo.article.write_text(frontmatter)
    photo.asset.write_bytes(committed)

    assert news_images.process_cached(photo.article, "", photo.cache) == expected
    assert len(photo.downloads) == download_count
    expected_image = committed if tag == "automated-earnings" else photo.source_bytes
    assert photo.asset.read_bytes() == expected_image


@pytest.mark.parametrize("before,after", [(None, "0.0"), ("0.0", "1.0"), ("0.0", None)])
def test_changed_crop_cannot_restore_previous_approved_photo(pinned_portrait, before, after):
    photo = pinned_portrait
    photo.write_article(before)
    assert news_images.process_cached(photo.article, "", photo.cache) == "pinned-url"
    photo.asset.unlink()
    photo.write_article(after, body="Updated article body.")

    assert not news_images.restore_pinned_photo_from_cache(photo.article, photo.cache)
    assert not photo.asset.exists()
    assert news_images.process_cached(photo.article, "", photo.cache) == "pinned-url"
    assert len(photo.downloads) == 2
    assert "Updated article body." in photo.article.read_text(encoding="utf-8")
    if after is None:
        assert photo.asset.read_bytes() == photo.source_bytes
    else:
        with Image.open(photo.asset) as result:
            assert result.size == (1600, 900)


def test_unchanged_zero_crop_restores_across_copy_edits(pinned_portrait):
    photo = pinned_portrait
    photo.write_article("0.0")
    assert news_images.process_cached(photo.article, "", photo.cache) == "pinned-url"
    expected = photo.asset.read_bytes()
    photo.asset.unlink()
    photo.write_article("0.0", body="Updated article body.")

    assert news_images.process_cached(photo.article, "", photo.cache) == "skip:restored-approved-pinned-image"
    assert photo.asset.read_bytes() == expected
    assert len(photo.downloads) == 1
    assert "Updated article body." in photo.article.read_text(encoding="utf-8")


@pytest.mark.parametrize("crop_yaml", ["-0.1", "1.1", ".nan", ".inf", "-.inf", '"0.5"', "true", "null"])
def test_invalid_crop_fails_closed_even_with_an_existing_image(pinned_portrait, crop_yaml):
    photo = pinned_portrait
    photo.write_article(crop_yaml)
    original = photo.article.read_text(encoding="utf-8")
    photo.asset.parent.mkdir(parents=True)
    photo.asset.write_bytes(photo.source_bytes)

    with pytest.raises(ValueError, match="hero_image_crop_y.*finite number between 0 and 1"):
        news_images.process(photo.article, "")
    with pytest.raises(ValueError, match="hero_image_crop_y.*finite number between 0 and 1"):
        news_images.process_cached(photo.article, "", photo.cache)
    assert not photo.downloads
    assert photo.article.read_text(encoding="utf-8") == original
    assert photo.asset.read_bytes() == photo.source_bytes
