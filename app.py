import os
import json
import uuid
from datetime import datetime
from functools import wraps
from werkzeug.utils import secure_filename
from flask import (Flask, render_template, request, redirect,
                   url_for, session, jsonify, send_from_directory, abort)

app = Flask(__name__, template_folder='templates')
app.secret_key = os.environ.get('SESSION_SECRET', 'dev-secret-ifrn')

ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'IFRN2026')
DATA_DIR = 'data'
TURMAS_FILE  = os.path.join(DATA_DIR, 'turmas.json')
ENG_FILE     = os.path.join(DATA_DIR, 'engajamento.json')
SLIDES_FILE  = os.path.join(DATA_DIR, 'slides.json')
PERFIL_FILE  = os.path.join(DATA_DIR, 'perfil.json')
CARDS_FILE   = os.path.join(DATA_DIR, 'cards.json')
SLIDES_IMG_DIR  = os.path.join('assets', 'imgs', 'page')
PROFILE_IMG_DIR = os.path.join('assets', 'imgs', 'other')
ALLOWED_IMG   = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

CHECKLIST_ITEMS = [
    "Fez a atividade sugerida para casa?",
    "Acessou o GSA/materiais desde a última aula?",
    "Tem dúvidas anotadas sobre o último conteúdo?",
    "Faltou à última aula?",
    "Aluno recém chegado à turma?",
    "Precisa de suporte? (NAPNE / Serviço Social / ETEP)",
    "Responsáveis acompanharam a atividade?",
]

def load_json(path, default):
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return default

def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated

# ── Static pages ────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/sobre')
def sobre():
    return send_from_directory('.', 'sobre.html')

@app.route('/blog')
def blog():
    return send_from_directory('.', 'blog.html')

@app.route('/cronogramas')
def cronogramas():
    return send_from_directory('.', 'cronogramas.html')

@app.route('/cronogramas/dcv1-matutino')
def dcv1_matutino():
    return send_from_directory('.', 'dcv1_matutino.html')

@app.route('/cronogramas/dcv1-vespertino')
def dcv1_vespertino():
    return send_from_directory('.', 'dcv1_vespertino.html')

@app.route('/cronogramas/planweb-matutino')
def planweb_matutino():
    return send_from_directory('.', 'planweb_matutino.html')

@app.route('/cronogramas/planweb-vespertino')
def planweb_vespertino():
    return send_from_directory('.', 'planweb_vespertino.html')

@app.route('/assets/<path:filename>')
def static_assets(filename):
    return send_from_directory('assets', filename)

@app.route('/attached_assets/<path:filename>')
def attached_assets(filename):
    return send_from_directory('attached_assets', filename)

# ── Admin auth ──────────────────────────────────────────────────────────────

@app.route('/admin')
def admin():
    if session.get('admin_logged_in'):
        return redirect(url_for('admin_dashboard'))
    return redirect(url_for('admin_login'))

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    error = None
    if request.method == 'POST':
        if request.form.get('password') == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        error = 'Senha incorreta. Tente novamente.'
    return render_template('admin/login.html', error=error)

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin_login'))

# ── Admin dashboard ─────────────────────────────────────────────────────────

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    turmas = load_json(TURMAS_FILE, {"turmas": []})["turmas"]
    eng    = load_json(ENG_FILE,    {"sessoes": []})["sessoes"]
    for t in turmas:
        tid = t['id']
        sess = [s for s in eng if s['turma_id'] == tid]
        t['total_sessoes'] = len(sess)
        t['total_alunos']  = len(t.get('alunos', []))
        if sess:
            sess.sort(key=lambda s: s['data_aula'])
            t['ultima_sessao'] = sess[-1]['data_aula'][:10]
        else:
            t['ultima_sessao'] = None
    return render_template('admin/dashboard.html', turmas=turmas)

@app.route('/admin/turma/<turma_id>')
@admin_required
def admin_turma(turma_id):
    all_turmas = load_json(TURMAS_FILE, {"turmas": []})["turmas"]
    turma = next((t for t in all_turmas if t['id'] == turma_id), None)
    if not turma:
        abort(404)
    eng    = load_json(ENG_FILE, {"sessoes": []})["sessoes"]
    sessoes = [s for s in eng if s['turma_id'] == turma_id]
    sessoes.sort(key=lambda s: s['data_aula'], reverse=True)
    return render_template('admin/turma.html',
                           turma=turma,
                           sessoes=sessoes,
                           checklist_items=CHECKLIST_ITEMS)

