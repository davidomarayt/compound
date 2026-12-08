from io import BytesIO

from PIL import Image, ImageFilter

from scripts import optimise_pages_payload as opt


def make_photo(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    photo = Image.effect_noise((1600, 1200), 45).filter(
        ImageFilter.GaussianBlur(1.2)).convert("RGB")
    photo.save(path, format="JPEG", quality=100)


def test_optimises_large_photo_preserving_geometry_quality_and_cache(tmp_path):
    photo = tmp_path / "photo.jpg"
    make_photo(photo)
    source = photo.read_bytes()
    cache = tmp_path / "cache"
    state, saved = opt.optimise_one(photo, cache)
    assert state == "optimised"
    assert saved == len(source) - photo.stat().st_size
    assert saved > 0.08 * len(source)
    with Image.open(BytesIO(source)) as original, Image.open(photo) as changed:
        assert changed.format == "JPEG"
        assert changed.size == original.size
        assert opt.psnr(original, changed) >= opt.MIN_PSNR
    changed_bytes = photo.read_bytes()
    photo.write_bytes(source)
    assert opt.optimise_one(photo, cache) == ("cache-hit", saved)
    assert photo.read_bytes() == changed_bytes


def test_rejects_bad_geometry_and_quality():
    original = Image.new("RGB", (400, 400), "white")
    original.format = "WEBP"
    def encoded(image):
        data = BytesIO()
        image.save(data, format="WEBP")
        return data.getvalue()
    for wrong in (Image.new("RGB", (401, 400), "white"),
                  Image.new("RGB", (400, 400), "black")):
        assert not opt.checked_candidate(original, encoded(wrong), 1_000_000, 1)


def test_protected_and_small_assets_unchanged(tmp_path):
    protected = tmp_path / (opt.PROTECTED[0] + ".jpg")
    make_photo(protected)
    source = protected.read_bytes()
    assert opt.optimise_one(protected) == ("protected", 0)
    assert protected.read_bytes() == source
    small = tmp_path / "small.webp"
    Image.new("RGB", (1200, 675), "white").save(small)
    source = small.read_bytes()
    assert opt.optimise_one(small) == ("small", 0)
    assert small.read_bytes() == source


def test_audit_and_optimisation_preserve_all_public_paths(tmp_path):
    public = tmp_path / "public"
    public.mkdir()
    (public / "index.html").write_text("<html>home</html>")
    original = public / "static/images/evergreen/photo.jpg"
    make_photo(original)
    clone = original.with_name("second-url.jpg")
    clone.write_bytes(original.read_bytes())
    logo = public / "static/images/logo.png"
    Image.new("RGBA", (30, 30), (10, 20, 30, 50)).save(logo)
    logo_bytes = logo.read_bytes()
    before = opt.inventory(public)
    paths = {p.relative_to(public) for p in public.rglob("*") if p.is_file()}
    assert "1;" in opt.duplicate_report(public)
    output = opt.run(public, tmp_path / "cache", workers=1)
    after = opt.inventory(public)
    assert after.files == before.files
    assert after.payload < before.payload
    assert paths == {p.relative_to(public) for p in public.rglob("*") if p.is_file()}
    assert logo.read_bytes() == logo_bytes
    assert (public / "index.html").read_text() == "<html>home</html>"
    assert "BEFORE:" in output and "AFTER:" in output
    assert "500,000,000" in output


def test_oversized_cover_uses_bounded_decode_and_preserves_metadata(tmp_path):
    p = tmp_path / "static/images/evergreen/large.jpg"
    p.parent.mkdir(parents=True)
    # Large enough to exercise the formerly skipped >16 MP JPEG path.
    photo = Image.effect_noise((1600, 1200), 55).filter(
        ImageFilter.GaussianBlur(0.7)).convert("RGB")
    exif = Image.Exif()
    exif[274] = 1
    exif[33432] = "Example licence credit"
    photo.resize((4800, 3600), Image.Resampling.BICUBIC).save(
        p, "JPEG", quality=100, exif=exif.tobytes())
    raw = p.read_bytes()
    with Image.open(BytesIO(raw)) as original:
        ref = opt.cover_reference(original, (1600, 1200))
        assert original.width * original.height <= opt.MAX_FULL_DECODE_PIXELS
        assert ref.size == (1600, 1200)
    cache = tmp_path / "cache"
    state, saved = opt.optimise_one(p, cache)
    assert state == "resized"
    assert saved > len(raw) * 0.5
    with Image.open(p) as result:
        assert result.size == (1600, 1200)
        assert result.format == "JPEG"
        assert result.getexif()[33432] == "Example licence credit"
        assert opt.psnr(ref, result) >= opt.MIN_PSNR
    changed = p.read_bytes()
    p.write_bytes(raw)
    assert opt.optimise_one(p, cache) == ("resized-cache-hit", saved)
    assert p.read_bytes() == changed


def test_discover_geometry_and_no_upscaling(tmp_path):
    assert opt.cover_dimensions(4800, 2700) == (1600, 900)
    assert opt.cover_dimensions(1200, 675) == (1200, 675)
    assert opt.cover_dimensions(3000, 6000) == (1200, 2400)
    p = tmp_path / "static/discover/article-16x9.webp"
    p.parent.mkdir(parents=True)
    Image.effect_noise((1200, 675), 45).convert("RGB").save(
        p, "WEBP", quality=100)
    opt.optimise_one(p)
    with Image.open(p) as result:
        assert result.size == (1200, 675)
        assert result.format == "WEBP"
