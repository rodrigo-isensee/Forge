"""Testes da lógica pura do scripts/ci-local (resumo, status, regra do pulado, leitura dos workflows), sem rede e sem git."""
import importlib.machinery
import hashlib
import importlib.util
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
_loader = importlib.machinery.SourceFileLoader("ci_local", str(RAIZ / "scripts" / "ci-local"))
ci = importlib.util.module_from_spec(importlib.util.spec_from_loader("ci_local", _loader))
_loader.exec_module(ci)

PR = {"number": 7, "headRefOid": "a" * 40, "headRefName": "melhoria/x", "baseRefName": "develop",
      "body": "texto", "author": {"login": "dona"}}

def permissoes_e_env_do_job(bloco):
    """(permissions, chaves do env) declarados no cabeçalho do job (antes de `steps:`), lidos linha a linha."""
    permissoes, env, secao = {}, set(), ""
    for linha in bloco.split("    steps:")[0].splitlines():
        if not linha.strip() or linha.lstrip().startswith("#"):
            continue
        recuo = len(linha) - len(linha.lstrip())
        chave, _, valor = linha.strip().partition(":")
        if recuo == 4:
            secao = chave
        elif recuo == 6 and secao == "permissions":
            permissoes[chave] = valor.strip()
        elif recuo == 6 and secao == "env":
            env.add(chave)
    return permissoes, env


def token_sem_permissao(texto):
    """Jobs com GH_TOKEN/GITHUB_TOKEN (no env do job ou de um passo) sem `permissions:` próprio: herdam o do topo."""
    acusados = []
    for m in re.finditer(r"(?ms)^  (\S+):\n(.*?)(?=^  \S+:\n|\Z)", texto.split("\njobs:\n", 1)[-1]):
        bloco = m.group(2)
        permissoes, _ = permissoes_e_env_do_job(bloco)
        if re.search(r"(?m)^\s+(GH_TOKEN|GITHUB_TOKEN):", bloco) and not permissoes:
            acusados.append(m.group(1))
    return acusados


# CI-LINT-LISTA-ABERTA: lista fechada do que pode rodar antes do actionlint e do zizmor na bateria.
ACOES_ANTES_DO_LINT = {"actions/checkout", "actions/setup-python", "actions/setup-node"}
NOME_DO_GATE = "Gate (commit só de parecer, com a bateria verde no commit anterior, pula os passos pesados)"
NOME_DO_DOWNLOAD = "Baixa actionlint e zizmor em versão fixa e confere o checksum"
# O passo curto do commit só de parecer roda quando o lint não roda (o gate os separa); só com esta condição exata.
SO_SEM_LINT = "${{ !cancelled() && steps.gate.outputs.pesada != 'true' }}"
SO_COM_LINT = "${{ !cancelled() && steps.gate.outputs.pesada == 'true' }}"
# Gate e download passam por conteúdo, não por heurística: o `run` lido é igual ao esperado (sha256 do texto que o ci-local lê).
# Mudar o gate ou o download de propósito exige atualizar o hash aqui, no mesmo diff (e o review olha o diff do teste).
SHA256_RUN_DO_GATE = "a9c14869a799a4748d80beae2f63a65758acd94191dfc3463c944a7be996c117"
SHA256_RUN_DO_DOWNLOAD = "0c686ba163ac275194f5ca9aaee75b8287e581a620a43af86020993cb6b5557b"
RUN_DO_ACTIONLINT = "actionlint -color\n"
RUN_DO_ZIZMOR = "zizmor --offline --no-progress --min-severity medium .github/workflows\n"
# Variável que faz o shell ler um arquivo da branch, `defaults` (shell padrão de todos os passos) e `env` no topo do workflow:
# proibidos no arquivo inteiro, em bloco, com aspas ou em fluxo (`{BASH_ENV: x}`).
ENV_QUE_EXECUTA = re.compile(r"""(?:^|[{,\s])["']?(BASH_ENV|ENV|defaults)["']?\s*:|^["']?env["']?\s*:""", re.MULTILINE)
# Âncora, alias e merge YAML (`&a`, `*a`, `<<:`): o analisador por linha não os segue, então reprovam em falha fechada.
ANCORA_OU_ALIAS = re.compile(r"""<<\s*:|(?:^|[:\[{,]|-)\s+[&*][\w-]+|^\s*[&*][\w-]+|^ *\t""", re.MULTILINE)
# Env por lista positiva (chaves exatas): o ambiente em que o `run` roda não entra no hash (PATH, LD_PRELOAD, GIT_EXTERNAL_DIFF...).
ENV_DO_GATE = {"GH_TOKEN", "EVENTO", "ACAO", "ANTES", "HEAD_SHA", "REPO", "BASE_REF"}
ENV_DO_JOB = {"ACTIONLINT_VERSAO", "ACTIONLINT_SHA256", "ZIZMOR_VERSAO", "ZIZMOR_SHA256"}
# Chaves que o passo do actionlint e o do zizmor podem ter: qualquer outra (continue-on-error, working-directory...) reprova.
CHAVES_DO_LINT = {"name", "if", "run"}


def _chave(linha):
    chave, _, valor = linha.strip().partition(":")
    return chave.strip("\"'"), valor


def passos_da_bateria(texto):
    """Passos do job bateria na ordem do arquivo: o que o ci-local lê mais `uses`, `id`, as chaves do passo e o `env`."""
    (bateria,) = [j for j in ci.ler_jobs(texto) if j["id"] == "bateria"]
    linhas = texto.splitlines()
    inicio = linhas.index("  bateria:")
    blocos, dentro, em_env = [], False, False
    for linha in linhas[inicio + 1:]:
        if linha.strip() and not linha.lstrip().startswith("#") and len(linha) - len(linha.lstrip()) <= 2:
            break
        if linha == "    steps:":
            dentro = True
        elif dentro and linha.startswith("      - "):
            blocos.append({"uses": "", "id": "", "chaves": set(), "env": set()})
            linha, em_env = "        " + linha[8:], False
        if not (dentro and blocos and linha.strip()) or linha.lstrip().startswith("#"):
            continue  # comentário não decide recuo nem fim de bloco
        recuo = len(linha) - len(linha.lstrip())
        if recuo == 8:
            chave, valor = _chave(linha)
            blocos[-1]["chaves"].add(chave)
            em_env = chave == "env"
            if em_env and valor.strip():  # env em fluxo, alias ou na mesma linha: não é lido, reprova
                blocos[-1]["env"].add("<na mesma linha>")
            if chave in ("uses", "id"):
                blocos[-1][chave] = valor.split(" #")[0].strip()
        elif recuo > 8 and em_env:  # qualquer recuo maior que o do `env:`
            blocos[-1]["env"].add(_chave(linha)[0])
        elif recuo < 8:
            em_env = False
    assert len(blocos) == len(bateria["passos"]), (len(blocos), len(bateria["passos"]))
    return [{**p, **b} for p, b in zip(bateria["passos"], blocos)]


def env_do_job(texto):
    """Chaves do `env` do job bateria (`{"<na mesma linha>"}` se não estiver em bloco)."""
    linhas = texto.splitlines()
    inicio = linhas.index("  bateria:")
    chaves, em_env = set(), False
    for linha in linhas[inicio + 1:]:
        if linha == "    steps:":
            break
        if not linha.strip() or linha.lstrip().startswith("#"):
            continue  # comentário não decide recuo nem fim de bloco
        recuo = len(linha) - len(linha.lstrip())
        if recuo == 4:
            chave, valor = _chave(linha)
            em_env = chave == "env"
            if em_env and valor.strip():
                chaves.add("<na mesma linha>")
        elif recuo > 4 and em_env:
            chaves.add(_chave(linha)[0])
    return chaves


def _run_igual(passo, sha256):
    return hashlib.sha256(passo["run"].encode()).hexdigest() == sha256


def _pode_antes_do_lint(passo, n, n_gate):
    if passo["env"] != (ENV_DO_GATE if passo["nome"] == NOME_DO_GATE else set()):  # lista positiva do env, por passo
        return False
    if passo["uses"]:
        acao, _, ref = passo["uses"].partition("@")
        return acao in ACOES_ANTES_DO_LINT and re.fullmatch(r"[0-9a-f]{40}", ref) is not None and not passo["run"] and not passo["shell"]
    if passo["shell"]:  # shell próprio é código arbitrário no lugar do bash
        return False
    if passo["se"] == SO_SEM_LINT:  # só depois do gate: antes dele a saída `pesada` é vazia e a condição vale sempre
        return n_gate is not None and n > n_gate
    if passo["nome"] == NOME_DO_GATE:
        return passo["id"] == "gate" and _run_igual(passo, SHA256_RUN_DO_GATE)
    if passo["nome"] == NOME_DO_DOWNLOAD:
        return _run_igual(passo, SHA256_RUN_DO_DOWNLOAD)
    return False


def passos_antes_do_lint_fora_da_lista(texto):
    """Nomes (ou `uses`) dos passos antes do actionlint e do zizmor que não estão na lista fechada."""
    if ANCORA_OU_ALIAS.search(texto):  # antes de ler: o leitor por linha não segue âncora nem merge
        return ["âncora, alias, merge YAML ou tab no recuo do workflow"]
    passos = passos_da_bateria(texto)
    nomes = [p["nome"] for p in passos]
    lint = nomes.index("actionlint")
    (ziz,) = [n for n, nome in enumerate(nomes) if nome.startswith("zizmor (offline")]
    n_gate = next((n for n, p in enumerate(passos) if p["id"] == "gate" and p["nome"] == NOME_DO_GATE), None)
    fora = [p["nome"] or p["uses"] or p["run"].strip() for n, p in enumerate(passos[:max(lint, ziz)])
            if n not in (lint, ziz) and not _pode_antes_do_lint(p, n, n_gate)]
    esperados = ((lint, RUN_DO_ACTIONLINT), (ziz, RUN_DO_ZIZMOR))
    if any(passos[n]["se"] != SO_COM_LINT or passos[n]["run"] != run or passos[n]["shell"] for n, run in esperados):
        fora.append("condição, run ou shell do actionlint ou do zizmor fora do esperado")
    for n, nome in ((lint, "actionlint"), (ziz, "zizmor")):
        if passos[n]["chaves"] - CHAVES_DO_LINT:
            fora.append(f"{nome} com chave além de name, if e run: {sorted(passos[n]['chaves'] - CHAVES_DO_LINT)}")
    if env_do_job(texto) != ENV_DO_JOB:
        fora.append("env do job bateria fora do esperado")
    if ENV_QUE_EXECUTA.search(texto):
        fora.append("BASH_ENV, ENV ou defaults no workflow")
    return fora


