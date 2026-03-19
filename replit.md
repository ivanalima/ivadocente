# Site Acadêmico — Prof.ª Ivana dos Santos
**IFRN — Campus Natal Centro Histórico · Design Gráfico & Multimídia · 2026.1**

## Sobre o projeto

Site acadêmico público para estudantes das disciplinas de Design Gráfico e Multimídia.
Objetivo: eliminar a desorientação estudantil como causa de atrito pedagógico — criando transparência e previsibilidade em um único ponto de verdade.

## Stack técnica

- **Backend:** Python + Flask (serve.py → app.py)
- **Templates admin:** Jinja2 (pasta `templates/admin/`)
- **Frontend:** HTML estático com Magzin template (Bootstrap Grid, Swiper, AOS, jQuery)
- **Font:** Geist (Google Fonts, via main.css do template)
- **Dados:** JSON (data/turmas.json, data/engajamento.json)
- **Porta:** 5000

## Estrutura de arquivos

```
/
├── app.py                  ← Flask application (rotas públicas + admin + API)
├── serve.py                ← Entry point (importa app.py)
├── index.html              ← Página principal (todas as seções da Fase 1)
├── blog.html               ← Blog "Grafo" (estética Magzin: article.card-3, tag-item)
├── sobre.html              ← Sobre a Professora + Histórico (estética Magzin)
├── data/
│   ├── turmas.json         ← Turmas e alunos (editável)
│   └── engajamento.json    ← Sessões de engajamento registradas
├── templates/
│   └── admin/
│       ├── base.html       ← Layout base do admin
│       ├── login.html      ← Tela de login
│       ├── dashboard.html  ← Visão geral das turmas
│       └── turma.html      ← Detalhe da turma + sessões
└── assets/
    ├── css/                ← Bootstrap Grid, Swiper, AOS, main.css (Magzin)
    ├── js/                 ← jQuery, Swiper, AOS (Magzin)
    └── imgs/               ← Imagens e ícones do template
```

## Páginas públicas

| URL | Descrição |
|-----|-----------|
| `/` | index.html — página principal (Fase 1) |
| `/blog` | Blog "Grafo" — posts de design e educação |
| `/sobre` | Sobre a Professora — trajetória e histórico de semestres |

## Painel Admin (Fase 2)

| URL | Descrição |
|-----|-----------|
| `/admin` | Redireciona para login |
| `/admin/login` | Formulário de login (senha via env ADMIN_PASSWORD) |
| `/admin/dashboard` | Visão geral das 4 turmas com estatísticas |
| `/admin/turma/<id>` | Detalhe da turma: alunos + registrar sessões |

**Senha padrão:** `IFRN2026` (alterar via secret `ADMIN_PASSWORD`)

### API REST (auth obrigatória)

| Método | Rota | Ação |
|--------|------|------|
| POST | `/api/turma/<id>/aluno` | Adicionar aluno |
| DELETE | `/api/turma/<id>/aluno/<aid>` | Remover aluno |
| POST | `/api/sessao` | Registrar sessão de engajamento |
| PUT | `/api/sessao/<id>` | Editar sessão |
| DELETE | `/api/sessao/<id>` | Excluir sessão |

### Checklist do Diário (7 itens)

1. Fez a atividade sugerida para casa?
2. Acessou o GSA/materiais desde a última aula?
3. Tem dúvidas anotadas sobre o último conteúdo?
4. Faltou à última aula?
5. Aluno recém chegado à turma?
6. Precisa de suporte? (NAPNE / Serviço Social / ETEP)
7. Responsáveis acompanharam a atividade?

## Seções do site — Fase 1 (index.html)

| # | Menu | Conteúdo |
|---|------|----------|
| 1 | **Início** | Carrossel manual (4 slides, sem autoplay) + 4 cards fixos de atalho |
| 2 | **Disciplinas 2026.1** | Design Editorial · Identidade Visual · Teoria da Cor · Composição & Gestalt |
| 3 | **Calendário** | 3 tabs: Semana / Mês / Semestre (progressive disclosure) |
| 4 | **Materiais** | Estante · Videoteca · Ludoteca · Ferramentas digitais |
| 5 | **Dinâmica da Aula** | Cards expandíveis por situação + normas institucionais |
| 6 | **Contato** | E-mail, Classroom, SUAP, atendimento presencial |

## Cores IFRN

- **Laranja:** `#D94F00`
- **Verde:** `#007A4D`
- **Verde escuro:** `#005C39`

## Estética visual

Todas as páginas usam o **template Magzin** como base:
- Classes nativas: `.navbar`, `.sec-padding`, `.container`, `.section-title.mb-30` (SVG star + h5), `.article.card-3`, `.article.card-6`, `.tag-item`, `.author-card`
- CSS variables: `--tc-neutral-*`, `--tc-bg-*`, `--tc-shadow-*`, `--tc-fw-*`
- Fonte: Geist (auto-carregada via main.css)
- IFRN laranja `#D94F00` como único accent; verde substituído por `--tc-neutral-900` (neutro)

### Regras de CSS (index.html)

- Somente ~30 linhas de CSS custom por seção (disc-card, ag-detail)
- ~500 linhas de CSS morto removidas (iva-topbar, iva-navbar, hero-slide, atalho-card, ag-grid)
- `:root` mapeia `--cinza-cl/md/texto/texto-sec` para variáveis `--tc-*` do template
- Seções usam `.sec-padding` + `.container` (classes nativas Magzin)
- Títulos de seção usam `.section-title.mb-30` com SVG star pattern
- Ícones decorativos: caixas neutras (`.ferr-logo`, `.jogo-icon`, `.c-icon`, `.sit-num`, `.norma-icon`) — sem emoji

## Como rodar

```bash
python3 serve.py
```
Acessa na porta 5000.

## Próximos passos (Fase 3 — PRD)

- Google Analytics 4 (snippet de tracking)
- Painel de analytics de engajamento (visualização de heatmap por turma)
- Posts reais do Blog Grafo com CMS simples
- Migração de dados para PostgreSQL se volume crescer