# ── API: Alunos ─────────────────────────────────────────────────────────────

@app.route('/api/turma/<turma_id>/aluno', methods=['POST'])
@admin_required
def add_aluno(turma_id):
    data = request.get_json()
    db = load_json(TURMAS_FILE, {"turmas": []})
    for t in db["turmas"]:
        if t['id'] == turma_id:
            aluno = {
                "id": str(uuid.uuid4())[:8],
                "nome": data.get("nome", "").strip(),
                "matricula": data.get("matricula", "").strip(),
            }
            t.setdefault("alunos", []).append(aluno)
            save_json(TURMAS_FILE, db)
            return jsonify({"ok": True, "aluno": aluno})
    return jsonify({"ok": False, "erro": "Turma não encontrada"}), 404

@app.route('/api/turma/<turma_id>/aluno/<aluno_id>', methods=['DELETE'])
@admin_required
def remove_aluno(turma_id, aluno_id):
    db = load_json(TURMAS_FILE, {"turmas": []})
    for t in db["turmas"]:
        if t['id'] == turma_id:
            t["alunos"] = [a for a in t.get("alunos", []) if a["id"] != aluno_id]
            save_json(TURMAS_FILE, db)
            return jsonify({"ok": True})
    return jsonify({"ok": False, "erro": "Turma não encontrada"}), 404

# ── API: Sessões de engajamento ──────────────────────────────────────────────

@app.route('/api/sessao', methods=['POST'])
@admin_required
def save_sessao():
    data = request.get_json()
    eng  = load_json(ENG_FILE, {"sessoes": []})
    sessao = {
        "id":         str(uuid.uuid4()),
        "turma_id":   data["turma_id"],
        "data_aula":  data["data_aula"],
        "checklist":  data["checklist"],
        "criado_em":  datetime.utcnow().isoformat(),
    }
    eng["sessoes"].append(sessao)
    save_json(ENG_FILE, eng)
    return jsonify({"ok": True, "id": sessao["id"]})

@app.route('/api/sessao/<sessao_id>', methods=['PUT'])
@admin_required
def update_sessao(sessao_id):
    data = request.get_json()
    eng  = load_json(ENG_FILE, {"sessoes": []})
    for s in eng["sessoes"]:
        if s["id"] == sessao_id:
            s["checklist"] = data.get("checklist", s["checklist"])
            s["data_aula"] = data.get("data_aula",  s["data_aula"])
            break
    save_json(ENG_FILE, eng)
    return jsonify({"ok": True})

@app.route('/api/sessao/<sessao_id>', methods=['DELETE'])
@admin_required
def delete_sessao(sessao_id):
    eng = load_json(ENG_FILE, {"sessoes": []})
    eng["sessoes"] = [s for s in eng["sessoes"] if s["id"] != sessao_id]
    save_json(ENG_FILE, eng)
    return jsonify({"ok": True})

# ── API: Slides do carrossel ─────────────────────────────────────────────────

DEFAULT_SLIDES = [
    {"id":"combinados","badge":"Combinados","title":"O que a gente acertou junto.",
     "desc":"As regras da aula — pontualidade, celular, entregas — tudo que foi combinado para a turma funcionar bem.","img":"hero-slide-combinados.png"},
    {"id":"aulas","badge":"Aulas 2026.1","title":"Parceiro de aula.",
     "desc":"Tudo que você precisa para arrasar nas aulas — reunido aqui.","img":"hero-slide-aulas.png"},
    {"id":"repertorio","badge":"Repertório","title":"Sem repertório, não tem aula de verdade.",
     "desc":"Para uma aula acontecer de verdade, precisamos de contexto. Por isso é importante a cadência semanal.","img":"hero-slide-repertorio.png"},
    {"id":"agenda","badge":"Agenda","title":"Nada te pega de surpresa.",
     "desc":"Aulas, provas e prazos — tudo visível para você, sua família e a ETEP.","img":"hero-slide-agenda.png"},
]