class StatusTest(unittest.TestCase):
    def test_tudo_ok_e_success(self):
        rs = [ci.resultado("a", ci.OK), ci.resultado("b", ci.OK)]
        self.assertEqual(ci.status(rs), ("success", "2 ok / 0 falharam"))

    def test_job_que_falhou_e_failure(self):
        rs = [ci.resultado("a", ci.OK), ci.resultado("b", ci.FALHOU, "saiu com 1")]
        self.assertEqual(ci.status(rs), ("failure", "1 ok / 1 falharam"))

    def test_pulado_obrigatorio_por_ausencia_e_failure(self):
        rs = [ci.resultado("a", ci.OK), ci.resultado("plugin", ci.PULADO, "claude ausente", obrigatorio=True, ausente=True)]
        self.assertEqual(ci.status(rs), ("failure", "1 ok / 1 falharam"))

    def test_pulado_opcional_por_ausencia_nao_reprova(self):
        rs = [ci.resultado("a", ci.OK), ci.resultado("workflows", ci.PULADO, "sem actionlint", obrigatorio=False, ausente=True)]
        self.assertEqual(ci.status(rs), ("success", "1 ok / 0 falharam / 1 pulados"))

    def test_pulado_por_nao_se_aplicar_nao_reprova_mesmo_obrigatorio(self):
        rs = [ci.resultado("a", ci.OK), ci.resultado("pr-texto", ci.PULADO, "não se aplica", obrigatorio=True, ausente=False)]
        self.assertEqual(ci.status(rs)[0], "success")

    def test_nenhum_job_e_opcional_e_so_actionlint_e_zizmor_sao_passos_opcionais(self):
        self.assertEqual(ci.NAO_OBRIGATORIOS, set())
        self.assertEqual(ci.FERRAMENTAS_OPCIONAIS, {"actionlint", "zizmor"})


class ResumoTest(unittest.TestCase):
    def test_uma_linha_por_job_com_estado_e_motivo(self):
        rs = [ci.resultado("testes", ci.OK), ci.resultado("segredos", ci.FALHOU, "saiu com 1"),
              ci.resultado("plugin", ci.PULADO, "claude ausente", ausente=True),
              ci.resultado("pr-texto", ci.PULADO, "não se aplica")]
        linhas = ci.resumo(rs).splitlines()
        self.assertEqual(len(linhas), 4)
        self.assertIn("OK", linhas[0])
        self.assertIn("FALHOU (saiu com 1)", linhas[1])
        self.assertIn("PULADO (obrigatório: conta como falha) (claude ausente)", linhas[2])
        self.assertTrue(linhas[3].rstrip().endswith("PULADO (não se aplica)"))


