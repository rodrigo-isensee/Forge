"""v049 E1.1045 (PR-1 do desenho CATRACA-APROVADO-FORJADO-SEM-AUTORIA; ADR 0019, Emenda CA): a conferência pura da
publicação de um parecer que aprova, `conferir_publicacao` em tests/catraca.py, ainda sem chamador (o PR-4 a liga no modo
`pareceres`). Ataques A1 a A7 do desenho na unidade: sem rede, sem `gh`, sem git; as publicações entram já lidas, na forma
que o passo do workflow do PR-2 grava (commits do PR, statuses de cada commit e comentários do PR)."""
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402

_spec = importlib.util.spec_from_file_location("catraca_autoria", AQUI / "catraca.py")
catraca = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(catraca)
fp = catraca.forge_pareceres()

DONA, PR, RAMO = "dona", 41, "melhoria/x"
BASE, C1, HEAD = "b" * 40, "1" * 40, "2" * 40


def texto(tipo="review", commit=HEAD, parecer="aprovado", branch=RAMO, resto="ok"):
    return (f"---\ntipo: {tipo}\ncontrato: 1\npedido: v1\nbranch: {branch}\ncommit: {commit}\nparecer: {parecer}\n"
            f"revisor: r\ndata: 2026-12-08\n---\n# Parecer\n{resto}\n")


def sha(t):
    return hashlib.sha256(fp.normalizar(t).encode()).hexdigest()


def status(corpo, ident, contexto="parecer-review", conta=DONA, estado="success", veredito="aprovado", pr=PR, quando="2026-12-08T10:00:00Z"):
    return {"context": contexto, "state": estado, "creator": {"login": conta}, "created_at": quando, "id": ident,
            "description": f"{veredito} · sha256 {sha(corpo)} · 0 bloqueantes · 0 recomendados",
            "target_url": f"https://github.com/{DONA}/forge/pull/{pr}#issuecomment-{ident}"}


def comentario(corpo, ident, pr=PR, conta=DONA):
    return {"id": ident, "html_url": f"https://github.com/{DONA}/forge/pull/{pr}#issuecomment-{ident}",
            "user": {"login": conta}, "body": corpo}


def publicacoes(statuses, comentarios, commits=(C1, HEAD)):
    return {"commits": list(commits), "statuses": statuses, "comentarios": comentarios}


def conferir(arquivo, pub, tipo="review", pr=PR, ramo=RAMO, dona=DONA):
    return catraca.conferir_publicacao(fp, tipo, arquivo, pr, ramo, dona, pub)


