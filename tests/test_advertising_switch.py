from compound.site.build import _env, load_site_config

def test_advertising_switch_preserves_ids_and_removes_all_rendered_slots(settings, monkeypatch):
    monkeypatch.delenv("COMPOUND_AUDIT_MODE", raising=False)
    path = settings.content_dir / "site.yml"
    for enabled in (False, True):
        path.write_text(f"adsense:\n  enabled: {str(enabled).lower()}\n  client: ca-pub-test\n  slots:\n    article_top: '123'\n    stock_mid: '456'\n")
        cfg = load_site_config(settings.content_dir)["adsense"]
        assert cfg["client"] == "ca-pub-test"
        assert cfg["slots"]["stock_mid"] == "456"
        assert cfg["enabled"] is enabled
        env = _env(settings)
        assert bool(env.globals["adsense"]["client"]) is enabled
        html = env.get_template("_ad.html").render(slot=env.globals["adsense"]["slots"]["article_top"], name="top")
        assert ("adsbygoogle" in html) is enabled
        stock = env.get_template("_stock_inline_ad.html").render(slot=env.globals["adsense"]["slots"]["stock_mid"], name="stock", ads_allowed=True)
        assert ("adsbygoogle" in stock) is enabled

def test_legacy_config_defaults_to_enabled(settings):
    (settings.content_dir / "site.yml").write_text("adsense:\n  client: ca-pub-test\n")
    assert load_site_config(settings.content_dir)["adsense"]["enabled"] is True


def test_club_ad_free_switch_independent_of_master_switch(settings, monkeypatch):
    monkeypatch.delenv("COMPOUND_AUDIT_MODE", raising=False)
    path = settings.content_dir / "site.yml"
    for master in (False, True):
        for club in (False, True):
            path.write_text(f"adsense:\n  enabled: {str(master).lower()}\n  club_ad_free: {str(club).lower()}\n  client: ca-pub-test\n")
            cfg = load_site_config(settings.content_dir)["adsense"]
            assert cfg["club_ad_free"] is club
            effective = _env(settings).globals["adsense"]
            assert effective["club_ad_free"] is (master and club)
            assert bool(effective["client"]) is master