class ExpressoesTest(unittest.TestCase):
    ctx = ci.contexto_do_pr(PR, "b" * 40)

    def test_if_vazio_vale(self):
        self.assertTrue(ci.avaliar_se("", self.ctx))

    def test_if_do_job_versao(self):
        se = "github.event_name == 'pull_request' && (github.base_ref == 'develop' || github.base_ref == 'main')"
        self.assertTrue(ci.avaliar_se(se, self.ctx))
        self.assertFalse(ci.avaliar_se(se, {**self.ctx, "github.base_ref": "homolog"}))

    def test_if_do_pr_texto_exclui_dependabot(self):
        se = "github.base_ref == 'develop' && github.event.pull_request.user.login != 'dependabot[bot]'"
        self.assertTrue(ci.avaliar_se(se, self.ctx))
        self.assertFalse(ci.avaliar_se(se, {**self.ctx, "github.event.pull_request.user.login": "dependabot[bot]"}))

    def test_if_fora_do_subconjunto_e_recusado(self):
        with self.assertRaises(ValueError):
            ci.avaliar_se("__import__('os').system('x') == 1", self.ctx)

    def test_if_com_escape_de_aspas_nao_executa_nada(self):
        """Regressão B1: `'\\'` fechava o literal na validação e abria código no eval."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            marca = Path(d) / "executou"
            carga = ("'\\' == ' and [x for x in ().__class__.__base__.__subclasses__() if x.__name__ == \"Popen\"][0]"
                     f"([\"touch\", \"{marca}\"]).wait() == 0 #'")
            self.assertFalse(ci.avaliar_se(carga, self.ctx))  # são dois literais diferentes comparados: nada é executado
            self.assertFalse(marca.exists())
            with self.assertRaises(ValueError):  # e a variante que sobra código fora de literal é recusada
                ci.avaliar_se("'a' == 'b' and __import__('os').system('touch " + str(marca) + "')", self.ctx)
            self.assertFalse(marca.exists())
            job = {"id": "j", "nome": "j", "se": "__import__('os').system('touch " + str(marca) + "')", "passos": [
                {"nome": "p", "se": "", "env": {}, "run": "true\n"}]}
            r = ci.rodar_job(job, self.ctx, Path(d), "b" * 40, Path(d))
            self.assertEqual((r["estado"], r["ausente"]), (ci.PULADO, True))
            self.assertIn("suporte", r["motivo"])
            self.assertFalse(marca.exists())

    def test_if_literal_com_aspa_dobrada_e_precedencia(self):
        ctx = {**self.ctx, "github.head_ref": "it's"}
        self.assertTrue(ci.avaliar_se("github.head_ref == 'it''s'", ctx))
        self.assertTrue(ci.avaliar_se("'a' == 'b' || 'a' == 'a' && 'c' != 'd'", ctx))
        self.assertFalse(ci.avaliar_se("('a' == 'b' || 'a' == 'a') && 'c' == 'd'", ctx))

    def test_if_malformado_e_recusado(self):
        for ruim in ("github.base_ref ==", "(github.base_ref == 'develop'", "'a' 'b'", "github.base_ref == 'x' )", "x"):
            with self.assertRaises(ValueError, msg=ruim):
                ci.avaliar_se(ruim, self.ctx)

    def test_expandir_troca_expressoes_conhecidas_e_apaga_desconhecidas(self):
        self.assertEqual(ci.expandir("${{ github.base_ref }}/${{ nada.disso }}", self.ctx), "develop/")


class LeituraDosWorkflowsTest(unittest.TestCase):
    def test_workflows_do_forge_listam_a_bateria_inteira(self):
        ids = []
        for arquivo in ci.WORKFLOWS:
            ids += [j["id"] for j in ci.ler_jobs((RAIZ / ".github" / "workflows" / arquivo).read_text(encoding="utf-8"))]
        esperados = {"rapida", "bateria", "catraca"}
        self.assertTrue(esperados <= set(ids), esperados - set(ids))

    def test_todo_job_roda_no_ubuntu_26_04(self):
        """FILA-30 16c: o runner ubuntu-24.04 sai de linha em 19/11/2026; runner fixado (sem -latest), igual nos jobs de todos os workflows."""
        for arquivo in sorted((RAIZ / ".github" / "workflows").glob("*.yml")):
            runners = re.findall(r"^\s*runs-on:\s*(\S+)", arquivo.read_text(encoding="utf-8"), re.M)
            with self.subTest(workflow=arquivo.name):
                self.assertTrue(runners)
                self.assertEqual(set(runners), {"ubuntu-26.04"})

    def test_comentario_do_topo_diz_que_a_rapida_roda_a_suite(self):
        """CI-COMENTARIO-RAPIDA: o comentário não chama a suíte inteira da develop de "checagem rápida"; cita o script do job."""
        texto = (RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        topo = texto.split("\non:\n", 1)[0]
        self.assertNotIn("só a checagem rápida", topo)
        self.assertIn("scripts/suite-paralela.py", topo)
        # CI-RAPIDO: a rápida é o agregador; a suíte roda nas 5 pernas dela (suite-partes, o mecanismo do suite-paralela)
        pernas = [j for j in ci.ler_jobs(texto) if j["id"] == "rapida-partes-doze"]
        self.assertEqual(len(pernas), 1, "o ci.yml não tem o job rapida-partes-doze")
        (perna,) = pernas
        self.assertTrue(any("scripts/suite-partes.py" in p["run"] for p in perna["passos"]))

    def test_bateria_consolidada_mantem_os_passos_que_eram_jobs(self):
        (bateria,) = [j for j in ci.ler_jobs((RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))
                      if j["id"] == "bateria"]
        (longas,) = [j for j in ci.ler_jobs((RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))
                     if j["id"] == "verificacoes"]  # A18: Provas e shellcheck moram no job que espera os passos baratos
        (instalacao,) = [j for j in ci.ler_jobs((RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))
                         if j["id"] == "instalacao-quatorze"]  # F6: o e2e roda uma vez, aqui (era também nas verificações)
        passos = bateria["passos"] + longas["passos"] + instalacao["passos"]
        comandos = "\n".join(p["run"] for p in passos)
        nomes_dos_passos = "\n".join(p["nome"] for p in passos)
        for trecho in ("shellcheck", "actionlint", "zizmor", "claude plugin validate", "e2e-instalacao",
                       "scripts/conferir-release.py", "Nada pula degrau", "verificar-contribuicao"):
            self.assertIn(trecho, comandos + nomes_dos_passos)

    def test_rapida_e_bateria_rodam_a_suite_pelo_script_dividido(self):
        """D4: os dois passos "Testes do Forge" chamam o mesmo script do pre-push (guarda de completude nos dois);
        o passo curto dos pareceres continua como está; a release também roda em paralelo (RELEASE-SUITE-PARALELA)."""
        jobs = {j["id"]: j for j in ci.ler_jobs((RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))}
        # SUITE-NO-CI e CI-RAPIDO: no PR e na develop a suíte roda em 5 partes por versão (scripts/suite-partes.py, o mecanismo do
        # suite-paralela); o agregador da develop não roda a suíte.
        for nome in ("partes-doze", "rapida-partes-doze"):  # F6: a suíte inteira só no 3.12
            with self.subTest(job=nome):
                (passo,) = [p for p in jobs[nome]["passos"] if p["nome"] == "Testes do Forge (parte)"]
                self.assertIn('python3 scripts/suite-partes.py --parte "$PARTE/10"', passo["run"])
        self.assertEqual([p for p in jobs["rapida"]["passos"] if "scripts/" in p["run"]], [])
        for nome in jobs:
            with self.subTest(job=nome):
                self.assertFalse([p["nome"] for p in jobs[nome]["passos"] if "unittest discover" in p["run"]])
        self.assertFalse([p for p in jobs["bateria"]["passos"] if "suite-paralela" in p["run"] or "suite-partes" in p["run"]])
        self.assertTrue([p for p in jobs["bateria"]["passos"] if p["nome"].startswith("Testes que leem pareceres")
                         and "python3 -m unittest tests.test_forge.Neutralidade" in p["run"]])
        release = (RAIZ / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
        self.assertIn('python3 scripts/suite-partes.py --parte "$PARTE/10"', release)
        self.assertNotIn("unittest discover", release)

    def test_pareceres_e_job_proprio_obrigatorio_e_fora_do_caminho_da_suite(self):
        """CI-PARECER-NAO-BARRA-SUITE: o parecer faltando reprova o merge (agregador) sem pular a suíte nem as verificações."""
        texto = (RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        jobs = {j["id"]: j for j in ci.ler_jobs(texto)}
        self.assertEqual(jobs["pareceres"]["nome"], "bateria (pareceres)")
        self.assertIn("--modo pareceres", "".join(p["run"] for p in jobs["pareceres"]["passos"]))
        self.assertFalse([p for p in jobs["bateria"]["passos"] if "--modo pareceres" in p["run"]], "o parecer saiu do job de passos")
        self.assertIn("pareceres", jobs["agregador"]["needs"])
        for outro, j in jobs.items():
            if outro not in ("agregador", "pareceres"):
                self.assertNotIn("pareceres", j["needs"], outro)
        self.assertIn("PARECERES: ${{ needs.pareceres.result }}", texto)
        # A4 (segurança): o modo pareceres roda em exatamente um job, que tem só contents: read e teto de 5 min (J3, J5, J9)
        self.assertEqual(sum("--modo pareceres" in p["run"] for j in jobs.values() for p in j["passos"]), 1)
        bloco = re.search(r"(?ms)^  pareceres:\n(.*?)(?=^  \S+:\n)", texto).group(1)
        # CI-GUARDA-PERMISSOES-ENV: sem env: no job; E47.1: checks: read só para ler o último `bateria` do head na espera
        self.assertEqual(permissoes_e_env_do_job(bloco), ({"contents": "read", "checks": "read", "statuses": "read", "issues": "read", "pull-requests": "read"}, set()))
        self.assertEqual(token_sem_permissao(texto), [])
        self.assertIn("\n    timeout-minutes: 5\n", bloco)

    def test_guarda_de_permissoes_ve_env_do_job_e_token_sem_permissao(self):
        """CI-GUARDA-PERMISSOES-ENV: a regex antiga (`\\S+$`) não via `GH_TOKEN: ${{ github.token }}` (valor com espaço)."""
        texto = (RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        bloco = re.search(r"(?ms)^  pareceres:\n(.*?)(?=^  \S+:\n)", texto).group(1)
        com_env = bloco.replace("    steps:", "    env:\n      GH_TOKEN: ${{ github.token }}\n    steps:", 1)
        antiga = re.findall(r"(?m)^      (\S+): (\S+)$", com_env.split("    steps:")[0])
        self.assertEqual(antiga, [("contents", "read"), ("checks", "read"), ("statuses", "read"), ("issues", "read"), ("pull-requests", "read")], "a guarda antiga deixava passar o env do job")
        self.assertEqual(permissoes_e_env_do_job(com_env), ({"contents": "read", "checks": "read", "statuses": "read", "issues": "read", "pull-requests": "read"}, {"GH_TOKEN"}))
        sem_permissao = com_env.replace("    permissions:\n      contents: read\n      checks: read\n", "")
        self.assertEqual(token_sem_permissao("\njobs:\n  pareceres:\n" + sem_permissao), ["pareceres"])
        no_passo = bloco.replace("    permissions:\n      contents: read\n      checks: read\n", "").replace(
            "          HEAD_SHA:", "          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}\n          HEAD_SHA:", 1)
        self.assertEqual(token_sem_permissao("\njobs:\n  pareceres:\n" + no_passo), ["pareceres"])
        self.assertEqual(token_sem_permissao("\njobs:\n  pareceres:\n" + com_env), [])  # permissions declarada: não acusa

    def agregador(self, pareceres, evento, **outros):
        """Executa o `run:` do agregador de verdade (como o Actions: bash -eo pipefail); devolve o rc."""
        texto = (RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        (passo,) = {j["id"]: j for j in ci.ler_jobs(texto)}["agregador"]["passos"]
        env = {"PATH": "/usr/bin:/bin", "PASSOS": "success", "PARECERES": pareceres, "VERIFICACOES": "success",
               "PARTES": "success", "PULADOS": "success", "MUTACAO_LISTA": "success", "MUTACAO": "success", "EVENTO": evento}
        env.update(outros)
        return subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", passo["run"]],
                              env=env, capture_output=True, text=True, timeout=30).returncode

    def test_agregador_reprova_parecer_que_nao_deu_success_em_pr(self):
        """CI-PARECER-NAO-BARRA-SUITE (J2): em PR só success passa; skipped, failure, cancelled e vazio reprovam."""
        self.assertEqual(self.agregador("success", "pull_request"), 0)
        for resultado in ("failure", "skipped", "cancelled", ""):
            with self.subTest(resultado):
                self.assertNotEqual(self.agregador(resultado, "pull_request"), 0)

    def test_agregador_fora_de_pr_aceita_so_skipped_ou_success(self):
        for evento in ("push", "workflow_dispatch"):
            for resultado, esperado in (("skipped", 0), ("success", 0), ("failure", 1), ("cancelled", 1)):
                with self.subTest(evento=evento, resultado=resultado):
                    self.assertEqual(bool(self.agregador(resultado, evento)), bool(esperado))

    def test_agregador_exige_os_demais_jobs_mesmo_com_pareceres_verde(self):
        for var in ("PASSOS", "VERIFICACOES", "PARTES", "PULADOS", "MUTACAO_LISTA", "MUTACAO"):
            with self.subTest(var):
                self.assertNotEqual(self.agregador("success", "pull_request", **{var: "failure"}), 0)

    def test_gate_do_commit_so_de_parecer_le_o_agregador_e_registra_o_motivo(self):
        """CI-ATALHO-COMMIT-SO-PARECER (A2 da E1.4): sem defeito, o gate segue no agregador `bateria`; o motivo fica no ci.yml."""
        texto = (RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        jobs = {j["id"]: j for j in ci.ler_jobs(texto)}
        self.assertEqual(ci.pernas(jobs["agregador"])[0][0]["nome"], "bateria")  # E47.6: o sufixo da espera some no check local
        (gate,) = [p for p in jobs["bateria"]["passos"] if p["id"] == "gate"]
        self.assertIn('select(.name == "bateria" and .app.slug == "github-actions")', gate["run"])
        self.assertIn("CI-ATALHO-COMMIT-SO-PARECER", texto)
        self.assertIn("o gate lê o check \"bateria\" (o agregador), não os jobs da", texto)

    def test_job_pareceres_so_roda_em_pr_e_sem_needs(self):
        """A guarda do job (:550): sem `if:` de PR ele rodaria em push; com needs poderia ser pulado em PR."""
        texto = (RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        job = {j["id"]: j for j in ci.ler_jobs(texto)}["pareceres"]
        self.assertEqual(job["se"], "github.event_name == 'pull_request'")
        self.assertEqual(job["needs"], [])
        # CI-PARECERES-SEM-NEEDS: o motivo de não esperar o job de passos fica escrito junto do job
        self.assertIn("CI-PARECERES-SEM-NEEDS", texto)
        self.assertIn("a rodada extra é o custo que se evita", texto)

    def test_bateria_ferramenta_e_checagens_baratas_antes_dos_testes(self):
        """CI-FERRAMENTA-ANTES: o vermelho barato aparece antes da suíte; testes continuam obrigatórios."""
        texto = (RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        (bateria,) = [j for j in ci.ler_jobs(texto) if j["id"] == "bateria"]
        nomes = [p["nome"] for p in bateria["passos"]]

        def pos(trecho):
            (i,) = [n for n, nome in enumerate(nomes) if trecho in nome]
            return i
        self.assertFalse([n for n in nomes if n.startswith("Testes do Forge")], "a suíte roda nas partes, não nos passos")
        testes = len(nomes)  # SUITE-NO-CI: os passos baratos continuam no job de passos, que não espera a suíte
        for trecho in ("Claude Code CLI", "claude plugin validate", "Nada pula degrau", "changelog.d",
                       "release exige versão", "Segredo, .env"):
            self.assertLess(pos(trecho), testes, trecho)
        self.assertLess(pos("Claude Code CLI"), pos("claude plugin validate"))
        passo = [p for p in bateria["passos"] if "Claude Code CLI" in p["nome"]][0]["run"]
        self.assertIn("claude --version", passo)
        self.assertIn("npm install", passo)
        self.assertNotIn("continue-on-error", texto)
        self.assertNotIn("skip ci", texto)
        for job in ("partes-doze", "rapida-partes-doze"):
            testes = [p for j in ci.ler_jobs(texto) if j["id"] == job for p in j["passos"] if p["nome"] == "Testes do Forge (parte)"]
            self.assertEqual(len(testes), 1, f"o job {job} não tem um passo 'Testes do Forge (parte)'")
            (teste,) = testes
            self.assertNotIn("for ", teste["run"])
            self.assertNotIn("||", teste["run"])

    def test_bateria_lint_e_ferramentas_antes_de_qualquer_codigo_da_branch(self):
        """CI-ORDEM-LINT: actionlint e zizmor baixados e rodados antes de todo passo que executa código da branch."""
        texto = (RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        passos = passos_da_bateria(texto)
        nomes = [p["nome"] for p in passos]
        baixa = [n for n, nome in enumerate(nomes) if nome.startswith("Baixa actionlint")]
        self.assertEqual(len(baixa), 1)
        lint, ziz = nomes.index("actionlint"), [n for n, nome in enumerate(nomes) if nome.startswith("zizmor (offline")][0]
        self.assertLess(baixa[0], lint)
        self.assertLess(lint, ziz)
        self.assertEqual(passos_antes_do_lint_fora_da_lista(texto), [])

    def test_passo_novo_antes_do_lint_reprova(self):
        """CI-LINT-LISTA-ABERTA: a lista é do que pode rodar antes do lint; qualquer outro passo antes do zizmor reprova."""
        texto = (RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        marco = "      - name: actionlint\n"
        self.assertEqual(texto.count(marco), 1)
        novos = {
            "passo de nome novo que roda código da branch": "      - name: Prepara o cache\n        run: python3 scripts/x.py\n",
            "passo sem nome que roda código da branch": "      - run: bash scripts/prepara.sh\n",
            "ação de terceiros fora da lista": "      - uses: terceiro/acao@" + "a" * 40 + " # v1\n",
            "setup permitido sem SHA fixo": "      - uses: actions/setup-python@v7\n",
            "nome do gate copiado com código da branch": (
                "      - name: Gate (commit só de parecer, com a bateria verde no commit anterior, pula os passos pesados)\n"
                "        run: python3 scripts/x.py\n"),
            "download sem checksum": (
                "      - name: Baixa actionlint e zizmor em versão fixa e confere o checksum\n"
                "        run: curl -fsSL -o x https://e.x/y\n"),
            "passo exclusivo do gate com outra condição": (
                "      - name: Testes que leem pareceres (commit só de parecer)\n"
                "        if: ${{ always() || steps.gate.outputs.pesada != 'true' }}\n        run: python3 -m unittest tests.x\n"),
        }
        for caso, passo in novos.items():
            with self.subTest(caso=caso):
                fora = passos_antes_do_lint_fora_da_lista(texto.replace(marco, passo + marco))
                self.assertEqual(len(fora), 1, fora)
        gate = "      - name: " + NOME_DO_GATE + "\n"
        marco_run_gate = "        run: |\n          pesada=true\n"
        marco_run_baixa = "        run: |\n          set -euo pipefail\n"
        so_sem_lint = "        if: " + SO_SEM_LINT + "\n"

        def troca(velho, nova, vezes=1):
            self.assertEqual(texto.count(velho), vezes, velho)
            return texto.replace(velho, nova)

        variantes = {  # sondas dos pareceres de revisão e de segurança: cada uma reprova com ao menos um item
            "SO_SEM_LINT antes do gate roda antes do lint": troca(gate, "      - name: Prepara\n" + so_sem_lint
                                                                  + "        run: bash scripts/prepara.sh\n" + gate),
            "gate com run em bloco |- (corpo não lido)": troca(marco_run_gate, "        run: |-\n          python3 scripts/x.py\n          pesada=true\n"),
            "gate com shell que executa arquivo": troca("        id: gate\n", "        id: gate\n        shell: python {0}\n"),
            "gate com shell em caminho da branch": troca("        id: gate\n", "        id: gate\n        shell: ./scripts/x {0}\n"),
            "gate com BASH_ENV": troca("          BASE_REF: ${{ github.base_ref }}\n        run: |\n          pesada=true",
                                       "          BASE_REF: ${{ github.base_ref }}\n          BASH_ENV: scripts/x.sh\n        run: |\n          pesada=true"),
            "gate com ENV": troca("          BASE_REF: ${{ github.base_ref }}\n        run: |\n          pesada=true",
                                  "          BASE_REF: ${{ github.base_ref }}\n          ENV: scripts/x.sh\n        run: |\n          pesada=true"),
            "gate com perl": troca(marco_run_gate, marco_run_gate + "          perl scripts.pl\n"),
            "gate com ponto e caminho .github": troca(marco_run_gate, marco_run_gate + "          . .github/x\n"),
            "gate com caminho em docs": troca(marco_run_gate, marco_run_gate + "          docs/x\n"),
            "download com perl": troca(marco_run_baixa, marco_run_baixa + "          perl scripts.pl\n"),
            "download com caminho em docs": troca(marco_run_baixa, marco_run_baixa + "          docs/x\n"),
            "download com run em bloco >-": troca(marco_run_baixa, "        run: >-\n          set -euo pipefail\n"),
            "download com shell": troca("        run: |\n          set -euo pipefail\n", "        shell: python {0}\n        run: |\n          set -euo pipefail\n"),
            "defaults de run no job": troca("    env:\n      ACTIONLINT_VERSAO", "    defaults:\n      run:\n        shell: python {0}\n    env:\n      ACTIONLINT_VERSAO"),
            "BASH_ENV no env do job": troca("    env:\n      ACTIONLINT_VERSAO", "    env:\n      BASH_ENV: scripts/x.sh\n      ACTIONLINT_VERSAO"),
            "run do actionlint com comando extra": troca("        run: actionlint -color\n", "        run: bash scripts/x.sh; actionlint -color\n"),
            "run do zizmor com comando extra": troca("        run: zizmor --offline", "        run: bash scripts/x.sh; zizmor --offline"),
            "condição do actionlint fora da esperada": troca("      - name: actionlint\n        if: " + SO_COM_LINT + "\n",
                                                             "      - name: actionlint\n        if: ${{ always() }}\n"),
            "condição do zizmor fora da esperada": troca("        if: " + SO_COM_LINT + "\n        run: zizmor",
                                                         "        if: ${{ always() }}\n        run: zizmor"),
        }
        bloco_env_gate = ("        env:\n          GH_TOKEN: ${{ github.token }}\n          EVENTO: ${{ github.event_name }}\n"
                          "          ACAO: ${{ github.event.action }}\n          ANTES: ${{ github.event.before }}\n"
                          "          HEAD_SHA: ${{ github.event.pull_request.head.sha }}\n          REPO: ${{ github.repository }}\n"
                          "          BASE_REF: ${{ github.base_ref }}\n")
        bloco_env_job = ("    env:\n      ACTIONLINT_VERSAO: \"1.7.12\"\n      ACTIONLINT_SHA256: 8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8\n"
                         "      ZIZMOR_VERSAO: \"1.30.1\"\n      ZIZMOR_SHA256: e65324f4430c2717591937edcec90ccbefaf14c174f8ec9415e03ca875b46e1a\n")
        env_gate = "          BASE_REF: ${{ github.base_ref }}\n        run: |\n          pesada=true"
        variantes.update({  # A4 do review, A1 do QA e A5/A6 da segurança: env e chaves que executam
            "gate com env inline": troca(bloco_env_gate, "        env: {GH_TOKEN: x, BASH_ENV: scripts/x.sh}\n"),
            "download com env em recuo 12": troca("        run: |\n          set -euo pipefail\n", "        env:\n            PATH: ./scripts:/usr/bin:/bin\n        run: |\n          set -euo pipefail\n"),
            "download com env em recuo 14": troca("        run: |\n          set -euo pipefail\n", "        env:\n              LD_PRELOAD: ./x.so\n        run: |\n          set -euo pipefail\n"),
            "download com env de recuo misto": troca("        run: |\n          set -euo pipefail\n", "        env:\n          A: 1\n            PATH: ./scripts\n        run: |\n          set -euo pipefail\n"),
            "setup com env em recuo 12": troca("      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0\n        if: steps.gate.outputs.pesada == 'true'\n",
                                               "      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0\n        env:\n            PATH: ./scripts\n        if: steps.gate.outputs.pesada == 'true'\n"),
            "gate com chave a mais em recuo 12": troca(env_gate, "            PATH: scripts\n" + env_gate),
            "env do job com chave em recuo 8": troca("    env:\n      ACTIONLINT_VERSAO", "    env:\n        PATH: scripts\n      ACTIONLINT_VERSAO"),
            "âncora e merge com shell no gate": troca("      - name: " + NOME_DO_GATE + "\n        id: gate\n", "      - &a\n        shell: python {0}\n      - name: " + NOME_DO_GATE + "\n        <<: *a\n        id: gate\n"),
            "tab no recuo do env do download": troca("        run: |\n          set -euo pipefail\n", "        env:\n\t\t  PATH: ./scripts\n        run: |\n          set -euo pipefail\n"),
            "âncora no env do job": troca("    env:\n      ACTIONLINT_VERSAO: \"1.7.12\"", "    env: &e\n      ACTIONLINT_VERSAO: \"1.7.12\""),
            "alias em valor de chave": troca("        run: actionlint -color\n", "        shell: *a\n        run: actionlint -color\n"),
            "merge em fluxo": troca("jobs:\n", "x: {<<: *a}\njobs:\n"),
            "comentário em recuo 8 no env do download": troca("        run: |\n          set -euo pipefail\n", "        env:\n        # c\n          PATH: ./scripts\n        run: |\n          set -euo pipefail\n"),
            "comentário em recuo 0 no env do download": troca("        run: |\n          set -euo pipefail\n", "        env:\n# c\n          PATH: ./scripts\n        run: |\n          set -euo pipefail\n"),
            "comentário em recuo 4 no env do job": troca("    env:\n      ACTIONLINT_VERSAO", "    env:\n    # c\n      PATH: scripts\n      ACTIONLINT_VERSAO"),
            "gate com chave BASH_ENV entre aspas": troca(env_gate, '          "BASH_ENV": scripts/x.sh\n' + env_gate),
            "gate com PATH": troca(env_gate, "          PATH: scripts\n" + env_gate),
            "gate com GIT_EXTERNAL_DIFF": troca(env_gate, "          GIT_EXTERNAL_DIFF: scripts/x.sh\n" + env_gate),
            "gate com LD_PRELOAD": troca(env_gate, "          LD_PRELOAD: scripts/x.so\n" + env_gate),
            "gate sem uma chave esperada do env": troca(bloco_env_gate, bloco_env_gate.replace("          REPO: ${{ github.repository }}\n", "")),
            "download com env": troca("        run: |\n          set -euo pipefail\n", "        env: {BASH_ENV: scripts/x.sh}\n        run: |\n          set -euo pipefail\n"),
            "actionlint com env inline": troca("        run: actionlint -color\n", "        env: {BASH_ENV: scripts/x.sh}\n        run: actionlint -color\n"),
            "zizmor com env em bloco": troca("        run: zizmor --offline", "        env:\n          PATH: scripts\n        run: zizmor --offline"),
            "chave BASH_ENV entre aspas no job": troca("    env:\n      ACTIONLINT_VERSAO", '    env:\n      "BASH_ENV": scripts/x.sh\n      ACTIONLINT_VERSAO'),
            "PATH no env do job": troca("    env:\n      ACTIONLINT_VERSAO", "    env:\n      PATH: scripts\n      ACTIONLINT_VERSAO"),
            "env inline no job": troca(bloco_env_job, "    env: {BASH_ENV: scripts/x.sh}\n"),
            "env no topo do workflow": troca("jobs:\n", "env: {BASH_ENV: scripts/x.sh}\njobs:\n"),
            "defaults entre aspas no job": troca("    env:\n      ACTIONLINT_VERSAO", '    "defaults": {run: {shell: "python {0}"}}\n    env:\n      ACTIONLINT_VERSAO'),
            "continue-on-error no actionlint": troca("        run: actionlint -color\n", "        continue-on-error: true\n        run: actionlint -color\n"),
            "working-directory no zizmor": troca("        run: zizmor --offline", "        working-directory: scripts\n        run: zizmor --offline"),
        })
        for caso, alterado in variantes.items():
            with self.subTest(caso=caso):
                fora = passos_antes_do_lint_fora_da_lista(alterado)
                self.assertTrue(fora, caso)
        depois = texto.replace("      - name: Testes do Forge\n", novos["passo de nome novo que roda código da branch"]
                               + "      - name: Testes do Forge\n")
        self.assertEqual(passos_antes_do_lint_fora_da_lista(depois), [])  # contraprova: depois do zizmor, vale

    def test_passo_com_bloco_env_e_if(self):
        texto = (
            "jobs:\n  j:\n    name: Meu job\n    if: github.base_ref == 'develop'\n    steps:\n"
            "      - uses: actions/checkout@abc\n        with:\n          fetch-depth: 0\n"
            "      - name: Passo\n        if: github.base_ref == 'main'\n        env:\n          BASE: ${{ github.base_ref }}\n"
            "        run: |\n          echo um\n\n          echo dois\n"
        )
        (job,) = ci.ler_jobs(texto)
        self.assertEqual((job["id"], job["nome"], job["se"]), ("j", "Meu job", "github.base_ref == 'develop'"))
        (passo,) = [p for p in job["passos"] if p["run"]]
        self.assertEqual(passo["run"], "echo um\n\necho dois\n")
        self.assertEqual(passo["env"], {"BASE": "${{ github.base_ref }}"})
        self.assertEqual(passo["se"], "github.base_ref == 'main'")


class InstalacaoDoCliTest(unittest.TestCase):
    """v047 E1.134: o gerenciador de pacotes do runner não roda mais o postinstall do CLI; o instalador do binário roda depois."""

    def test_toda_instalacao_global_do_cli_roda_o_instalador_do_binario_em_seguida(self):
        texto = (RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        linhas = [l.strip() for l in texto.splitlines() if "npm install -g" in l and "@anthropic-ai/claude-code@" in l]
        # F6: o e2e roda uma vez (instalacao-quatorze); a outra instalação é a da validação do plugin
        self.assertEqual(len(linhas), 2, "as duas instalações do CLI (e2e no 3.14, validação do plugin)")
        for linha in linhas:
            instalar, _, resto = linha.partition("npm install -g")
            self.assertIn("&& node \"$(npm root -g)/@anthropic-ai/claude-code/install.cjs\"", resto, linha)
            self.assertLess(resto.index("claude-code@"), resto.index("install.cjs"), linha)
            self.assertRegex(instalar, r"^instalar\(\) \{ $", linha)
            self.assertTrue(linha.endswith("; }"), linha)


class AvisosTest(unittest.TestCase):
    def test_chaves_ignoradas_geram_aviso(self):
        texto = ("env:\n  A: 1\ndefaults:\n  run:\n    shell: sh\njobs:\n  j:\n    env:\n      X: 1\n    steps:\n"
                 "      - name: p\n        working-directory: sub\n        shell: sh\n        run: echo\n")
        avisos = " ".join(ci.avisos_do_workflow("w.yml", texto))
        for chave in ("env", "defaults", "working-directory", "shell"):
            self.assertIn(chave, avisos)

    def test_workflow_sem_chaves_ignoradas_nao_avisa(self):
        self.assertEqual(ci.avisos_do_workflow("w.yml", "jobs:\n  j:\n    steps:\n      - run: echo\n        env:\n          A: 1\n"), [])

    def test_head_pai_restante_gera_aviso(self):
        self.assertTrue(ci.avisos_do_script("git rev-parse HEAD~1"))
        self.assertFalse(ci.avisos_do_script("echo ok"))


class RodarJobTest(unittest.TestCase):
    ctx = ci.contexto_do_pr(PR, "b" * 40)

    def job(self, run, se=""):
        return {"id": "j", "nome": "j", "se": se, "passos": [{"nome": "p", "se": "", "env": {}, "run": run}]}

    def rodar(self, job):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            return ci.rodar_job(job, self.ctx, Path(d), "b" * 40, Path(d))

    def test_passo_que_sai_com_zero_e_ok_e_com_erro_falha(self):
        self.assertEqual(self.rodar(self.job("true\n"))["estado"], ci.OK)
        self.assertEqual(self.rodar(self.job("false\n"))["estado"], ci.FALHOU)

    def test_if_falso_pula_sem_ser_ausencia(self):
        r = self.rodar(self.job("false\n", se="github.base_ref == 'main'"))
        self.assertEqual((r["estado"], r["ausente"]), (ci.PULADO, False))

    def passo(self, nome, run):
        return {"nome": nome, "se": "", "env": {}, "run": run}

    def test_actionlint_ausente_pula_so_o_passo_e_o_resto_do_job_roda(self):
        job = {"id": "j", "nome": "j", "se": "", "passos": [self.passo("lint", "actionlint -color\n"), self.passo("p", "true\n")]}
        original = ci.shutil.which
        ci.shutil.which = lambda _nome: None
        try:
            r = self.rodar(job)
        finally:
            ci.shutil.which = original
        self.assertEqual(r["estado"], ci.OK)

    def test_ferramenta_obrigatoria_ausente_continua_reprovando_com_actionlint_ausente(self):
        job = {"id": "j", "nome": "j", "se": "", "passos": [self.passo("lint", "actionlint\n"), self.passo("s", "shellcheck x\n")]}
        original = ci.shutil.which
        ci.shutil.which = lambda _nome: None
        try:
            r = self.rodar(job)
        finally:
            ci.shutil.which = original
        self.assertEqual((r["estado"], r["ausente"]), (ci.PULADO, True))
        self.assertIn("shellcheck", r["motivo"])

    def test_ferramenta_ausente_pula_como_ausencia(self):
        original = ci.shutil.which
        ci.shutil.which = lambda _nome: None
        try:
            r = self.rodar(self.job("shellcheck --version\n"))
        finally:
            ci.shutil.which = original
        self.assertEqual((r["estado"], r["ausente"], r["obrigatorio"]), (ci.PULADO, True, True))
        self.assertIn("shellcheck", r["motivo"])

    def test_sem_shell_nao_ha_pipefail_como_no_github(self):
        """Regressão B3: sem `shell:` o Actions roda `bash -e {0}`; `false | true` passa."""
        self.assertEqual(self.rodar(self.job("false | true\n"))["estado"], ci.OK)

    def test_shell_bash_declarado_ativa_pipefail(self):
        job = self.job("false | true\n")
        job["passos"][0]["shell"] = "bash"
        self.assertEqual(self.rodar(job)["estado"], ci.FALHOU)

    def test_leitor_guarda_o_shell_do_passo(self):
        (job,) = ci.ler_jobs("jobs:\n  j:\n    steps:\n      - name: p\n        shell: bash\n        run: echo\n")
        self.assertEqual(job["passos"][0]["shell"], "bash")

    def test_contexto_github_desconhecido_no_if_e_sem_suporte(self):
        with self.assertRaises(ValueError):
            ci.avaliar_se("github.nao_existe == ''", self.ctx)

    def test_if_aninhado_demais_e_sem_suporte_legivel(self):
        with self.assertRaises(ValueError) as c:
            ci.avaliar_se("(" * 5000 + "'a'" + ")" * 5000, self.ctx)
        self.assertIn("aninhada", str(c.exception))

    def test_token_so_chega_ao_passo_que_o_declara(self):
        ctx = ci.contexto_do_pr(PR, "b" * 40, "segredo")
        job = {"id": "j", "nome": "j", "se": "", "passos": [
            {"nome": "sem", "se": "", "env": {}, "run": '[ -z "${GITHUB_TOKEN-}" ]\n'},
            {"nome": "com", "se": "", "env": {"GITHUB_TOKEN": "${{ github.token }}"}, "run": '[ "$GITHUB_TOKEN" = segredo ]\n'}]}
        import tempfile
        old = ci.os.environ.get("GITHUB_TOKEN")
        ci.os.environ["GITHUB_TOKEN"] = "do-usuario"
        try:
            with tempfile.TemporaryDirectory() as d:
                self.assertEqual(ci.rodar_job(job, ctx, Path(d), "b" * 40, Path(d))["estado"], ci.OK)
        finally:
            if old is None:
                ci.os.environ.pop("GITHUB_TOKEN")
            else:
                ci.os.environ["GITHUB_TOKEN"] = old

    def test_base_do_pr_substitui_o_primeiro_pai_do_merge(self):
        r = self.rodar(self.job('[ "$(git rev-parse HEAD^1)" = "' + "b" * 40 + '" ]\n'))
        self.assertEqual(r["estado"], ci.OK)

    def test_cada_job_tem_seu_runner_temp(self):
        """Regressão: dois jobs criavam `$RUNNER_TEMP/base` e o segundo falhava com 'already exists'."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            for jid in ("a", "b"):
                job = {**self.job('mkdir "$RUNNER_TEMP/base"\n'), "id": jid}
                self.assertEqual(ci.rodar_job(job, self.ctx, Path(d), "b" * 40, Path(d))["estado"], ci.OK)