class Ataques(unittest.TestCase):
    def test_a1_aprovado_no_commit_do_autor_sem_publicacao_espera(self):
        self.assertEqual(conferir(texto(), publicacoes({}, [])), "falta")

    def test_a1_aprovado_com_status_de_outro_texto_reprova(self):
        outro = texto(resto="outro")
        pub = publicacoes({HEAD: [status(outro, 7)]}, [comentario(outro, 7)])
        self.assertEqual(conferir(texto(), pub), "diverge")

    def test_a2_parecer_e_status_de_outro_pr_reprova(self):
        t = texto()
        pub = publicacoes({HEAD: [status(t, 7, pr=40)]}, [comentario(t, 7, pr=40)])
        self.assertEqual(conferir(t, pub), "diverge")

    def test_a2_comentario_de_outro_pr_com_o_mesmo_id_reprova(self):
        t = texto()
        self.assertEqual(conferir(t, publicacoes({HEAD: [status(t, 7)]}, [comentario(t, 7, pr=40)])), "diverge")

    def test_a2_branch_de_outro_pr_reprova(self):
        t = texto(branch="melhoria/outra")
        self.assertEqual(conferir(t, publicacoes({HEAD: [status(t, 7)]}, [comentario(t, 7)])), "diverge")

    def test_a2_commit_da_base_trazida_nao_conta(self):
        """O `commit:` fora dos commits do PR (a base trazida pela develop) é defeito, com ou sem status no commit dele."""
        t = texto(commit=BASE)
        for statuses in ({BASE: [status(t, 7)]}, {BASE: [status(t, 7)], HEAD: [status(t, 8)]}):
            with self.subTest(statuses=list(statuses)):
                self.assertEqual(conferir(t, publicacoes(statuses, [comentario(t, 7), comentario(t, 8)])), "diverge")

    def test_a2_status_noutro_commit_do_pr_reprova(self):
        t = texto(commit=HEAD)
        self.assertEqual(conferir(t, publicacoes({C1: [status(t, 7)]}, [comentario(t, 7)])), "diverge")

    def test_a3_texto_de_qa_na_pasta_de_review_reprova(self):
        t = texto(tipo="qa")
        self.assertEqual(conferir(t, publicacoes({HEAD: [status(t, 7)]}, [comentario(t, 7)])), "diverge")

    def test_a3_status_de_outro_contexto_nao_vale(self):
        t = texto()
        pub = publicacoes({HEAD: [status(t, 7, contexto="parecer-qa")]}, [comentario(t, 7)])
        self.assertEqual(conferir(t, pub), "falta")

    def test_a4_autor_do_commit_nao_prova_autoria(self):
        """O commit "do revisor" (`--author`, `GIT_COMMITTER_*`) não entra: a função nem recebe autor nem committer."""
        pub = publicacoes({}, [], commits=(C1, HEAD)) | {"autores": {HEAD: "tech-lead <r@x>"}}
        self.assertEqual(conferir(texto(), pub), "falta")

    def test_a5_status_do_bot_ou_de_outra_conta_nao_vale(self):
        t = texto()
        for conta in ("github-actions[bot]", "outra"):
            with self.subTest(conta=conta):
                pub = publicacoes({HEAD: [status(t, 7, conta=conta)]}, [comentario(t, 7, conta=conta)])
                self.assertEqual(conferir(t, pub), "falta")

    def test_a5_filtro_pela_conta_antes_de_escolher_o_mais_novo(self):
        """CA1 (achado A1 do review do #1335): o status mais novo de outra conta não esconde o da dona."""
        t, outro = texto(), texto(resto="forjado")
        pub = publicacoes({HEAD: [status(outro, 9, conta="outra", quando="2026-12-08T11:00:00Z"), status(t, 7)]},
                          [comentario(t, 7)])
        self.assertEqual(conferir(t, pub), "vale")

    def test_a5_comentario_de_outra_conta_reprova(self):
        t = texto()
        self.assertEqual(conferir(t, publicacoes({HEAD: [status(t, 7)]}, [comentario(t, 7, conta="outra")])), "diverge")

    def test_a6_comentario_editado_reprova(self):
        t = texto()
        pub = publicacoes({HEAD: [status(t, 7)]}, [comentario(texto(resto="editado"), 7)])
        self.assertEqual(conferir(t, pub), "diverge")

    def test_a6_comentario_sumido_reprova(self):
        t = texto()
        self.assertEqual(conferir(t, publicacoes({HEAD: [status(t, 7)]}, [])), "diverge")

    def test_a7_aprovado_antigo_com_reprovado_mais_novo_reprova(self):
        t, r = texto(commit=C1), texto(commit=HEAD, parecer="reprovado")
        pub = publicacoes({C1: [status(t, 7)], HEAD: [status(r, 8, estado="failure", veredito="reprovado",
                                                             quando="2026-12-08T11:00:00Z")]},
                          [comentario(t, 7), comentario(r, 8)])
        self.assertEqual(conferir(t, pub), "diverge")

    def test_a7_estado_failure_com_descricao_aprovada_reprova(self):
        t = texto()
        self.assertEqual(conferir(t, publicacoes({HEAD: [status(t, 7, estado="failure")]}, [comentario(t, 7)])), "diverge")

    def test_a7_descricao_reprovada_com_estado_success_reprova(self):
        """Estado e veredito da descrição divergentes (fora do `publicar`) não valem, nem com o arquivo igual ao texto."""
        t = texto(parecer="reprovado")
        pub = publicacoes({HEAD: [status(t, 7, veredito="reprovado")]}, [comentario(t, 7)])
        self.assertEqual(conferir(t, pub), "diverge")

    def test_a7_aprovado_novo_depois_de_reprovado_antigo_vale(self):
        r, t = texto(commit=C1, parecer="reprovado"), texto(commit=HEAD)
        pub = publicacoes({C1: [status(r, 7, estado="failure", veredito="reprovado")],
                           HEAD: [status(t, 8, quando="2026-12-08T11:00:00Z")]}, [comentario(r, 7), comentario(t, 8)])
        self.assertEqual(conferir(t, pub), "vale")

    def test_publicacoes_fora_da_forma_levantam(self):
        """Falha fechada: forma errada nunca vira `falta` nem `vale`."""
        t = texto()
        for pub in ({}, {"commits": HEAD, "statuses": {}, "comentarios": []}, {"commits": [HEAD], "statuses": [], "comentarios": []},
                    publicacoes({HEAD: [status(t, 7) | {"id": "7"}]}, [comentario(t, 7)])):
            with self.subTest(pub=pub), self.assertRaises(ValueError):
                conferir(t, pub)

    def test_status_da_dona_sem_descricao_ou_sem_url_reprova(self):
        """O GitHub devolve `description` e `target_url` nulos: status da dona fora da forma do `publicar` é defeito."""
        t = texto()
        for campo in ("description", "target_url"):
            with self.subTest(campo=campo):
                pub = publicacoes({HEAD: [status(t, 7) | {campo: None}]}, [comentario(t, 7)])
                self.assertEqual(conferir(t, pub), "diverge")