@app.route('/api/slides')
def api_slides_get():
    data = load_json(SLIDES_FILE, {"slides": DEFAULT_SLIDES})
    return jsonify(data["slides"])

@app.route('/api/slides', methods=['PUT'])
@admin_required
def api_slides_put():
    slides = request.get_json()
    if not isinstance(slides, list):
        return jsonify({"ok": False, "erro": "Formato inválido"}), 400
    save_json(SLIDES_FILE, {"slides": slides})
    return jsonify({"ok": True})

@app.route('/api/slides/upload-image', methods=['POST'])
@admin_required
def api_slides_upload():
    f = request.files.get('image')
    if not f or f.filename == '':
        return jsonify({"ok": False, "erro": "Nenhum arquivo enviado"}), 400
    ext = f.filename.rsplit('.', 1)[-1].lower()
    if ext not in ALLOWED_IMG:
        return jsonify({"ok": False, "erro": "Formato não permitido"}), 400
    filename = 'hero-slide-' + str(uuid.uuid4())[:8] + '.' + ext
    os.makedirs(SLIDES_IMG_DIR, exist_ok=True)
    f.save(os.path.join(SLIDES_IMG_DIR, filename))
    return jsonify({"ok": True, "filename": filename})

@app.route('/admin/slides')
@admin_required
def admin_slides():
    data = load_json(SLIDES_FILE, {"slides": DEFAULT_SLIDES})
    return render_template('admin/slides.html', slides=data["slides"])

# ── API: Perfil ──────────────────────────────────────────────────────────────

DEFAULT_PERFIL = {
    "foto": "img-other-1.png", "nome": "Prof.ª Ivana dos Santos",
    "nome_completo": "Prof.ª Ivana dos Santos de Lima e Souza Costa",
    "cargo": "Professora de Design Gráfico & Multimídia",
    "instituicao": "IFRN — Campus Natal Centro Histórico",
    "email": "ivana.santos@ifrn.edu.br", "lattes": "https://lattes.cnpq.br/",
    "bio": "Professora de Design Gráfico e Multimídia no IFRN — Campus Natal Centro Histórico.",
    "areas": ["Tipografia", "Design Editorial", "Cultura Visual", "Identidade Visual", "Pedagogia do Design"],
    "trajetoria": []
}

@app.route('/api/perfil')
def api_perfil_get():
    return jsonify(load_json(PERFIL_FILE, DEFAULT_PERFIL))

@app.route('/api/perfil', methods=['PUT'])
@admin_required
def api_perfil_put():
    save_json(PERFIL_FILE, request.get_json())
    return jsonify({"ok": True})

@app.route('/api/perfil/upload-foto', methods=['POST'])
@admin_required
def api_perfil_upload():
    f = request.files.get('image')
    if not f or f.filename == '':
        return jsonify({"ok": False, "erro": "Nenhum arquivo"}), 400
    ext = f.filename.rsplit('.', 1)[-1].lower()
    if ext not in ALLOWED_IMG:
        return jsonify({"ok": False, "erro": "Formato não permitido"}), 400
    filename = 'perfil-foto-' + str(uuid.uuid4())[:8] + '.' + ext
    os.makedirs(PROFILE_IMG_DIR, exist_ok=True)
    f.save(os.path.join(PROFILE_IMG_DIR, filename))
    return jsonify({"ok": True, "filename": filename})

@app.route('/admin/perfil')
@admin_required
def admin_perfil():
    perfil = load_json(PERFIL_FILE, DEFAULT_PERFIL)
    return render_template('admin/perfil.html', perfil=perfil)

# ── API: Cards ────────────────────────────────────────────────────────────────

DEFAULT_CARDS = [
    {"img":"img-100.png","link":"#materiais","title":"Repertório semanal — por que importa nas aulas","sub":"Método · 2 min leitura"},
    {"img":"img-101.png","link":"#calendario","title":"Agenda 2026.1 — datas, provas e prazos","sub":"Organização · 1 min leitura"},
    {"img":"img-102.png","link":"#dinamica","title":"Combinados — o que acertamos juntos","sub":"Convivência · 2 min leitura"},
]

