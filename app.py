from flask import Flask, render_template, request, jsonify, redirect, url_for, abort, flash
from people import Student, Teacher, AnketaError
from registry import Registry

app = Flask(__name__)
app.secret_key = "secret-key"
app.json.ensure_ascii = False

FAYL = "anketa.txt"
zhurnal = Registry()

if not zhurnal.load(FAYL):
    print("ВНИМАНИЕ: файл не найден")

def sohranit():
    zhurnal.save_all(FAYL)

@app.route("/")
def index():
    return render_template("index.html", good=zhurnal.good, len_good=len(zhurnal.good), len_bad=len(zhurnal.bad))

@app.route("/anketi/<int:nomer>")
def anketa_stranica(nomer):
    p = zhurnal.poluchit(nomer)
    if p is None:
        abort(404, description="Анкета не найдена")
    return render_template("anketa.html", person=p, nomer=nomer)

@app.route("/statistika")
def statistika_stranica():
    roles, groups = zhurnal.stats()
    return render_template("statistika.html", roles=roles, groups=groups, bad=zhurnal.bad)

@app.route("/anketi/<int:nomer>/izmenit", methods=["GET", "POST"])
def izmenit(nomer):
    p = zhurnal.poluchit(nomer)
    if p is None:
        abort(404, description="Анкета не найдена")
    
    if request.method == "GET":
        # Вот тут исправление: передаем словарь вместо объекта p
        bylo = {
            "tip": p.TIP,
            "fio": p.fio,
            "mail": p.email,
            "phone": p.phone,
            "extra": p.extra()
        }
        return render_template("forma.html", zagolovok=f"Изменить анкету №{nomer}", deystvie=url_for("izmenit", nomer=nomer), bylo=bylo)
    
    tip = request.form.get("tip")
    fio = request.form.get("fio", "")
    mail = request.form.get("mail", "")
    phone = request.form.get("phone", "")
    extra = request.form.get("extra", "")
    
    try:
        if tip == "s":
            novaya = Student(fio, mail, phone, extra)
        elif tip == "t":
            novaya = Teacher(fio, mail, phone, extra)
        else:
            raise AnketaError("неизвестный тип")
        
        zhurnal.zamenit(nomer, novaya)
        sohranit()
        flash(f"Анкета №{nomer} изменена.")
        return redirect(url_for("anketa_stranica", nomer=nomer))
    except AnketaError as e:
        return render_template("forma.html", zagolovok=f"Изменить анкету №{nomer}", deystvie=url_for("izmenit", nomer=nomer), bylo={"tip": tip, "fio": fio, "mail": mail, "phone": phone, "extra": extra}, oshibka=str(e)), 400

@app.route("/anketi/<int:nomer>/udalit", methods=["GET", "POST"])
def udalit_stranica(nomer):
    p = zhurnal.poluchit(nomer)
    if p is None:
        abort(404, description="Анкета не найдена")
    
    if request.method == "GET":
        return render_template("udalit.html", person=p, nomer=nomer)
    
    ubrannaya = zhurnal.udalit(nomer)
    sohranit()
    flash(f"Анкета «{ubrannaya.fio}» удалена.")
    return redirect(url_for("index"))

@app.route("/dobavit", methods=["GET", "POST"])
def dobavit():
    if request.method == "GET":
        return render_template("forma.html", zagolovok="Добавить анкету", deystvie=url_for("dobavit"), bylo=None)
    
    tip = request.form.get("tip")
    fio = request.form.get("fio", "")
    mail = request.form.get("mail", "")
    phone = request.form.get("phone", "")
    extra = request.form.get("extra", "")
    
    try:
        if tip == "s":
            p = Student(fio, mail, phone, extra)
        elif tip == "t":
            p = Teacher(fio, mail, phone, extra)
        else:
            raise AnketaError("неизвестный тип")
        
        zhurnal.add(p)
        sohranit()
        flash(f"Анкета «{p.fio}» добавлена.")
        nomer = len(zhurnal.good)
        return redirect(url_for("anketa_stranica", nomer=nomer))
    except AnketaError as e:
        return render_template("forma.html", zagolovok="Добавить анкету", deystvie=url_for("dobavit"), bylo={"tip": tip, "fio": fio, "mail": mail, "phone": phone, "extra": extra}, oshibka=str(e)), 400

@app.route("/api/anketi")
def api_anketi():
    rol = request.args.get("rol")
    if rol == "студент":
        data = [p for p in zhurnal.good if isinstance(p, Student)]
    elif rol == "преподаватель":
        data = [p for p in zhurnal.good if isinstance(p, Teacher)]
    else:
        data = zhurnal.good
    
    result = []
    for i, p in enumerate(data, 1):
        result.append({"nomer": i, "fio": p.fio, "rol": p.role(), "extra": p.extra(), "phone": p.masked_phone()})
    return jsonify(result)

@app.route("/api/anketi/<int:nomer>", methods=["DELETE"])
def api_udalit(nomer):
    p = zhurnal.poluchit(nomer)
    if p is None:
        return jsonify({"oshibka": "анкета не найдена"}), 404
    zhurnal.udalit(nomer)
    sohranit()
    return jsonify({"status": "удалено", "fio": p.fio})

@app.route("/api/statistika")
def api_statistika():
    roles, groups = zhurnal.stats()
    return jsonify({"prinyato": len(zhurnal.good), "otkloneno": len(zhurnal.bad), "roli": roles, "gruppy": groups})

@app.errorhandler(404)
def net_stranicy(e):
    return render_template("oshibka.html", soobshenie="Страница не найдена"), 404

if __name__ == "__main__":
    app.run(debug=True)