class Legitimos(unittest.TestCase):
    def test_legitimo_tres_publicados_passa(self):
        for tipo, contexto in (("review", "parecer-review"), ("qa", "parecer-qa"), ("revisao-seguranca", "parecer-seguranca")):
            with self.subTest(tipo=tipo):
                t = texto(tipo=tipo)
                pub = publicacoes({HEAD: [status(t, 7, contexto=contexto)]}, [comentario(t, 7)])
                self.assertEqual(conferir(t, pub, tipo=tipo), "vale")

    def test_legitimo_riscos_aceitos_com_aceite_passa(self):
        t = texto(tipo="revisao-seguranca", parecer="riscos-aceitos")
        pub = publicacoes({HEAD: [status(t, 7, contexto="parecer-seguranca", veredito="riscos-aceitos")]}, [comentario(t, 7)])
        self.assertEqual(conferir(t, pub, tipo="revisao-seguranca"), "vale")

    def test_legitimo_entre_outros_comentarios_do_pr_vale(self):
        """O comentário é o do id do `target_url`, não o primeiro da lista."""
        t, outro = texto(), texto(resto="conversa")
        pub = publicacoes({HEAD: [status(t, 7)]}, [comentario(outro, 6), comentario(t, 7)])
        self.assertEqual(conferir(t, pub), "vale")

    def test_texto_com_crlf_normalizado_vale(self):
        t = texto()
        pub = publicacoes({HEAD: [status(t, 7)]}, [comentario(t, 7)])
        self.assertEqual(conferir(t.replace("\n", "\r\n"), pub), "vale")


# ---------------------------------------------------------------------------------------------------------------------------
# v049 E1.1747 (PR-4 do mesmo desenho): os ataques A1 a A8 de ponta a ponta no modo `pareceres`, escritos antes do código. Cada
# caso monta um repositório git temporário (a base, um commit de código e um commit só de pareceres) e roda o CLI da catraca com
# as publicações num JSON, na forma que o passo "Publicações do PR" do ci.yml grava (PR-2). Escritos vermelhos, com
# expectedFailure (E1.1747); o PR-4 (E1.1753) liga a opção `--publicacoes`, o número do PR e a dona vindos do ambiente e tira
# as marcas; os controles ficam verdes antes e depois.
# ---------------------------------------------------------------------------------------------------------------------------
CATRACA = AQUI / "catraca.py"
TIPOS = ("review", "qa", "revisao-seguranca")
PASTAS = {"review": "reviews", "qa": "qa", "revisao-seguranca": "security"}
CONTEXTOS = {"review": "parecer-review", "qa": "parecer-qa", "revisao-seguranca": "parecer-seguranca"}
IDS = {"review": 7, "qa": 8, "revisao-seguranca": 9}
ESPERA, DEFEITO, VERDE = catraca.ESPERA, 1, 0
MANTIDAS = ("PATH", "HOME", "LANG", "LC_ALL", "TMPDIR", "SYSTEMROOT")  # lista positiva: nada do CI nem token entra (AR-4)