@app.route('/api/cards')
def api_cards_get():
    data = load_json(CARDS_FILE, {"cards": DEFAULT_CARDS})
    return jsonify(data["cards"])

@app.route('/api/cards', methods=['PUT'])
@admin_required
def api_cards_put():
    cards = request.get_json()
    if not isinstance(cards, list):
        return jsonify({"ok": False, "erro": "Formato inválido"}), 400
    save_json(CARDS_FILE, {"cards": cards})
    return jsonify({"ok": True})

@app.route('/api/cards/upload-image', methods=['POST'])
@admin_required
def api_cards_upload():
    f = request.files.get('image')
    if not f or f.filename == '':
        return jsonify({"ok": False, "erro": "Nenhum arquivo"}), 400
    ext = f.filename.rsplit('.', 1)[-1].lower()
    if ext not in ALLOWED_IMG:
        return jsonify({"ok": False, "erro": "Formato não permitido"}), 400
    filename = 'card-' + str(uuid.uuid4())[:8] + '.' + ext
    os.makedirs(SLIDES_IMG_DIR, exist_ok=True)
    f.save(os.path.join(SLIDES_IMG_DIR, filename))
    return jsonify({"ok": True, "filename": filename})

@app.route('/admin/cards')
@admin_required
def admin_cards():
    data = load_json(CARDS_FILE, {"cards": DEFAULT_CARDS})
    return render_template('admin/cards.html', cards=data["cards"])

# ── API: Comunicados (Avisos) ─────────────────────────────────────────────────

AVISOS_FILE  = os.path.join(DATA_DIR, 'avisos.json')
SEMANA_FILE  = os.path.join(DATA_DIR, 'semana.json')

TIPO_LABELS = {
    'boas-vindas': 'Boas-vindas',
    'aviso':       'Aviso',
    'video':       'Vídeo',
    'tutorial':    'Tutorial',
    'classroom':   'Classroom',
}

@app.route('/api/avisos')
def api_avisos_get():
    avisos = load_json(AVISOS_FILE, [])
    return jsonify([a for a in avisos if a.get('ativo', True)])

@app.route('/admin/avisos')
@admin_required
def admin_avisos():
    avisos = load_json(AVISOS_FILE, [])
    return render_template('admin/avisos.html',
                           avisos=avisos, tipo_labels=TIPO_LABELS)

@app.route('/admin/avisos/novo', methods=['POST'])
@admin_required
def admin_avisos_novo():
    avisos = load_json(AVISOS_FILE, [])
    novo = {
        'id':         str(uuid.uuid4())[:8],
        'tipo':       request.form.get('tipo', 'aviso'),
        'titulo':     request.form.get('titulo', '').strip(),
        'corpo':      request.form.get('corpo', '').strip(),
        'codigo':     request.form.get('codigo', '').strip(),
        'link_url':   request.form.get('link_url', '').strip(),
        'link_texto': request.form.get('link_texto', '').strip(),
        'link2_url':  request.form.get('link2_url', '').strip(),
        'link2_texto':request.form.get('link2_texto', '').strip(),
        'ativo':      True,
        'criado_em':  datetime.now().strftime('%d/%m/%Y'),
    }
    avisos.insert(0, novo)
    save_json(AVISOS_FILE, avisos)
    return redirect(url_for('admin_avisos'))

@app.route('/admin/avisos/<aviso_id>/toggle', methods=['POST'])
@admin_required
def admin_avisos_toggle(aviso_id):
    avisos = load_json(AVISOS_FILE, [])
    for a in avisos:
        if a['id'] == aviso_id:
            a['ativo'] = not a.get('ativo', True)
            break
    save_json(AVISOS_FILE, avisos)
    return redirect(url_for('admin_avisos'))