class PortoesDeSegurancaTest(unittest.TestCase):
    """Regressões do review de segurança: A1 (fork), A2 (ambiente mínimo), C1 (symlink) e D (status autodeclarado)."""
    PR_BASE = {**PR, "state": "OPEN", "isCrossRepository": False, "headRepositoryOwner": {"login": "dona"}}

    def principal(self, pr, *args):
        """Roda main() com `gh` simulado; devolve (SystemExit ou None, comandos executados). O fetch falha de propósito."""
        chamadas = []

        def gh(*a):
            return {"pr": pr, "repo": {"nameWithOwner": "dona/repo"}, "api": {"object": {"sha": "c" * 40}}}[a[0]]

        def rodar(args, **kw):
            chamadas.append(list(args))
            out = "/repo\n" if args[:2] == ["git", "rev-parse"] else ""
            return ci.subprocess.CompletedProcess(args, 1 if args[:2] == ["git", "fetch"] else 0, out, "")

        velho = (ci.gh_json, ci.rodar, ci.git)
        ci.gh_json, ci.rodar, ci.git = gh, rodar, lambda _raiz, *a: rodar(["git", *a])
        try:
            try:
                ci.main(["7", *args])
                erro = None
            except SystemExit as e:
                erro = e
        finally:
            ci.gh_json, ci.rodar, ci.git = velho
        return erro, chamadas

    def test_pr_de_fork_e_recusado_antes_de_buscar_ou_criar_worktree(self):
        erro, chamadas = self.principal({**self.PR_BASE, "isCrossRepository": True, "headRepositoryOwner": {"login": "fulano"}})
        self.assertIn("fork", str(erro.code))
        self.assertFalse([c for c in chamadas if c[:2] in (["git", "fetch"], ["git", "worktree"])])

    def test_pr_de_fork_com_confiar_segue_e_avisa(self):
        erro, chamadas = self.principal({**self.PR_BASE, "isCrossRepository": True}, "--confiar")
        self.assertIn("buscar", str(erro.code))  # passou do portão e foi até o fetch
        self.assertTrue([c for c in chamadas if c[:2] == ["git", "fetch"]])

    def test_pr_do_mesmo_repositorio_segue_sem_confiar(self):
        erro, _ = self.principal(self.PR_BASE)
        self.assertIn("buscar", str(erro.code))

    def test_pedido_ao_gh_inclui_origem_da_cabeca(self):
        import inspect
        self.assertIn("isCrossRepository", inspect.getsource(ci.main))
        self.assertIn("headRepositoryOwner", inspect.getsource(ci.main))

    def test_passo_so_ve_ambiente_da_lista_branca(self):
        import tempfile
        nomes = {"FORGE_TESTE_CRED_TOKEN": "x", "FORGE_TESTE_PROXY_PASSWORD": "y", "LC_ALL": "C"}
        job = {"id": "j", "nome": "j", "se": "", "passos": [
            {"nome": "sem", "se": "", "env": {}, "run": 'env | grep -c "^FORGE_TESTE_" | grep -qx 0\n'},
            {"nome": "lc", "se": "", "env": {}, "run": '[ "$LC_ALL" = C ] && [ -n "$PATH" ]\n'},
            {"nome": "decl", "se": "", "env": {"FORGE_TESTE_DECLARADA": "v"}, "run": '[ "$FORGE_TESTE_DECLARADA" = v ]\n'}]}
        antigo = dict(ci.os.environ)
        ci.os.environ.update(nomes)
        try:
            with tempfile.TemporaryDirectory() as d:
                r = ci.rodar_job(job, ci.contexto_do_pr(PR, "b" * 40), Path(d), "b" * 40, Path(d))
        finally:
            ci.os.environ.clear()
            ci.os.environ.update(antigo)
        self.assertEqual(r["estado"], ci.OK, r)

    def test_ambiente_minimo_filtra_por_nome(self):
        env = ci.ambiente_minimo({"PATH": "/bin", "HOME": "/h", "LC_TIME": "C", "AWS_X": "1", "GITHUB_TOKEN": "t"})
        self.assertEqual(set(env), {"PATH", "HOME", "LC_TIME"})

    def test_workflow_symlink_conta_como_ausente(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "alvo.yml").write_text("jobs:\n", encoding="utf-8")
            (d / "ci.yml").symlink_to(d / "alvo.yml")
            (d / "ok.yml").write_text("jobs:\n", encoding="utf-8")
            self.assertIsNone(ci.ler_workflow(d / "ci.yml"))
            self.assertIsNone(ci.ler_workflow(d / "nao-existe.yml"))
            self.assertEqual(ci.ler_workflow(d / "ok.yml"), "jobs:\n")

    def test_publicar_recusa_pr_que_altera_a_propria_bateria(self):
        for arquivo in (".github/workflows/ci.yml", "tests/catraca.py"):
            with self.assertRaises(SystemExit) as c:
                ci.recusar_publicacao(["README.md", arquivo])
            self.assertIn("--publicar recusado", str(c.exception.code))
        ci.recusar_publicacao(["README.md", "tests/test_x.py", ".github/dependabot.yml"])

    def repo_com(self, d, antes, depois):
        """Repositório descartável: `antes` vira o commit base; `depois` (renomeações e edições) vira a cabeça."""
        import subprocess
        def git(*a):
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *a],
                           cwd=d, check=True, capture_output=True, env=sem_manutencao())
        git("init", "-q")
        for nome in antes:
            (Path(d) / nome).parent.mkdir(parents=True, exist_ok=True)
            (Path(d) / nome).write_text("conteudo identico\n" * 20, encoding="utf-8")
        git("add", "-A")
        git("commit", "-q", "-m", "base")
        base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=d, text=True, capture_output=True,
                              env=sem_manutencao()).stdout.strip()
        depois(git, Path(d))
        git("add", "-A")
        git("commit", "-q", "-m", "cabeca")
        sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=d, text=True, capture_output=True,
                              env=sem_manutencao()).stdout.strip()
        return base, sha

    def test_publicar_recusa_renomear_a_catraca(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            base, sha = self.repo_com(d, ["tests/catraca.py", "README.md"], lambda git, r: git("mv", "tests/catraca.py", "tests/outro.py"))
            alterados = ci.arquivos_alterados(d, base, sha)
            self.assertIn("tests/catraca.py", alterados)
            with self.assertRaises(SystemExit) as c:
                ci.recusar_publicacao(alterados)
            self.assertIn("--publicar recusado", str(c.exception.code))

    def test_publicar_recusa_se_o_git_diff_falha(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            base, _ = self.repo_com(d, ["README.md"], lambda git, r: (r / "x.txt").write_text("x"))
            with self.assertRaises(SystemExit) as c:
                ci.arquivos_alterados(d, base, "0" * 40)  # sha inexistente: o git diff falha
            self.assertIn("git diff", str(c.exception.code))

    def test_publicar_deixa_passar_pr_que_so_altera_o_readme(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            def mexe(git, r):
                (r / "README.md").write_text("outro texto\n", encoding="utf-8")
            base, sha = self.repo_com(d, ["README.md", "tests/catraca.py"], mexe)
            alterados = ci.arquivos_alterados(d, base, sha)
            self.assertEqual(alterados, ["README.md"])
            ci.recusar_publicacao(alterados)

    def test_publicar_recusa_no_fluxo_principal_antes_de_rodar_a_bateria(self):
        chamadas = []

        def rodar(args, **kw):
            chamadas.append(list(args))
            out = {"rev-parse": "/repo\n", "merge-base": "c" * 40 + "\n", "diff": ".github/workflows/ci.yml\0"}.get(args[1], "")
            return ci.subprocess.CompletedProcess(args, 0, out, "")

        velho = (ci.gh_json, ci.rodar, ci.git)
        ci.gh_json = lambda *a: self.PR_BASE if a[0] == "pr" else {"nameWithOwner": "dona/repo", "object": {"sha": "c" * 40}}
        ci.rodar, ci.git = rodar, lambda _raiz, *a: rodar(["git", *a])
        try:
            with self.assertRaises(SystemExit) as c:
                ci.main(["7", "--publicar"])
        finally:
            ci.gh_json, ci.rodar, ci.git = velho
        self.assertIn("--publicar recusado", str(c.exception.code))
        self.assertFalse([x for x in chamadas if x[:2] == ["git", "worktree"] or x[0] == "gh"])

    def test_ajuda_diz_que_o_status_e_autodeclarado(self):
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), self.assertRaises(SystemExit):
            ci.main(["--help"])
        self.assertIn("AUTODECLARADO", buf.getvalue())
        self.assertIn("--confiar", buf.getvalue())


class SinalTest(unittest.TestCase):
    """INT e TERM num processo real: limpam a worktree e a pasta temporária, rc 128+sinal, sem traceback."""

    def setUp(self):
        import json
        import os
        import subprocess
        import tempfile
        self.os, self.subprocess = os, subprocess
        self.dir = Path(tempfile.mkdtemp(prefix="sinal."))
        self.addCleanup(__import__("shutil").rmtree, self.dir, True)
        origem, repo, binp, self.tmp = (self.dir / n for n in ("origem.git", "repo", "bin", "tmp"))
        for d in (binp, self.tmp):
            d.mkdir()
        git = lambda *a, cwd=repo: subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True,
                                                  env=sem_manutencao({**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                                                                     "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}))
        self.git = git
        git("init", "-q", "--bare", str(origem), cwd=self.dir)
        remoto_sem_manutencao(origem)
        git("init", "-q", "-b", "develop", str(repo), cwd=self.dir)
        (repo / ".github" / "workflows").mkdir(parents=True)
        (repo / ".github" / "workflows" / "ci.yml").write_text(
            "name: CI\njobs:\n  lento:\n    name: lento\n    runs-on: ubuntu-latest\n    steps:\n"
            "      - name: espera\n        run: |\n          echo comecou > \"$RUNNER_TEMP/../../comecou\"\n          sleep 120\n")
        git("add", "-A")
        git("commit", "-q", "-m", "x")
        git("remote", "add", "origin", str(origem))
        git("push", "-q", "origin", "develop")
        sha = git("rev-parse", "HEAD").stdout.strip()
        git("push", "-q", "origin", f"{sha}:refs/pull/7/head")
        pr = {"number": 7, "headRefOid": sha, "headRefName": "melhoria/x", "baseRefName": "develop", "body": "",
              "author": {"login": "a"}, "state": "OPEN", "isCrossRepository": False, "headRepositoryOwner": {"login": "a"}}
        gh = binp / "gh"
        gh.write_text(f"#!/bin/sh\ncase \"$1 $2\" in\n 'pr view') cat <<'J'\n{json.dumps(pr)}\nJ\n;;\n"
                      " 'repo view') echo '{\"nameWithOwner\": \"a/b\"}';;\n 'auth token') echo tok;;\n"
                      f" 'api repos/a/b/git/ref/heads/develop') echo '{json.dumps({'object': {'sha': sha}})}';;\nesac\n")
        gh.chmod(0o755)
        self.repo = repo
        self.env = {**os.environ, "PATH": f"{binp}:{os.environ['PATH']}", "TMPDIR": str(self.tmp)}

    def _interromper(self, sinal):
        p = self.subprocess.Popen([str(RAIZ / "scripts" / "ci-local"), "7"], cwd=self.repo, env=self.env,
                                  stdout=self.subprocess.PIPE, stderr=self.subprocess.STDOUT, text=True)
        import time
        marca = self.tmp / "comecou"
        for _ in range(300):
            if marca.exists() or any(self.tmp.glob("ci-local.*/**/comecou")) or p.poll() is not None:
                break
            time.sleep(0.1)
        time.sleep(0.5)
        self.assertIsNone(p.poll(), "o script terminou antes do sinal")
        p.send_signal(sinal)
        saida, _ = p.communicate(timeout=30)
        return p.returncode, saida

    def _confere(self, rc, saida, esperado):
        self.assertEqual(rc, esperado, saida)
        self.assertNotIn("Traceback", saida)
        self.assertIn("interrompido", saida)
        self.assertEqual(list(self.tmp.glob("ci-local.*")), [])
        self.assertNotIn("ci-local.", self.git("worktree", "list").stdout)

    def test_int_limpa_e_sai_130_sem_traceback(self):
        import signal
        self._confere(*self._interromper(signal.SIGINT), 130)

    def test_term_limpa_e_sai_143_sem_traceback(self):
        import signal
        self._confere(*self._interromper(signal.SIGTERM), 143)


class MatrizNeedsEAgregadorTest(unittest.TestCase):
    """0.43.1 (frente D): o ci.yml em partes (`strategy.matrix` com `parte`, `needs` e agregadores com `always()`)."""
    ctx = ci.contexto_do_pr(PR, "b" * 40)

    def setUp(self):
        import tempfile
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def jobs_reais(self):
        return ci.ler_jobs((RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))

    def rodar_com(self, jobs, falha=None):
        """Os jobs sem `needs` viram resultado pronto (a suíte não roda aqui); o agregador roda os passos dele de verdade."""
        chamados = []

        def rodar(job, ctx, raiz, base, tmp):
            # o teto de pulados (T3) soma o que as partes publicam; aqui as partes não rodam, então ele também é pronto; as partes
            # dependem do job prévio da árvore (M2) e também viram resultado pronto
            if (job.get("needs") and not job["id"].startswith(("pulados-", "partes-")) and job["id"] != "verificacoes") or not ci.avaliar_se(job["se"], ctx):
                return ci.rodar_job(job, ctx, self.tmp, base, self.tmp)
            chamados.append((job["nome"], ctx.get("matrix.parte")))
            if ctx.get("matrix.parte"):  # a parte verde deixa os pulados no RUNNER_TEMP dela, para o upload (T3)
                pasta = ci.pasta_do_job(self.tmp, job) / "pulados"
                pasta.mkdir(parents=True, exist_ok=True)
                (pasta / f"parte-{ctx['matrix.parte']}.json").write_text("{}")
            return ci.resultado(job["nome"], ci.FALHOU if job["nome"] == falha else ci.OK)

        return ci.rodar_jobs(jobs, self.ctx, self.tmp, "b" * 40, self.tmp, rodar=rodar), chamados

    def test_leitor_entende_matriz_e_needs_do_ci_real(self):
        jobs = {j["id"]: j for j in self.jobs_reais()}
        for job in ("partes-doze", "rapida-partes-doze"):
            self.assertEqual(jobs[job]["matriz"], {"parte": [str(k) for k in range(1, 11)]})
        self.assertEqual(jobs["rapida"]["needs"], ["arvore-envio", "rapida-partes-doze", "rapida-pulados-doze"])
        self.assertNotIn("rapida-quatorze", jobs)  # F6
        self.assertNotIn("partes-quatorze", jobs)
        self.assertEqual(jobs["agregador"]["needs"], ["bateria", "pareceres", "verificacoes", "partes-doze", "pulados-doze", "mutacao-lista", "mutacao"])
        self.assertEqual(jobs["verificacoes"]["needs"], ["bateria"])  # A18: Provas, shellcheck e e2e esperam os passos baratos
        self.assertEqual(jobs["bateria-python-tres-quatorze"]["needs"],
                         ["instalacao-quatorze"])
        (upload,) = [p for p in jobs["partes-doze"]["passos"] if p["uses"].startswith("actions/upload-artifact@")]
        self.assertEqual(upload["com"]["name"], "pulados-doze-${{ matrix.parte }}")
        (download,) = [p for p in jobs["pulados-doze"]["passos"] if p["uses"].startswith("actions/download-artifact@")]
        self.assertEqual(download["com"]["pattern"], "pulados-doze-*")
        self.assertEqual((ci.pernas(jobs["agregador"])[0][0]["nome"], jobs["bateria-python-tres-quatorze"]["nome"]),
                         ("bateria", "bateria (python 3.14)"))  # E47.1: sufixo só na espera, que some no check local

    def test_artefato_da_perna_vai_ao_job_que_baixa_mesmo_reaproveitada(self):  # T3
        passos_parte = ("    strategy:\n      matrix:\n        parte: [1, 2]\n    steps:\n"
                        "      - env:\n          PARTE: ${{{{ matrix.parte }}}}\n"
                        "        run: mkdir -p \"$RUNNER_TEMP/p\" && echo $PARTE > \"$RUNNER_TEMP/p/x-$PARTE.txt\"\n"
                        "      - uses: actions/upload-artifact@" + "a" * 40 + " # v7\n        with:\n"
                        "          name: art-{v}-${{{{ matrix.parte }}}}\n"
                        "          path: ${{{{ runner.temp }}}}/p/x-${{{{ matrix.parte }}}}.txt\n")
        soma = ("    steps:\n      - uses: actions/download-artifact@" + "b" * 40 + " # v8\n        with:\n"
                "          pattern: art-{v}-*\n          path: ${{{{ runner.temp }}}}/baixados\n"
                "      - run: test \"$(cat \"$RUNNER_TEMP\"/baixados/*.txt | sort | tr -d '\\n')\" = 12\n")
        texto = "jobs:\n"
        for v in ("um", "dois"):
            texto += f"  partes-{v}:\n" + passos_parte.format(v=v) + f"  soma-{v}:\n    needs: [partes-{v}]\n" + soma.format(v=v)
        resultados = ci.rodar_jobs(ci.ler_jobs(texto), self.ctx, self.tmp, "b" * 40, self.tmp)
        por_nome = {r["nome"]: r for r in resultados}
        self.assertIn("reaproveitado", por_nome["partes-dois"]["motivo"])
        self.assertEqual((por_nome["soma-um"]["estado"], por_nome["soma-dois"]["estado"]), (ci.OK, ci.OK), resultados)

    def test_needs_em_lista_de_tracos_e_numa_palavra(self):
        texto = ("jobs:\n  a:\n    steps:\n      - run: true\n  b:\n    needs: a\n    steps:\n      - run: true\n"
                 "  c:\n    needs:\n      - a\n      - b\n    steps:\n      - run: true\n")
        self.assertEqual([j["needs"] for j in ci.ler_jobs(texto)], [[], ["a"], ["a", "b"]])
        self.assertEqual([len(j["passos"]) for j in ci.ler_jobs(texto)], [1, 1, 1])

    def test_cada_perna_roda_uma_vez_e_a_igual_reaproveita(self):
        resultados, chamados = self.rodar_com(self.jobs_reais())
        partes = [c for c in chamados if c[1]]
        self.assertEqual(partes, [(f"suíte (python 3.12, parte {k}/10)", str(k)) for k in range(1, 11)])
        por_nome = {r["nome"]: r for r in resultados}
        self.assertFalse([n for n in por_nome if "python 3.14, parte" in n])  # F6: no 3.14 só a instalação e a fumaça
        self.assertEqual(ci.status(resultados)[0], "success")
        self.assertIn("resumo de bateria: success, pareceres: success, verificacoes: success, partes-doze: success", por_nome["bateria"]["motivo"])
        self.assertEqual(por_nome["bateria (python 3.14)"]["estado"], ci.OK)
        self.assertEqual(por_nome["checagem rápida (push na develop)"]["estado"], ci.PULADO)

    def test_agregador_reprova_com_uma_perna_vermelha(self):
        resultados, _ = self.rodar_com(self.jobs_reais(), falha="suíte (python 3.12, parte 2/10)")
        por_nome = {r["nome"]: r for r in resultados}
        # F6: a perna vermelha é do 3.12 e reprova só o agregador dele; o "bateria (python 3.14)" junta a instalação e a fumaça
        self.assertEqual((por_nome["bateria"]["estado"], por_nome["bateria (python 3.14)"]["estado"]), (ci.FALHOU, ci.OK))
        self.assertEqual(por_nome["bateria (passos)"]["estado"], ci.OK)
        self.assertEqual(ci.status(resultados)[0], "failure")

    def test_passo_barato_vermelho_pula_a_suite_e_reprova_os_agregadores(self):
        """A18: as partes esperam o job de passos (lint, degrau, validação, changelog, neutralidade); vermelho nele, nenhuma
        parte roda e o agregador `bateria` reprova sem esperar a suíte."""
        resultados, chamados = self.rodar_com(self.jobs_reais(), falha="bateria (passos)")
        self.assertEqual([c for c in chamados if c[1]], [])
        por_nome = {r["nome"]: r for r in resultados}
        for versao in ("3.12",):
            for k in range(1, 11):
                nome = f"suíte (python {versao}, parte {k}/10)"
                self.assertIn(nome, por_nome)
                self.assertEqual(por_nome[nome]["estado"], ci.PULADO)
        self.assertEqual(por_nome["bateria (verificações longas)"]["estado"], ci.PULADO)  # A1: o vermelho barato pula o job longo
        # F6: o agregador do 3.14 só junta a instalação e a fumaça, que não esperam os passos baratos
        self.assertEqual((por_nome["bateria"]["estado"], por_nome["bateria (python 3.14)"]["estado"]), (ci.FALHOU, ci.OK))
        self.assertEqual(ci.status(resultados)[0], "failure")

    def test_need_sem_job_reprova_e_job_sem_always_e_pulado(self):
        texto = ("jobs:\n  a:\n    steps:\n      - run: false\n  b:\n    needs: [a]\n    steps:\n      - run: true\n"
                 "  c:\n    needs: [x]\n    steps:\n      - run: true\n")
        resultados = ci.rodar_jobs(ci.ler_jobs(texto), self.ctx, self.tmp, "b" * 40, self.tmp)
        self.assertEqual([(r["nome"], r["estado"]) for r in resultados], [("a", ci.FALHOU), ("b", ci.PULADO), ("c", ci.PULADO)])
        self.assertFalse(ci.pulado_obrigatorio(resultados[1]))
        self.assertTrue(ci.pulado_obrigatorio(resultados[2]))

    def test_if_com_funcoes_de_status_negacao_e_chaves(self):
        self.assertTrue(ci.avaliar_se("${{ !cancelled() && github.event_name == 'pull_request' }}", self.ctx))
        self.assertTrue(ci.avaliar_se("always() && (github.event_name != 'push' || github.ref != 'refs/heads/develop')", self.ctx))
        self.assertFalse(ci.avaliar_se("github.event_name == 'push' && github.ref == 'refs/heads/develop'", self.ctx))
        self.assertFalse(ci.avaliar_se("failure() || cancelled()", self.ctx))
        with self.assertRaises(ci.PassoDinamico):
            ci.avaliar_se("steps.gate.outputs.pesada == 'true'", self.ctx)
        self.assertFalse(ci.avaliar_se("steps.gate.outputs.pesada == 'true'", self.ctx, saidas_lidas=True))

    def test_saida_do_passo_decide_o_if_dos_seguintes(self):
        for valor, esperado in (("true", ci.FALHOU), ("false", ci.OK)):
            with self.subTest(pesada=valor):
                job = {"id": f"j{valor}", "nome": "j", "se": "", "passos": [
                    {"nome": "gate", "id": "gate", "se": "", "env": {}, "run": f'echo "pesada={valor}" >> "$GITHUB_OUTPUT"\n'},
                    {"nome": "pesado", "se": "${{ !cancelled() && steps.gate.outputs.pesada == 'true' }}", "env": {}, "run": "false\n"},
                    {"nome": "leve", "se": "${{ !cancelled() && steps.gate.outputs.pesada != 'true' }}", "env": {}, "run": "true\n"}]}
                self.assertEqual(ci.rodar_job(job, self.ctx, self.tmp, "b" * 40, self.tmp)["estado"], esperado)

    def test_apt_get_e_preparo_do_runner(self):
        self.assertTrue(ci.PASSO_DE_PREPARO.search("sudo apt-get install -y x\n"))

    def test_changelog_compara_com_o_pai_do_commit_de_juncao_e_nao_com_a_base_do_evento(self):
        """CI-CHANGELOG-BASE: com a develop andando, o passo recebe o pai da junção (HEAD^1), nunca o base.sha velho do evento."""
        import os
        import subprocess
        import tempfile
        texto = (RAIZ / ".github" / "workflows" / "ci.yml").read_text()
        (passo,) = [p for p in passos_da_bateria(texto) if p["nome"].startswith("develop - mudança na fábrica exige fragmento")]
        with tempfile.TemporaryDirectory() as d:
            env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                   "GIT_COMMITTER_EMAIL": "t@t", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}

            def git(*a):
                return subprocess.run(["git", *a], cwd=d, env=sem_manutencao(env), check=True, capture_output=True, text=True).stdout.strip()
            git("init", "-q", "-b", "develop")
            Path(d, "bin").mkdir()
            Path(d, "bin", "forge-changelog").write_text("import sys\nprint('BASE=' + sys.argv[sys.argv.index('--base') + 1])\n")
            git("add", ".")
            git("commit", "-qm", "a")
            velha = git("rev-parse", "HEAD")
            git("switch", "-qc", "pr")
            Path(d, "x").write_text("x")
            git("add", ".")
            git("commit", "-qm", "pr")
            git("switch", "-q", "develop")
            Path(d, "y").write_text("y")
            git("add", ".")
            git("commit", "-qm", "outro pr")
            nova = git("rev-parse", "HEAD")
            git("merge", "-q", "--no-ff", "-m", "juncao", "pr")
            self.assertEqual(git("rev-parse", "HEAD^1"), nova)
            r = subprocess.run(["bash", "-e", "-c", passo["run"]], cwd=d, env={**env, "BASE": velha},
                               capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), "BASE=" + nova)


class EsperaAmarelaNosWorkflows(unittest.TestCase):
    """F1-ESPERA-NAO-E-VERMELHO (v0481 E47.1): rc 3 do script grava o sufixo que renomeia o check exigido (pendente); rc 1,
    API fora do ar ou o check exigido já verde no head ficam vermelhos; o agregador da catraca só passa com a conferência verde."""

    CASOS = {"ci.yml": ("pareceres", "bateria", " (suíte verde, falta parecer)"), "catraca.yml": ("conferencia", "catraca", " (conferência verde, falta rótulo)")}

    def jobs(self, arquivo):
        return {j["id"]: j for j in ci.ler_jobs((RAIZ / ".github" / "workflows" / arquivo).read_text(encoding="utf-8"))}

    def job(self, arquivo, nome):
        """O job pelo id, com asserção explícita (A4 do QA): na base sem ele o teste reprova por asserção, não por KeyError."""
        jobs = self.jobs(arquivo)
        self.assertIn(nome, jobs, f"{arquivo}: sem o job {nome}")
        return jobs[nome]

    def agregador(self, arquivo):
        job, check, _ = self.CASOS[arquivo]
        self.job(arquivo, job)
        agregadores = [j for j in self.jobs(arquivo).values() if job in j["needs"] and j["nome"].startswith(check + "$")]
        self.assertEqual(len(agregadores), 1, f"{arquivo}: agregador {check} com o sufixo de {job}")
        return agregadores[0]

    def fim_do_passo(self, arquivo):
        job, _, _ = self.CASOS[arquivo]
        passos = [p for p in self.job(arquivo, job)["passos"] if "rc=0\n" in p["run"]]
        self.assertEqual(len(passos), 1, f"{arquivo}: um passo com o rc do script")
        return "rc=0\n" + passos[0]["run"].split("rc=0\n", 1)[1]

    def roda(self, arquivo, rc, gh):
        """O fim do passo com python3 e gh falsos (subprocesso com ambiente limpo): (rc, saída GITHUB_OUTPUT, args do gh)."""
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            (pasta / "python3").write_text(f"#!/bin/sh\nexit {rc}\n")
            (pasta / "gh").write_text(f"#!/bin/sh\necho \"$@\" > {pasta}/gh.args\n{gh}\n")
            for nome in ("python3", "gh"):
                (pasta / nome).chmod(0o755)
            saida = pasta / "saida"
            saida.write_text("")
            env = {"PATH": f"{pasta}:/usr/bin:/bin", "GITHUB_OUTPUT": str(saida), "HEAD_SHA": "a" * 40}
            p = subprocess.run(["bash", "--noprofile", "--norc", "-e", "-c", self.fim_do_passo(arquivo)],
                               env=env, capture_output=True, text=True, timeout=30)
            args = (pasta / "gh.args").read_text() if (pasta / "gh.args").exists() else ""
            return p.returncode, saida.read_text(), args

    def test_espera_grava_o_sufixo_e_defeito_ou_verde_velho_fica_vermelho(self):
        for arquivo, (_, check, sufixo) in self.CASOS.items():
            with self.subTest(arquivo):
                self.assertEqual(self.roda(arquivo, 0, "exit 9")[:2], (0, ""))
                self.assertEqual(self.roda(arquivo, 1, "exit 9")[:2], (1, ""))
                for estado in ("nenhum", "failure"):  # A3 do QA: rc 1 com a API respondendo um estado de espera segue vermelho
                    with self.subTest(arquivo=arquivo, rc=1, estado=estado):
                        self.assertEqual(self.roda(arquivo, 1, f"echo {estado}")[:2], (1, ""))
                rc, saida, args = self.roda(arquivo, 3, "echo nenhum")
                self.assertEqual((rc, saida), (0, f"espera={sufixo}\n"))
                self.assertIn(f"check_name={check}&", args)
                # E47.6 (A4 da segurança): só uma lista fechada de estados do último check do head vale como espera
                for estado in ("failure", "cancelled", "timed_out", "action_required", "stale"):
                    with self.subTest(arquivo=arquivo, estado=estado):
                        self.assertEqual(self.roda(arquivo, 3, f"echo {estado}")[:2], (0, f"espera={sufixo}\n"))
                for estado in ("success", "null", "skipped", "neutral", "", "in_progress"):
                    with self.subTest(arquivo=arquivo, estado=estado):
                        self.assertEqual(self.roda(arquivo, 3, f"echo {estado}")[:2], (1, ""))
                self.assertEqual(self.roda(arquivo, 3, "exit 1")[:2], (1, ""))

    def test_check_exigido_tem_o_sufixo_da_saida_e_o_da_catraca_exige_a_conferencia(self):
        for arquivo, (job, check, _) in self.CASOS.items():
            with self.subTest(arquivo):
                agregador = self.agregador(arquivo)
                self.assertTrue(agregador["nome"].endswith(f"&& needs.{job}.outputs.espera || '' }}}}"), agregador["nome"])
                self.assertEqual(ci.pernas(agregador)[0][0]["nome"], check)
                self.assertIn("always()", agregador["se"])
        passos = self.job("catraca.yml", "catraca")["passos"]
        self.assertEqual(len(passos), 1)
        passo = passos[0]
        for resultado, esperado in (("success", 0), ("failure", 1), ("cancelled", 1), ("skipped", 1), ("", 1)):
            with self.subTest(resultado=resultado):
                p = subprocess.run(["bash", "--noprofile", "--norc", "-e", "-c", passo["run"]],
                                   env={"PATH": "/usr/bin:/bin", "CONFERENCIA": resultado}, capture_output=True, text=True, timeout=30)
                self.assertEqual(bool(p.returncode), bool(esperado))

    def test_agregador_da_catraca_tem_permissions_vazio_proprio(self):
        """E14.53 (CATRACA-AGREGADOR-PERMISSOES): o agregador só lê `needs`; não herda o contents: read do topo."""
        texto = (RAIZ / ".github" / "workflows" / "catraca.yml").read_text(encoding="utf-8")
        bloco = re.search(r"(?ms)^  catraca:\n(.*?)(?=^  \S|\Z)", texto)
        self.assertIsNotNone(bloco, "catraca.yml: sem o job catraca")
        cabecalho = bloco.group(1).split("    steps:")[0]
        self.assertRegex(cabecalho, r"(?m)^    permissions: \{\}\s*$", "catraca.yml: o job catraca sem `permissions: {}` próprio")

    def test_sufixo_so_com_todos_os_needs_verdes(self):
        """E47.6 (A1 da segurança): com um `needs` do agregador fora de success, o nome é o exato (o defeito fica vermelho nele);
        a condição do sufixo é avaliada pelo avaliador do ci-local, com cada `needs` reprovado de cada vez."""
        for arquivo, (job, check, _) in self.CASOS.items():
            agregador = self.agregador(arquivo)
            m = re.fullmatch(rf"{check}\$\{{\{{ (?:github\.event_name != 'pull_request' && ' \(fora de PR\)' \|\| )?\((.+)\) && needs\.{job}\.outputs\.espera \|\| '' \}}\}}", agregador["nome"])
            self.assertIsNotNone(m, agregador["nome"])
            verdes = {f"needs.{n}.result": "success" for n in agregador["needs"]}
            self.assertTrue(ci.avaliar_se(m.group(1), verdes))
            for n in agregador["needs"]:
                for resultado in ("failure", "cancelled", "skipped"):
                    with self.subTest(arquivo=arquivo, need=n, resultado=resultado):
                        self.assertFalse(ci.avaliar_se(m.group(1), {**verdes, f"needs.{n}.result": resultado}))


if __name__ == "__main__":
    unittest.main()
