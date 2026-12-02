import pytest
import app as prilozhenie
from people import Student, Teacher
from registry import Registry

STROKI = (
    "s;иванов иван петрович;ivanov@mail.ru;89211112233;09c33\n"
    "t;петров пётр сергеевич;petrov@voenmeh.ru;89217654321;Кафедра И9\n"
    "s;сидорова анна;sidorova@mail.ru;89219998877;09c34\n"
    "плохая строка без всего\n"
)

@pytest.fixture
def klient(tmp_path):
    fayl = tmp_path / "anketa.txt"
    fayl.write_text(STROKI, encoding="utf-8")
    prilozhenie.FAYL = str(fayl)
    prilozhenie.zhurnal = Registry()
    prilozhenie.zhurnal.load(str(fayl))
    prilozhenie.app.config["TESTING"] = True
    return prilozhenie.app.test_client()

def test_glavnaya(klient):
    assert klient.get("/").status_code == 200
    assert "Иванов" in klient.get("/").get_data(as_text=True)

def test_anketa_ok(klient):
    assert klient.get("/anketi/1").status_code == 200

def test_anketa_404(klient):
    assert klient.get("/anketi/99").status_code == 404

def test_dobavit_get(klient):
    assert klient.get("/dobavit").status_code == 200

def test_dobavit_post_ok(klient):
    r = klient.post("/dobavit", data={"tip": "s", "fio": "новый студент", "mail": "a@b.ru", "phone": "89211112233", "extra": "09c33"})
    assert r.status_code == 302
    assert len(prilozhenie.zhurnal.good) == 4

def test_dobavit_post_bad(klient):
    r = klient.post("/dobavit", data={"tip": "s", "fio": "н", "mail": "a@b.ru", "phone": "89211112233", "extra": "09c33"})
    assert r.status_code == 400
    assert len(prilozhenie.zhurnal.good) == 3

def test_izmenit_get(klient):
    r = klient.get("/anketi/1/izmenit")
    assert r.status_code == 200
    assert "Иванов" in r.get_data(as_text=True)

def test_izmenit_post_ok(klient):
    r = klient.post("/anketi/1/izmenit", data={"tip": "s", "fio": "новый студент", "mail": "a@b.ru", "phone": "89211112233", "extra": "09c33"})
    assert r.status_code == 302
    assert prilozhenie.zhurnal.good[0].fio == "Новый Студент"

def test_izmenit_post_bad(klient):
    r = klient.post("/anketi/1/izmenit", data={"tip": "s", "fio": "н", "mail": "a@b.ru", "phone": "89211112233", "extra": "09c33"})
    assert r.status_code == 400
    assert prilozhenie.zhurnal.good[0].fio == "Иванов Иван Петрович"

def test_udalit_get(klient):
    r = klient.get("/anketi/1/udalit")
    assert r.status_code == 200
    assert len(prilozhenie.zhurnal.good) == 3

def test_udalit_post(klient):
    r = klient.post("/anketi/1/udalit")
    assert r.status_code == 302
    assert len(prilozhenie.zhurnal.good) == 2

def test_udalit_sdvig(klient):
    klient.post("/anketi/1/udalit")
    assert prilozhenie.zhurnal.good[0].fio == "Петров Пётр Сергеевич"

def test_save_izmenenie(klient, tmp_path):
    klient.post("/anketi/1/izmenit", data={"tip": "s", "fio": "тест тестович", "mail": "a@b.ru", "phone": "89211112233", "extra": "09c33"})
    text = (tmp_path / "anketa.txt").read_text(encoding="utf-8")
    assert "Тест" in text

def test_save_udalit(klient, tmp_path):
    klient.post("/anketi/1/udalit")
    text = (tmp_path / "anketa.txt").read_text(encoding="utf-8")
    assert "Иванов" not in text

def test_save_brak(klient, tmp_path):
    klient.post("/anketi/1/izmenit", data={"tip": "s", "fio": "тест", "mail": "a@b.ru", "phone": "89211112233", "extra": "09c33"})
    text = (tmp_path / "anketa.txt").read_text(encoding="utf-8")
    assert "плохая строка без всего" in text

def test_api_udalit(klient):
    r = klient.delete("/api/anketi/1")
    assert r.status_code == 200
    assert r.json["status"] == "удалено"

def test_api_udalit_404(klient):
    r = klient.delete("/api/anketi/99")
    assert r.status_code == 404

def test_flash(klient):
    r = klient.post("/anketi/1/izmenit", data={"tip": "s", "fio": "тест тестович", "mail": "a@b.ru", "phone": "89211112233", "extra": "09c33"}, follow_redirects=True)
    assert "изменена" in r.get_data(as_text=True)

def test_404(klient):
    assert klient.get("/net-takogo-adresa").status_code == 404

def test_empty_registry(klient):
    prilozhenie.zhurnal.good = []
    assert klient.get("/").status_code == 200
    assert "Анкет нет" in klient.get("/").get_data(as_text=True)