@app.route('/admin/avisos/<aviso_id>/editar', methods=['POST'])
@admin_required
def admin_avisos_editar(aviso_id):
    avisos = load_json(AVISOS_FILE, [])
    for a in avisos:
        if a['id'] == aviso_id:
            a['tipo']       = request.form.get('tipo', a['tipo'])
            a['titulo']     = request.form.get('titulo', '').strip()
            a['corpo']      = request.form.get('corpo', '').strip()
            a['codigo']     = request.form.get('codigo', '').strip()
            a['link_url']   = request.form.get('link_url', '').strip()
            a['link_texto'] = request.form.get('link_texto', '').strip()
            a['link2_url']  = request.form.get('link2_url', '').strip()
            a['link2_texto']= request.form.get('link2_texto', '').strip()
            break
    save_json(AVISOS_FILE, avisos)
    return redirect(url_for('admin_avisos'))

@app.route('/admin/avisos/<aviso_id>/excluir', methods=['POST'])
@admin_required
def admin_avisos_excluir(aviso_id):
    avisos = load_json(AVISOS_FILE, [])
    avisos = [a for a in avisos if a['id'] != aviso_id]
    save_json(AVISOS_FILE, avisos)
    return redirect(url_for('admin_avisos'))

# ── API: Semana ───────────────────────────────────────────────────────────────

@app.route('/api/semana')
def api_semana_get():
    cards = load_json(SEMANA_FILE, [])
    return jsonify([c for c in cards if c.get('ativo', True)])

@app.route('/admin/semana')
@admin_required
def admin_semana():
    cards = load_json(SEMANA_FILE, [])
    imgs_dir = SLIDES_IMG_DIR
    img_files = sorted([f for f in os.listdir(imgs_dir)
                        if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))])
    return render_template('admin/semana.html', cards=cards, img_files=img_files)

@app.route('/admin/semana/novo', methods=['POST'])
@admin_required
def admin_semana_novo():
    cards = load_json(SEMANA_FILE, [])
    novo = {
        'id':          str(uuid.uuid4())[:8],
        'dia':         request.form.get('dia', '').strip(),
        'dia_semana':  request.form.get('dia_semana', '').strip().upper(),
        'img':         request.form.get('img', '').strip(),
        'categoria':   request.form.get('categoria', '').strip(),
        'duracao':     request.form.get('duracao', '').strip(),
        'titulo':      request.form.get('titulo', '').strip(),
        'btn_url':     request.form.get('btn_url', '#').strip() or '#',
        'comentarios': int(request.form.get('comentarios', 0) or 0),
        'leituras':    int(request.form.get('leituras', 0) or 0),
        'ativo':       True,
    }
    cards.append(novo)
    save_json(SEMANA_FILE, cards)
    return redirect(url_for('admin_semana'))

@app.route('/admin/semana/<card_id>/toggle', methods=['POST'])
@admin_required
def admin_semana_toggle(card_id):
    cards = load_json(SEMANA_FILE, [])
    for c in cards:
        if c['id'] == card_id:
            c['ativo'] = not c.get('ativo', True)
            break
    save_json(SEMANA_FILE, cards)
    return redirect(url_for('admin_semana'))

@app.route('/admin/semana/<card_id>/editar', methods=['POST'])
@admin_required
def admin_semana_editar(card_id):
    cards = load_json(SEMANA_FILE, [])
    for c in cards:
        if c['id'] == card_id:
            c['dia']         = request.form.get('dia', '').strip()
            c['dia_semana']  = request.form.get('dia_semana', '').strip().upper()
            c['img']         = request.form.get('img', '').strip()
            c['categoria']   = request.form.get('categoria', '').strip()
            c['duracao']     = request.form.get('duracao', '').strip()
            c['titulo']      = request.form.get('titulo', '').strip()
            c['btn_url']     = request.form.get('btn_url', '#').strip() or '#'
            c['comentarios'] = int(request.form.get('comentarios', 0) or 0)
            c['leituras']    = int(request.form.get('leituras', 0) or 0)
            break
    save_json(SEMANA_FILE, cards)
    return redirect(url_for('admin_semana'))

@app.route('/admin/semana/<card_id>/excluir', methods=['POST'])
@admin_required
def admin_semana_excluir(card_id):
    cards = load_json(SEMANA_FILE, [])
    cards = [c for c in cards if c['id'] != card_id]
    save_json(SEMANA_FILE, cards)
    return redirect(url_for('admin_semana'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
