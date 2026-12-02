import pytest
import razminka_app

def test_glavnaya():
    klient = razminka_app.app.test_client()
    r = klient.get("/")
    assert r.status_code == 200
    assert "Иванов" in r.get_data(as_text=True)

def test_udalit_get_ne_menyaet():
    klient = razminka_app.app.test_client()
    len_before = len(razminka_app.SPISOK)
    r = klient.get("/udalit/1")
    assert r.status_code == 200
    assert len(razminka_app.SPISOK) == len_before

def test_udalit_post_redirekt():
    klient = razminka_app.app.test_client()
    r = klient.post("/udalit/1")
    assert r.status_code == 302