def declara_publicacoes():
    r = subprocess.run([sys.executable, "-I", str(CATRACA), "--help"], capture_output=True, text=True, timeout=60)
    return "--publicacoes" in r.stdout + r.stderr


class Ponta(unittest.TestCase):
    """Repositório temporário: `base` (tag), C1 (código do autor) e HEAD (só os três pareceres, `commit: C1`). O portão publica
    no C1 antes de commitar o parecer (ordem do PR-3), então os status do caso legítimo moram no C1."""

    @classmethod
    def setUpClass(cls):
        cls.com_opcao = declara_publicacoes()  # como o passo do ci.yml: só passa o JSON se o script o declara

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name) / "repo"
        self.dir.mkdir()
        self.relogio = 0
        self.git("init", "-q", "-b", "develop")
        self.escreve("base.txt", "base\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        self.git("tag", "base")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.git("checkout", "-q", "-b", "pr")
        self.escreve("hooks/novo.py", "x = 1\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "feat(hooks): codigo do autor")
        self.c1 = self.git("rev-parse", "HEAD").strip()
        self.textos = {t: self.parecer(t) for t in TIPOS}
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "docs: pareceres")
        self.head = self.git("rev-parse", "HEAD").strip()

    def git(self, *args, autor=None):
        self.relogio += 1
        env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
        data = f"2025-06-01T00:00:{self.relogio:02d}Z"
        env |= {"GIT_AUTHOR_DATE": data, "GIT_COMMITTER_DATE": data, "GIT_AUTHOR_NAME": "Teste", "GIT_AUTHOR_EMAIL": "t@example.com",
                "GIT_COMMITTER_NAME": "Teste", "GIT_COMMITTER_EMAIL": "t@example.com", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
        if autor:
            env |= {"GIT_AUTHOR_NAME": autor, "GIT_COMMITTER_NAME": autor}
        return subprocess.run(["git", "-C", str(self.dir), *args], check=True, capture_output=True, text=True, env=env).stdout

    def escreve(self, rel, conteudo):
        p = self.dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(conteudo, encoding="utf-8")

    def parecer(self, tipo, parecer="aprovado", commit=None, resto="ok"):
        """Grava `docs/<pasta>/ped.md` com `commit:` C1 (o código revisado) e devolve o texto do arquivo."""
        extra = ("qa: forge:qa-engineer\nescopo: completo\nbugs_criticos: 0\nbugs_altos: 0\nbugs_medios: 0\nbugs_baixos: 0"
                 if tipo == "qa" else "revisor: forge:tech-lead")
        t = (f"---\ntipo: {tipo}\ncontrato: 1\npedido: ped\nbranch: pr\ncommit: {commit or self.c1}\nparecer: {parecer}\n{extra}\n"
             f"data: 2026-01-01\n---\n# parecer\n{resto}\n")
        self.escreve(f"docs/{PASTAS[tipo]}/ped.md", t)
        return t

    def regrava(self, tipo, **kw):
        """Troca o parecer no HEAD (commit novo só de parecer): o autor mexe no arquivo depois da publicação."""
        self.textos[tipo] = self.parecer(tipo, **kw)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "docs: parecer mexido")
        self.head = self.git("rev-parse", "HEAD").strip()

    # publicações -------------------------------------------------------------------------------------------------------------
    def st(self, tipo, texto=None, ident=None, **kw):
        texto = self.textos[tipo] if texto is None else texto
        return status(texto, ident or IDS[tipo], contexto=kw.pop("contexto", CONTEXTOS[tipo]), **kw)

    def cm(self, tipo, texto=None, ident=None, **kw):
        return comentario(self.textos[tipo] if texto is None else texto, ident or IDS[tipo], **kw)

    def legitimo(self, sem=()):
        """Os três publicados pela dona no C1, comentário igual ao arquivo."""
        tipos = [t for t in TIPOS if t not in sem]
        return {"commits": [self.c1, self.head], "statuses": {self.c1: [self.st(t) for t in tipos]},
                "comentarios": [self.cm(t) for t in tipos]}

    # execução ----------------------------------------------------------------------------------------------------------------
    def roda(self, pub=None, bruto=None, head_repo=f"{DONA}/forge", base_repo=f"{DONA}/forge", arquivo=None, numero=str(PR)):
        """O CLI no modo `pareceres`, como o job do CI: base `develop`, env mínimo (sem token), PR 41, as publicações por arquivo."""
        argv = [sys.executable, "-I", str(CATRACA), "--modo", "pareceres", "--raiz", str(self.dir), "--base", "base", "--head", "HEAD",
                "--ramo", "pr", "--base-ref", "develop"]
        env = {k: os.environ[k] for k in MANTIDAS if k in os.environ}
        env |= {"HEAD_REPO": head_repo, "BASE_REPO": base_repo, "PR_NUMBER": numero, "HEAD_REF": "pr", "BASE_REF": "develop"}
        if self.com_opcao:
            alvo = arquivo or Path(self.tmp.name) / "publicacoes.json"
            if arquivo is None and (pub is not None or bruto is not None):
                alvo.write_text(bruto if bruto is not None else json.dumps(pub), encoding="utf-8")
            argv += ["--publicacoes", str(alvo)]
        return subprocess.run(argv, capture_output=True, text=True, env=env, timeout=120)

    def espera(self, **kw):
        r = self.roda(**kw)
        self.assertEqual(r.returncode, ESPERA, r.stdout + r.stderr)
        self.assertIn("catraca: espera", r.stdout)

    def defeito(self, **kw):
        r = self.roda(**kw)
        self.assertEqual(r.returncode, DEFEITO, r.stdout + r.stderr)
        self.assertNotIn("catraca: espera", r.stdout)
        self.assertNotIn("Traceback", r.stdout + r.stderr)  # falha fechada tratada, não exceção solta

    def verde(self, **kw):
        r = self.roda(**kw)
        self.assertEqual(r.returncode, VERDE, r.stdout + r.stderr)


class ControlesDePontaAPonta(Ponta):
    """O PR legítimo: segue verde antes e depois do PR-4 (o PR-4 não pode travar quem publicou)."""

    def test_legitimo_com_os_tres_publicados_pela_dona_passa(self):
        self.verde(pub=self.legitimo())

    def test_legitimo_com_status_mais_novo_de_outra_conta_passa(self):
        """CA1 (M1.2): o `failure` mais novo de outra conta não esconde o status da dona (o filtro vem antes de escolher)."""
        pub = self.legitimo()
        pub["statuses"][self.c1].append(self.st("review", ident=50, conta="outra", estado="failure", veredito="reprovado",
                                                quando="2026-12-08T12:00:00Z"))
        self.verde(pub=pub)

    def test_legitimo_aprovado_novo_depois_de_reprovado_antigo_passa(self):
        """C0-1: vale o mais novo; o reprovado velho (já respondido) não derruba o aprovado que o seguiu."""
        pub = self.legitimo()
        reprovado = self.parecer("review", parecer="reprovado")
        self.parecer("review")  # o arquivo no disco volta a ser o aprovado
        pub["statuses"][self.c1].append(self.st("review", texto=reprovado, ident=40, estado="failure", veredito="reprovado",
                                                quando="2026-12-08T09:00:00Z"))
        pub["comentarios"].append(comentario(reprovado, 40))
        self.verde(pub=pub)

    def test_a5_fork_com_a_conta_do_fork_reprova(self):
        """Guarda da dona vinda da BASE: o PR de fork nunca chega à conferência com a conta do fork como dona (hoje já recusa)."""
        pub = {"commits": [self.c1, self.head], "statuses": {self.c1: [self.st(t, conta="fulano") for t in TIPOS]},
               "comentarios": [self.cm(t, conta="fulano") for t in TIPOS]}
        self.defeito(pub=pub, head_repo="fulano/forge")


class Abusos(Ponta):
    """A1 a A7: o JSON é legível e a forma está certa; o que muda é quem publicou, o quê e onde."""

    def test_a1_aprovado_sem_nenhuma_publicacao_espera(self):
        self.espera(pub={"commits": [self.c1, self.head], "statuses": {}, "comentarios": []})

    def test_a1_so_um_tipo_publicado_espera(self):
        self.espera(pub=self.legitimo(sem=("qa", "revisao-seguranca")))

    def test_a1_status_de_outro_texto_reprova(self):
        pub = self.legitimo()
        outro = self.parecer("review", resto="outro")
        self.parecer("review")
        pub["statuses"][self.c1][0] = self.st("review", texto=outro)
        pub["comentarios"][0] = comentario(outro, IDS["review"])
        self.defeito(pub=pub)

    def test_a1_defeito_domina_a_espera(self):
        pub = self.legitimo(sem=("qa", "revisao-seguranca"))
        pub["comentarios"][0] = comentario(self.textos["review"] + "editado depois\n", IDS["review"])
        self.defeito(pub=pub)

    def test_a2_status_e_comentario_de_outro_pr_reprova(self):
        pub = self.legitimo()
        pub["statuses"][self.c1][0] = self.st("review", pr=40)
        pub["comentarios"][0] = self.cm("review", pr=40)
        self.defeito(pub=pub)

    def test_a2_commit_da_base_trazida_reprova(self):
        self.regrava("review", commit=self.base)
        pub = self.legitimo()
        pub["statuses"] = {self.base: [self.st(t) for t in TIPOS]}
        self.defeito(pub=pub)

    def test_a3_status_de_outro_contexto_espera(self):
        """O status posto no contexto de QA é anterior ao do QA: no mesmo instante, o id maior o faria o mais novo do contexto e o QA
        divergiria (defeito), escondendo a espera do review que o caso prova."""
        pub = self.legitimo()
        pub["statuses"][self.c1][0] = self.st("review", contexto="parecer-qa", ident=20, quando="2026-12-08T09:00:00Z")
        pub["comentarios"][0] = self.cm("review", ident=20)
        self.espera(pub=pub)

    def test_a4_autor_do_commit_nao_prova_autoria(self):
        self.parecer("review")
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "docs: parecer do review", autor="forge:tech-lead")
        self.head = self.git("rev-parse", "HEAD").strip()
        self.espera(pub={"commits": [self.c1, self.head], "statuses": {}, "comentarios": []})

    def test_a5_status_so_de_outras_contas_espera(self):
        for conta in ("github-actions[bot]", "outra"):
            with self.subTest(conta=conta):
                pub = {"commits": [self.c1, self.head], "statuses": {self.c1: [self.st(t, conta=conta) for t in TIPOS]},
                       "comentarios": [self.cm(t, conta=conta) for t in TIPOS]}
                self.espera(pub=pub)

    def test_a6_comentario_editado_reprova(self):
        pub = self.legitimo()
        pub["comentarios"][1] = self.cm("qa", texto=self.textos["qa"] + "\nediçao posterior\n")
        self.defeito(pub=pub)

    def test_a7_reprovado_mais_novo_no_head_reprova(self):
        pub = self.legitimo()
        reprovado = self.parecer("review", parecer="reprovado", commit=self.head)
        self.parecer("review")
        pub["statuses"][self.head] = [self.st("review", texto=reprovado, ident=41, estado="failure", veredito="reprovado",
                                              quando="2026-12-08T11:00:00Z")]
        pub["comentarios"].append(comentario(reprovado, 41))
        self.defeito(pub=pub)

    def test_a7_reprovado_mais_novo_no_mesmo_commit_reprova(self):
        pub = self.legitimo()
        reprovado = self.parecer("review", parecer="reprovado")
        self.parecer("review")
        pub["statuses"][self.c1].append(self.st("review", texto=reprovado, ident=41, estado="failure", veredito="reprovado",
                                                quando="2026-12-08T11:00:00Z"))
        pub["comentarios"].append(comentario(reprovado, 41))
        self.defeito(pub=pub)

    def test_a7_status_failure_com_o_mesmo_texto_reprova(self):
        """O estado `failure` do status da dona reprova sozinho: texto, comentário e descrição iguais ao arquivo que aprova."""
        pub = self.legitimo()
        pub["statuses"][self.c1][0]["state"] = "failure"
        self.defeito(pub=pub)


