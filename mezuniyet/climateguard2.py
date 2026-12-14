from flask import Flask, render_template, request, redirect, url_for, session
import random
app = Flask(__name__)
app.secret_key = "climateguard"

questions = [
    ["İklim değişikliğinin önemli nedenlerinden biri nedir?",
     ["Fosil yakıtlar", "Kitap okumak", "Geri dönüşüm"], 0],

    ["Hangisi yenilenebilir enerji kaynağıdır?",
     ["Kömür", "Güneş enerjisi", "Petrol"], 1],

    ["Ormanları korumak neden önemlidir?",
     ["Canlılara yaşam alanı sağlar", "Plastik üretir", "Suyu kirletir"], 0],

    ["Hangisi enerji tasarrufu sağlar?",
     ["Işıkları kapatmak", "Cihazları açık bırakmak", "Suyu boşa akıtmak"], 0],

    ["Karbondioksit hangi gruptadır?",
     ["Sera gazı", "Metal", "Vitamin"], 0],

    ["Küresel ısınmanın sonuçlarından biri nedir?",
     ["Buzulların erimesi", "Daha fazla orman oluşması",
      "Okyanusların küçülmesi"], 0],

    ["Plastik atıkları azaltmak için ne yapmalıyız?",
     ["Tek kullanımlık plastikleri artırmalıyız",
      "Bez çanta kullanmalıyız", "Çöpleri doğaya atmalıyız"], 1],

    ["Aşağıdakilerden hangisi sera gazıdır?",
     ["Oksijen", "Azot", "Karbondioksit"], 2],

    ["Su tasarrufu için hangisini yapmalıyız?",
     ["Diş fırçalarken musluğu kapatmalıyız",
      "Suyu açık bırakmalıyız", "Gereksiz yere duş almalıyız"], 0],

    ["Ağaçlar atmosferdeki hangi gazı kullanır?",
     ["Karbondioksit", "Helyum", "Hidrojen"], 0],

    ["Hangisi çevre dostu ulaşım aracıdır?",
     ["Tek kişilik otomobil", "Bisiklet", "Uçak"], 1],

    ["Geri dönüşümün faydası nedir?",
     ["Atıkları artırır", "Doğal kaynakları korur",
      "Hava kirliliğini artırır"], 1],

    ["Enerji tasarruflu ampuller ne sağlar?",
     ["Daha fazla enerji tüketir", "Enerji tasarrufu sağlar",
      "Suyu kirletir"], 1],

    ["İklim değişikliği hangi alanı etkileyebilir?",
     ["Tarımı", "Sadece oyuncakları", "Sadece kitapları"], 0],

    ["Yenilenebilir enerji kaynaklarından biri hangisidir?",
     ["Doğal gaz", "Petrol", "Rüzgâr enerjisi"], 2],

    ["Kompost ne işe yarar?",
     ["Organik atıkları değerlendirmeye", "Plastik üretmeye",
      "Hava kirliliğini artırmaya"], 0],

    ["Elektrikli cihazları kullanmadığımızda ne yapmalıyız?",
     ["Açık bırakmalıyız", "Fişini çekmeli veya kapatmalıyız",
      "Daha fazla çalıştırmalıyız"], 1],

    ["Denizlerin kirlenmesi hangi canlıları etkiler?",
     ["Deniz canlılarını", "Sadece ağaçları", "Hiçbir canlıyı"], 0],

    ["İklim değişikliğiyle mücadelede bireyler ne yapabilir?",
     ["Enerji tasarrufu yapabilir", "Çöpleri doğaya atabilir",
      "Suyu israf edebilir"], 0],

    ["Güneş panelleri hangi enerjiyi kullanır?",
     ["Güneş ışığını", "Kömürü", "Petrolü"], 0]
]

rewards = [
    ["Ağaç Rozeti", "🌳", 50],
    ["Gezegen Avatarı", "🌍", 100],
    ["Orman Teması", "🌲", 200],
    ["Altın Şampiyon", "👑", 300]
]


def prepare():
    if "coins" not in session:
        session["coins"] = 0
        session["trees"] = 0
        session["owned"] = []


def add_coins(amount):
    session["coins"] += amount


def buy_tree():
    if session["coins"] >= 30:
        session["coins"] -= 30
        session["trees"] += 1
        return "Bir ağaç diktin! 🌳"
    return "Yeterli EcoCoin'in yok!"


@app.route("/")
def home():
    prepare()
    return render_template(
        "index.html",
        coins=session["coins"],
        trees=session["trees"],
        rewards=rewards,
        owned=session["owned"],
        message=request.args.get("message", "")
    )


@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    prepare()

    if "quiz_order" not in session:
        order = list(range(len(questions)))
        random.shuffle(order)
        session["quiz_order"] = order
        session["quiz_position"] = 0

    order = session["quiz_order"]
    position = session["quiz_position"]
    message = ""

    if request.method == "POST":
        number = int(request.form["number"])
        answer = int(request.form["answer"])

        if number == order[position]:
            if answer == questions[number][2]:
                add_coins(10)
                message = "Doğru! 10 EcoCoin kazandın! 🌱"
            else:
                message = "Yanlış cevap! 🌍"

            position += 1

            if position >= len(questions):
                order = list(range(len(questions)))
                random.shuffle(order)
                position = 0
                message += " Tüm soruları bitirdin! Yeni tur başladı! 🎉"

            session["quiz_order"] = order
            session["quiz_position"] = position

    number = order[position]

    return render_template(
        "quiz.html",
        questions=questions,
        number=number,
        message=message,
        coins=session["coins"]
    )


@app.route("/tree", methods=["POST"])
def tree():
    prepare()
    message = buy_tree()
    return redirect(url_for("home", message=message))


@app.route("/buy/<int:number>", methods=["POST"])
def buy(number):
    prepare()

    if 0 <= number < len(rewards):
        reward = rewards[number]

        if number in session["owned"]:
            message = "Bu ödüle zaten sahipsin!"
        elif session["coins"] >= reward[2]:
            session["coins"] -= reward[2]
            owned = session["owned"]
            owned.append(number)
            session["owned"] = owned
            message = reward[0] + " açıldı! 🎉"
        else:
            message = "Yeterli EcoCoin'in yok!"
    else:
        message = "Ödül bulunamadı!"

    return redirect(url_for("home", message=message))


if __name__ == "__main__":
    app.run(debug=True)
