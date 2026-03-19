with open('index.html', 'r', encoding='utf-8') as f:
    html = f.read()

ANTIGO = '<a href="https://suap.ifrn.edu.br" target="_blank" rel="noopener" class="btn bg-100 text-900 btn-sm">SUAP</a>\n                            </div>\n                        </div>\n                    </div>\n\n                    <!-- Plan.Web -->'

NOVO = '''<a href="https://suap.ifrn.edu.br" target="_blank" rel="noopener" class="btn bg-100 text-900 btn-sm">SUAP</a>
                                <a href="/assets/disciplinas/DCV1_DocAluno_2026_1_Mobile.html" target="_blank" rel="noopener" class="btn btn-sm" style="background:#1a5c38;color:#fff;display:inline-flex;align-items:center;gap:5px;">
                                    📄 Doc. do Aluno
                                    <small style="color:rgba(255,255,255,.7);">2026.1</small>
                                </a>
                            </div>
                        </div>
                    </div>

                    <!-- Plan.Web -->'''

if ANTIGO in html:
    html = html.replace(ANTIGO, NOVO, 1)
    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(html)
    print("✅ Botão adicionado com sucesso!")
else:
    print("❌ Trecho não encontrado — cole o resultado aqui para eu investigar.")