class LeituraFalha(Ponta):
    """A8 e AR-2: cada falha de leitura é um caso (rc 1, sem espera e sem exceção solta); nenhuma vira espera nem verde."""

    def com_a_forma(self, mexe):
        pub = self.legitimo()
        mexe(pub)
        return pub

    def test_a8_arquivo_ausente(self):
        self.defeito(arquivo=Path(self.tmp.name) / "nao-existe.json")
        self.assertIn("publicações ilegíveis (FileNotFoundError)", self.roda(arquivo=Path(self.tmp.name) / "nao-existe.json").stdout)

    def test_a8_arquivo_vazio(self):
        self.defeito(bruto="")

    def test_a8_json_truncado(self):
        self.defeito(bruto=json.dumps(self.legitimo())[:-30])

    def test_a8_json_aninhado_demais(self):
        self.defeito(bruto="[" * 5000 + "]" * 5000)

    def test_a8_raiz_fora_da_forma(self):
        self.defeito(pub=[self.legitimo()])

    def test_a8_commits_fora_da_forma(self):
        self.defeito(pub=self.com_a_forma(lambda p: p.update(commits=self.c1)))

    def test_a8_statuses_fora_da_forma(self):
        self.defeito(pub=self.com_a_forma(lambda p: p.update(statuses=[])))

    def test_a8_id_do_status_fora_da_forma(self):
        self.defeito(pub=self.com_a_forma(lambda p: p["statuses"][self.c1][0].update(id="7")))

    def test_a8_comentarios_ausentes(self):
        self.defeito(pub=self.com_a_forma(lambda p: p.pop("comentarios")))

    def test_sem_a_opcao_com_parecer_que_aprova_reprova(self):
        """Decisão do PR-4 (E1.1753, falha fechada do desenho): sem `--publicacoes`, o parecer que aprova fica sem a autoria
        conferida, rc 1, nunca espera nem verde. No CI não acontece: o script da base declara a opção e o passo das publicações
        derruba o job antes de faltar o arquivo."""
        self.com_opcao = False
        self.defeito()

    def test_numero_do_pr_fora_da_forma_reprova(self):
        """Sem o PR_NUMBER (o passo perdeu o env) ou fora da forma, nenhum comentário confere: falha fechada, não espera."""
        for numero in ("", "41a", "+41", " 41"):  # o `int` aceita sinal e espaço: a forma é só dígitos
            with self.subTest(numero=numero):
                self.defeito(pub=self.legitimo(), numero=numero)

    def test_sem_parecer_que_aprova_nao_le_as_publicacoes(self):
        """Só o parecer que aprova passa pela conferência: os três reprovados seguem o veredito do arquivo (rc 1 do reprovado),
        sem a linha da publicação, mesmo com o JSON ilegível."""
        for tipo in TIPOS:
            self.parecer(tipo, parecer="reprovado", commit=self.c1)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "docs: reprovados")
        r = self.roda(bruto="")
        self.assertEqual(r.returncode, DEFEITO, r.stdout + r.stderr)
        self.assertNotIn("publicação", r.stdout)


if __name__ == "__main__":
    unittest.main()
