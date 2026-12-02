from flask import Flask, render_template, request, jsonify, redirect, url_for
from people import Student, Teacher, AnketaError
from registry import Registry

app = Flask(__name__)
app.json.ensure_ascii = False

zhurnal = Registry()
if not zhurnal.load("anketa.txt"):
    print("ВНИМАНИЕ: файл не найден, журнал пуст")

def get_anketa_po_nomeru(nomer):
    if 1 <= nomer <= len(zhurnal.good):
        return zhurnal.good[nomer - 1]
    return None

@app.route("/")
def index():
    return render_template("index.html", 
                           good=zhurnal.good, 
                           len_good=len(zhurnal.good),
                           len_bad=len(zhurnal.bad))

@app.route("/anketi/<int:nomer>")
def anketa_stranica(nomer):
    p = get_anketa_po_nomeru(nomer)
    if p is None:
        return render_template("oshibka.html", soobshenie="Анкета не найдена"), 404
    return render_template("anketa.html", person=p, nomer=nomer)

@app.route("/gruppa/<gruppa>")
def gruppa_stranica(gruppa):
    stud = [p for p in zhurnal.good if isinstance(p, Student) and p.group == gruppa]
    return render_template("index.html", good=stud, len_good=len(stud), len_bad=0)

@app.route("/statistika")
def statistika_stranica():
    roles, groups = zhurnal.stats()
    return render_template("statistika.html", roles=roles, groups=groups, bad=zhurnal.bad)

@app.route("/dobavit", methods=["GET", "POST"])
def dobavit_stranica():
    if request.method == "GET":
        return render_template("dobavit.html", dannye={})
    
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
        nomer = len(zhurnal.good)
        return redirect(url_for("anketa_stranica", nomer=nomer))
    except AnketaError as e:
        return render_template("dobavit.html", 
                               dannye={"tip": tip, "fio": fio, "mail": mail, "phone": phone, "extra": extra},
                               oshibka=str(e)), 400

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
        result.append({
            "nomer": i, "fio": p.fio, "rol": p.role(), "extra": p.extra(), "phone": p.masked_phone()
        })
    return jsonify(result)

@app.route("/api/anketi/<int:nomer>")
def api_anketa(nomer):
    p = get_anketa_po_nomeru(nomer)
    if p is None:
        return jsonify({"oshibka": "анкета не найдена"}), 404
    return jsonify({"nomer": nomer, "fio": p.fio, "rol": p.role(), "extra": p.extra(), "phone": p.masked_phone()})

@app.route("/api/statistika")
def api_statistika():
    roles, groups = zhurnal.stats()
    return jsonify({"prinyato": len(zhurnal.good), "otkloneno": len(zhurnal.bad), "roli": roles, "gruppy": groups})

@app.route("/api/brak")
def api_brak():
    return jsonify([{"nomer": b[0], "stroka": b[1], "prichina": b[2]} for b in zhurnal.bad])

@app.route("/api/anketi", methods=["POST"])
def api_dobavit():
    data = request.get_json()
    if not data:
        return jsonify({"oshibka": "нет данных"}), 400
    
    tip = data.get("tip")
    fio = data.get("fio", "")
    mail = data.get("mail", "")
    phone = data.get("phone", "")
    extra = data.get("gruppa") or data.get("kafedra") or ""
    
    try:
        if tip == "s":
            p = Student(fio, mail, phone, extra)
        elif tip == "t":
            p = Teacher(fio, mail, phone, extra)
        else:
            raise AnketaError("неизвестный тип")
        zhurnal.add(p)
        return jsonify({"status": "добавлено", "fio": p.fio}), 201
    except AnketaError as e:
        return jsonify({"oshibka": str(e)}), 400

@app.errorhandler(404)
def net_stranicy(e):
    return jsonify({"oshibka": "такого адреса нет"}), 404

if __name__ == "__main__":
    app.run(debug=True)