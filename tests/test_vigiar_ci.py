"""bin/forge-vigiar-ci (O6-VIGIA-CI-POR-PR, PR-2 e PR-3): espera os checks do head do PR, avisa o resultado e grava o
batimento `vigia-ci.json` ao lado do `agentes.json`."""
import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FERRAMENTA = RAIZ / "bin" / "forge-vigiar-ci"
# gh falso, casado pelo comando inteiro (sem rede, R-CUSTO): o `pr view` n devolve resp/<n>.json (o último se repete; com
# resp/rc, sai com esse código depois); o ruleset e a proteção da develop devolvem resp/regras.json e resp/protecao.json, com o
# código de resp/regras.rc e resp/protecao.rc (o ruleset pela `--paginate`: as páginas seguidas no regras.json, como o gh as
# imprime); outro comando sai 99. Com resp/apagar, o `pr view` apaga o gh falso.
GH_FALSO = """#!/bin/sh
printf '%s\\n' "$*" >> "$GH_DIR/log"
case "$*" in
  "api --paginate repos/{owner}/{repo}/rules/branches/develop?per_page=100") f=regras ;;
  "api repos/{owner}/{repo}/branches/develop/protection/required_status_checks") f=protecao ;;
  "pr view "*" --json state,statusCheckRollup,baseRefName"*)
    n=$(( $(cat "$GH_DIR/n" 2>/dev/null || echo 0) + 1 )); echo "$n" > "$GH_DIR/n"
    [ -f "$GH_DIR/$n.json" ] || n=$(ls "$GH_DIR" | grep -c '^[0-9]*\\.json$')
    cat "$GH_DIR/$n.json"
    [ ! -f "$GH_DIR/apagar" ] || rm -f "$0"
    exit "$(cat "$GH_DIR/rc" 2>/dev/null || echo 0)" ;;
  *) exit 99 ;;
esac
cat "$GH_DIR/$f.json"
exit "$(cat "$GH_DIR/$f.rc" 2>/dev/null || echo 0)"
"""
LEITURA_DO_PR = "pr view 123 --json state,statusCheckRollup,baseRefName,mergeable"
REGRAS = "api --paginate repos/{owner}/{repo}/rules/branches/develop?per_page=100"
PROTECAO = "api repos/{owner}/{repo}/branches/develop/protection/required_status_checks"
NAO_PROTEGIDA = {"message": "Branch not protected", "status": "404"}
ERRO_DAS_REGRAS = "fim=erro: regras de develop não lidas; exigidos não conferidos\n"
VERDE_COM_DUVIDA = "fim=verde; a proteção de develop não foi lida: pode faltar um exigido\n"
ERRO_DA_COPIA = ("fim=erro: git sem resposta ou manifesto do plugin ilegível; "
                 "não dá para saber se esta cópia é o Forge\n")


def ruleset(*contextos):
    """O corpo do `gh api rules/branches/<base>` com os contextos exigidos e uma regra de outro tipo."""
    return [{"type": "required_status_checks", "parameters": {"required_status_checks": [{"context": c} for c in contextos]}},
            {"type": "deletion"}]


def run(nome, status="COMPLETED", conclusao="SUCCESS"):
    return {"__typename": "CheckRun", "name": nome, "status": status, "conclusion": conclusao}


def pr(*checks, estado="OPEN", exigidos=True, mergeable="MERGEABLE"):
    """O PR com os checks; por padrão, mesclável e com os agregadores exigidos (bateria e catraca) já verdes."""
    return {"state": estado, "baseRefName": "develop", "mergeable": mergeable,
            "statusCheckRollup": list(checks) + ([run("bateria"), run("catraca")] if exigidos else [])}


def carregar_ferramenta():
    carregador = importlib.machinery.SourceFileLoader("forge_vigiar_ci", str(FERRAMENTA))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
    carregador.exec_module(modulo)
    return modulo


def agregadores_dos_workflows():
    """({exigido: sufixo do job em espera}, status pendente do espera.yml): o job que o ci.yml e o catraca.yml nomeiam pelo
    `espera=` e o contexto que o espera.yml grava, os dois no rollup real de um PR esperando o parecer ou o rótulo."""
    pasta = RAIZ / ".github" / "workflows"
    ler = lambda f: (pasta / f).read_text(encoding="utf-8")  # noqa: E731
    sufixos = {"bateria": re.findall(r'echo "espera=( \([^"]*\))"', ler("ci.yml")),
               "catraca": re.findall(r'echo "espera=( \([^"]*\))"', ler("catraca.yml"))}
    assert all(len(v) == 1 for v in sufixos.values()), sufixos
    sinais = re.findall(r'export CONTEXTO="([^"]+)"', ler("espera.yml"))
    assert sinais == ["bateria (espera parecer)", "catraca (espera rótulo)"], sinais
    return {e: v[0] for e, v in sufixos.items()}, sinais


class ComGhFalso(unittest.TestCase):
    """O `gh` falso, as respostas dele e a chamada da ferramenta, comuns às duas classes."""

    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        falsos = Path(t.name) / "falsos"
        falsos.mkdir()
        (falsos / "gh").write_text(GH_FALSO, encoding="utf-8")
        (falsos / "gh").chmod(0o755)
        self.resp = Path(t.name) / "resp"
        self.resp.mkdir()
        self.env = sem_manutencao({"PATH": f"{falsos}:/usr/bin:/bin", "HOME": t.name, "LANG": "C.UTF-8",
                                   "GH_DIR": str(self.resp), "GIT_CEILING_DIRECTORIES": t.name})
        self.tmp = Path(t.name)
        self.cwd = self.tmp / "fora"  # fora de repositório: sem batimento, como antes do PR-3
        self.cwd.mkdir()
        self.regras(ruleset("bateria", "catraca"))  # o ruleset da develop do Forge exige os dois agregadores

    def regras(self, corpo_do_ruleset, rc_do_ruleset=0, protecao=NAO_PROTEGIDA, rc_da_protecao=1):
        """As respostas do gh falso ao ruleset e à proteção clássica (texto cru se `str`; uma página por item se `tuple`)."""
        for nome, corpo, rc in (("regras", corpo_do_ruleset, rc_do_ruleset), ("protecao", protecao, rc_da_protecao)):
            texto = corpo if isinstance(corpo, str) else "\n".join(map(json.dumps, corpo if isinstance(corpo, tuple) else [corpo]))
            (self.resp / f"{nome}.json").write_text(texto, encoding="utf-8")
            (self.resp / f"{nome}.rc").write_text(str(rc), encoding="utf-8")

    def respostas(self, *prs):
        for i, p in enumerate(prs, 1):
            (self.resp / f"{i}.json").write_text(json.dumps(p), encoding="utf-8")

    def vigiar(self, alvo="123", *extra, timeout=60):
        return subprocess.run([sys.executable, "-I", str(FERRAMENTA), alvo, "--intervalo", "0", *extra], env=self.env,
                              cwd=self.cwd, capture_output=True, text=True, timeout=timeout)

    def chamadas(self):
        return (self.resp / "log").read_text(encoding="utf-8").splitlines()

    def leituras_do_pr(self):
        return [c for c in self.chamadas() if c.startswith("pr view ")]


class VigiarCi(ComGhFalso):

    def test_pendente_e_depois_verde_sai_com_0(self):
        pendente = pr(run("testes", "IN_PROGRESS", ""), run("catraca"))
        self.respostas(pendente, pendente, pr(run("testes"), run("catraca")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(self.chamadas(), [LEITURA_DO_PR, REGRAS, PROTECAO, LEITURA_DO_PR, LEITURA_DO_PR])  # regras lidas 1 vez

    def test_um_vermelho_sai_com_1_e_o_nome(self):
        self.respostas(pr(run("testes", conclusao="FAILURE"), run("catraca"), {"context": "lint", "state": "ERROR"}))
        r = self.vigiar("melhoria/x")
        self.assertEqual((r.returncode, r.stdout), (1, "fim=vermelho: lint, testes\n"), r.stderr)

    def test_a_espera_nao_falha_por_tempo(self):
        pendente = pr(run("testes", "QUEUED", ""))
        self.respostas(*[pendente] * 40, pr(run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 41)

    def test_agregadores_do_vigia_sao_os_dos_workflows(self):
        ferramenta = carregar_ferramenta()
        sufixos, sinais = agregadores_dos_workflows()
        self.assertEqual((ferramenta.ESPERA, sorted(ferramenta.SINAIS)), (sufixos, sorted(sinais)))

    def test_nome_de_espera_ambiguo_ou_ilegivel_nao_vale(self):
        """O `espera=` duplicado no workflow não vale (o exigido fica ausente); sem os workflows o vigia sai `fim=erro`, rc 2."""
        ferramenta = carregar_ferramenta()
        with tempfile.TemporaryDirectory() as pasta:
            workflows = Path(pasta)
            (workflows / "ci.yml").write_text('echo "espera= (a)"\necho "espera= (b)"\n', encoding="utf-8")
            (workflows / "catraca.yml").write_text('echo "espera= (c)"\n', encoding="utf-8")
            (workflows / "espera.yml").write_text('export CONTEXTO="bateria (x)"\n', encoding="utf-8")
            ferramenta.WORKFLOWS = workflows
            self.assertEqual(ferramenta.nomes_de_espera(), ({"catraca": " (c)"}, {"bateria (x)"}))
            ferramenta.WORKFLOWS = workflows / "nada"
            self.assertEqual(ferramenta.nomes_de_espera(), ({}, set()))
        ferramenta.ESPERA = {}
        self.assertEqual(ferramenta.veredito(pr(run("testes")), {"bateria"}),
                         ("fim=erro: nomes de espera não lidos de .github/workflows", 2))

    def rollup_real_em_espera(self, *extra):
        """O rollup do PR com os nomes reais dos jobs do ci.yml e do catraca.yml, sem parecer nem rótulo."""
        nomes = ["cancela runs obsoletos do PR", "bateria (passos)", "bateria (pareceres)", "bateria (python 3.14)",
                 "suíte (python 3.12, parte 1/10)", "catraca (conferência)"]
        sufixos, sinais = agregadores_dos_workflows()
        nomes += [base + sufixo for base, sufixo in sufixos.items()]
        pendentes = [{"__typename": "StatusContext", "context": c, "state": "PENDING"} for c in sinais]
        return pr(*[run(n) for n in nomes], *pendentes, *extra, exigidos=False)

    def test_agregador_em_espera_de_parecer_nao_segura_a_espera(self):
        """V1 e A1: o rollup real (job de espera verde e status pendente, sem o parecer) chega a `fim=espera`; nunca é verde (`fim=espera`, rc 3); o exigido presente e pendente, que
        chegou depois do parecer, segura a espera até concluir."""
        self.respostas(self.rollup_real_em_espera())
        r = self.vigiar(timeout=15)
        self.assertEqual((r.returncode, r.stdout), (3, "fim=espera: bateria (suíte verde, falta parecer), "
                                                  "catraca (conferência verde, falta rótulo)\n"),
                         r.stderr)
        rodando = self.rollup_real_em_espera(run("bateria", "IN_PROGRESS", ""), run("catraca", "QUEUED", ""))
        self.respostas(rodando, self.rollup_real_em_espera(run("bateria"), run("catraca")))
        (self.resp / "n").unlink()
        r = self.vigiar(timeout=15)
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 3)

    def test_espera_de_parecer_sem_o_exigido_sai_espera_rc3(self):
        """Critério de parada (espera-cobre): o job em espera em success e sem o `bateria` exigido nunca é verde, é `fim=espera`
        (rc 3), mesmo sem o status pendente (S3)."""
        nomes = ["bateria (passos)", "bateria (pareceres)", "bateria (python 3.14)",
                 "bateria (suíte verde, falta parecer)", "catraca"]
        self.respostas(pr(*[run(n) for n in nomes], exigidos=False))
        r = self.vigiar(timeout=15)
        self.assertEqual((r.returncode, r.stdout), (3, "fim=espera: bateria (suíte verde, falta parecer)\n"), r.stderr)

    def test_nome_de_espera_pendente_nao_segura_a_espera(self):
        """A2 (S2, S4): o status pendente do espera.yml não segura o vigia (`fim=espera`, rc 3, nunca verde); outro check
        pendente segura."""
        amarela = {"context": "bateria (espera parecer)", "state": "PENDING"}
        espera = run("bateria (suíte verde, falta parecer)")
        self.respostas(pr(amarela, espera, run("testes", "IN_PROGRESS", ""), run("catraca"), exigidos=False),
                       pr(amarela, espera, run("testes"), run("catraca"), exigidos=False))
        r = self.vigiar(timeout=15)
        self.assertEqual((r.returncode, r.stdout), (3, "fim=espera: bateria (suíte verde, falta parecer)\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 2)

    def test_nome_de_espera_em_andamento_dele_mesmo_ja_e_fim_espera(self):
        """v049 E1.2182 (M19): o job de espera ainda em andamento, sozinho como pendente, não segura o vigia: a 1.ª leitura já
        dá `fim=espera` (rc 3); se a guarda sumisse, ele leria de novo, como a um check pendente qualquer."""
        em_andamento = run("bateria (suíte verde, falta parecer)", "IN_PROGRESS", "")
        self.respostas(pr(em_andamento, run("catraca"), exigidos=False), pr(run("bateria"), run("catraca")))
        r = self.vigiar(timeout=15)
        self.assertEqual((r.returncode, r.stdout), (3, "fim=espera: bateria (suíte verde, falta parecer)\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 1)

    def test_nome_de_espera_fixo_no_job_nao_e_verde(self):
        """A2: o job exigido renomeado no `ci.yml` do head para o nome de espera, fixo, nunca dá verde, nem com o ruleset que
        exige a matriz e todo o resto em success."""
        self.regras(ruleset("bateria", "bateria (python 3.14)", "catraca"))
        fixo = pr(run("bateria (suíte verde, falta parecer)"), run("bateria (python 3.14)"), run("catraca"), exigidos=False)
        self.respostas(fixo)
        r = self.vigiar(timeout=15)
        self.assertEqual((r.returncode, r.stdout), (3, "fim=espera: bateria (suíte verde, falta parecer)\n"), r.stderr)

    def test_exigido_do_ruleset_ausente_segura_a_espera(self):
        """A1: o job exigido pelo ruleset, sem nome de espera, removido do `ci.yml` do head: o vigia segue esperando."""
        self.regras(ruleset("bateria", "catraca", "lint"))
        sem_lint = pr(run("testes"))
        self.respostas(sem_lint, sem_lint, pr(run("testes"), run("lint")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 3)

    def test_sufixo_de_matriz_nao_cobre_o_exigido(self):
        """A6: `bateria (python 3.14)` e `bateria (passos)` presentes não cobrem o `bateria` ausente (igualdade exata)."""
        so_matriz = pr(run("bateria (python 3.14)"), run("bateria (passos)"), run("catraca"), exigidos=False)
        self.respostas(so_matriz, pr(run("bateria (python 3.14)"), run("bateria (passos)")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 2)

    def test_exigido_em_skipped_ou_neutral_e_vermelho(self):
        """A3 (critério pulado-verde): o exigido só conta em SUCCESS; o pulado ou neutro sai vermelho, com a conclusão."""
        for conclusao in ("SKIPPED", "NEUTRAL"):
            with self.subTest(conclusao=conclusao):
                (self.resp / "n").unlink(missing_ok=True)
                self.respostas(pr(run("bateria", conclusao=conclusao), run("catraca"), run("testes"), exigidos=False))
                r = self.vigiar(timeout=15)
                self.assertEqual((r.returncode, r.stdout), (1, f"fim=vermelho: bateria ({conclusao})\n"), r.stderr)
        (self.resp / "n").unlink()
        self.respostas(pr(run("testes", conclusao="SKIPPED")))  # o pulado que não é exigido segue valendo
        self.assertEqual(self.vigiar(timeout=15).stdout, "fim=verde\n")

    def test_regras_sem_rede_sai_erro_2(self):
        """A4 (critério regras-sem-rede): o ruleset ou a proteção sem resposta (o gh sai com erro e saída vazia) dão fim=erro,
        rc 2, sem esperar pelo PR."""
        for qual in ("regras", "protecao"):
            with self.subTest(qual=qual):
                (self.resp / "n").unlink(missing_ok=True)
                self.regras(ruleset("bateria", "catraca"))
                (self.resp / f"{qual}.json").write_text("", encoding="utf-8")
                (self.resp / f"{qual}.rc").write_text("1", encoding="utf-8")
                self.respostas(pr())
                r = self.vigiar(timeout=15)
                self.assertEqual((r.returncode, r.stdout), (2, ERRO_DAS_REGRAS), r.stderr)
        (self.resp / "n").unlink()
        (self.resp / "log").unlink()
        self.regras(ruleset("bateria", "catraca"))
        (self.resp / "apagar").touch()  # o gh some depois da leitura do PR: o OSError da leitura das regras é não lido
        so_gh = self.tmp / "so-gh"  # PATH sem outro gh (o da máquina responderia no lugar do falso apagado)
        so_gh.mkdir()
        (so_gh / "gh").symlink_to(self.tmp / "falsos" / "gh")
        for util in ("cat", "ls", "grep", "rm"):
            (so_gh / util).symlink_to(next(Path(d, util) for d in ("/usr/bin", "/bin") if Path(d, util).exists()))
        self.env["PATH"] = str(so_gh)
        self.respostas(pr())
        r = self.vigiar(timeout=15)
        self.assertEqual((r.returncode, r.stdout), (2, ERRO_DAS_REGRAS), r.stderr)
        self.assertEqual((self.chamadas(), (so_gh / "gh").is_symlink()), ([LEITURA_DO_PR], False))

    def test_regras_404_ou_fora_da_forma_sai_erro_2(self):
        """A4: só a lista JSON de regras na forma e a proteção com `contexts` (ou o `Branch not protected`) contam como lidas."""
        nao_encontrado = {"message": "Not Found", "status": "404"}
        casos = {
            "ruleset 404": (nao_encontrado, 1, NAO_PROTEGIDA, 1),
            "ruleset objeto com rc 0": ({"message": "x"}, 0, NAO_PROTEGIDA, 1),
            "ruleset ilegível": ("nao e json", 0, NAO_PROTEGIDA, 1),
            "ruleset com lista e rc 1": ([], 1, NAO_PROTEGIDA, 1),
            "regra que não é objeto": (["x"], 0, NAO_PROTEGIDA, 1),
            "regra sem tipo": ([{"parameters": {}}], 0, NAO_PROTEGIDA, 1),
            "checks exigidos sem parâmetros": ([{"type": "required_status_checks"}], 0, NAO_PROTEGIDA, 1),
            "contexto que não é texto": ([{"type": "required_status_checks",
                                           "parameters": {"required_status_checks": [{"context": 1}]}}], 0, NAO_PROTEGIDA, 1),
            "proteção 500": ([], 0, {"message": "Server Error", "status": "500"}, 1),
            "proteção ilegível": ([], 0, "nao e json", 1),
            "proteção com contexts que não é lista": ([], 0, {"contexts": "bateria"}, 0),
            "proteção com contexto que não é texto": ([], 0, {"contexts": [1]}, 0),
        }
        for caso, (regras, rc_regras, protecao, rc_protecao) in casos.items():
            with self.subTest(caso=caso):
                (self.resp / "n").unlink(missing_ok=True)
                self.regras(regras, rc_regras, protecao, rc_protecao)
                self.respostas(pr())
                r = self.vigiar(timeout=15)
                self.assertEqual((r.returncode, r.stdout), (2, ERRO_DAS_REGRAS), r.stderr)

    def test_exigido_so_na_2a_pagina_do_ruleset_segura_a_espera(self):
        """E1.3122: o contexto exigido que só vem na 2ª página do ruleset (com uma página vazia no meio) entra nos exigidos."""
        self.regras((ruleset("bateria", "catraca"), [], ruleset("lint")))
        sem_lint = pr(run("testes"))
        self.respostas(sem_lint, sem_lint, pr(run("testes"), run("lint")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 3)

    def test_pagina_do_ruleset_quebrada_ou_fora_da_forma_sai_erro_2(self):
        """E1.3122 (ataques): o fluxo de páginas vazio, quebrado no meio ou com uma página que não é lista não é lido."""
        lista = json.dumps(ruleset("bateria", "catraca"))
        casos = {"vazio": "", "só espaços": " \n", "quebrado no meio": lista + "\n[{", "lixo depois": lista + " x",
                 "página que não é lista": lista + '\n{"message": "x"}', "página objeto vazio": lista + "\n{}",
                 "só um objeto": '{"message": "x"}'}
        for caso, texto in casos.items():
            with self.subTest(caso=caso):
                (self.resp / "n").unlink(missing_ok=True)
                self.regras(texto)
                self.respostas(pr())
                r = self.vigiar(timeout=15)
                self.assertEqual((r.returncode, r.stdout), (2, ERRO_DAS_REGRAS), r.stderr)

    def test_destino_fora_da_forma_sai_erro_2_sem_ler_as_regras(self):
        for destino in (None, "x;rm", "a" * 201):
            with self.subTest(destino=destino):
                (self.resp / "n").unlink(missing_ok=True)
                (self.resp / "log").unlink(missing_ok=True)
                self.respostas({**pr(), "baseRefName": destino})
                r = self.vigiar(timeout=15)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertTrue(r.stdout.startswith("fim=erro: regras de "), r.stdout)
                self.assertEqual(self.chamadas(), [LEITURA_DO_PR])

    def test_protecao_sem_permissao_avisa_e_segue(self):
        """D-a (Histórico 22:50): a proteção clássica que o token não lê (403, ou 404 que não é `Branch not protected`) só avisa
        em stderr e na linha do verde; valem o ruleset e o --exige."""
        for corpo in ({"message": "Must have admin rights to Repository.", "status": "403"}, {"message": "Not Found", "status": "404"}):
            with self.subTest(corpo=corpo):
                (self.resp / "n").unlink(missing_ok=True)
                self.regras(ruleset("bateria", "catraca"), protecao=corpo)
                self.respostas(pr(run("testes")))
                r = self.vigiar(timeout=15)
                self.assertEqual((r.returncode, r.stdout), (0, VERDE_COM_DUVIDA), r.stderr)
                self.assertIn(f"aviso: proteção clássica de develop não lida ({corpo['message']})", r.stderr)
        (self.resp / "n").unlink()
        self.regras(ruleset("bateria", "catraca"))
        self.respostas(pr(run("testes")))
        self.assertEqual(self.vigiar(timeout=15).stderr, "")  # o `Branch not protected` é lido: sem aviso

    def test_sem_exigidos_rollup_vazio_segue_esperando(self):
        """Sem regra nem --exige, o rollup vazio ainda é pendente: nenhum check concluído não é verde."""
        self.regras([])
        self.respostas(pr(exigidos=False), pr(run("testes"), exigidos=False))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 2)

    def test_agregador_sem_espera_e_pendente_segura_a_espera(self):
        reais = self.rollup_real_em_espera()["statusCheckRollup"]
        sem_espera = [c for c in reais if "falta" not in c.get("name", "") and "(espera" not in c.get("context", "")]
        rodando = pr(*sem_espera, run("bateria", "IN_PROGRESS", ""), run("catraca"), exigidos=False)
        self.respostas(rodando, rodando, pr(*sem_espera, run("bateria"), run("catraca"), exigidos=False))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 3)

    # Sonda S1 do review (2c041c9): gh falso com {"state":"OPEN","statusCheckRollup":[]}; python3 -I bin/forge-vigiar-ci 123 --intervalo 0
    # Sonda S1 da segurança (2c041c9): gh falso que imprime {"state":"OPEN","statusCheckRollup":[]} e depois {"state":"OPEN"}; python3 -I bin/forge-vigiar-ci 123 --intervalo 0
    def test_rollup_vazio_ou_ausente_segue_esperando(self):
        self.respostas({"state": "OPEN", "baseRefName": "develop", "statusCheckRollup": []}, {"state": "OPEN"},
                       pr(run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 3)

    # VIGIAR-CI-PISO-E-ESPERA (v052 E900.143): o PR aberto sem check nenhum não prende o vigia para sempre.
    def test_lista_de_checks_vazia_ate_o_teto_sai_erro_2(self):
        """A lista vazia, ausente ou sem nenhum item que seja check sai `fim=erro` e 2 na 20.ª leitura seguida, nunca verde."""
        vazia = pr(exigidos=False)
        casos = {"vazia": vazia, "ausente": {k: v for k, v in vazia.items() if k != "statusCheckRollup"},
                 "sem item que seja check": {**vazia, "statusCheckRollup": ["lixo"]}}
        for caso, resposta in casos.items():
            with self.subTest(caso=caso):
                (self.resp / "n").unlink(missing_ok=True)
                (self.resp / "log").unlink(missing_ok=True)
                self.respostas(*[resposta] * 20, pr(run("testes")))  # a 21.ª, verde, não chega a ser lida
                r = self.vigiar()
                self.assertEqual((r.returncode, r.stdout), (2, "fim=erro: nenhum check depois de 20 leituras\n"), r.stderr)
                self.assertEqual(len(self.leituras_do_pr()), 20)

    def test_check_antes_do_teto_segue_ate_o_verde(self):
        """Dezenove leituras vazias ainda esperam: o check que nasce na 20.ª vale."""
        self.respostas(*[pr(exigidos=False)] * 19, pr(run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 20)

    def test_um_check_qualquer_zera_a_conta_das_vazias(self):
        """A conta é de leituras seguidas: um check pendente ou só um não exigido no meio a recomeça."""
        vazias = [pr(exigidos=False)] * 19
        for caso, check in {"pendente": run("testes", "QUEUED", ""), "não exigido": run("testes")}.items():
            with self.subTest(caso=caso):
                (self.resp / "n").unlink(missing_ok=True)
                (self.resp / "log").unlink(missing_ok=True)
                self.respostas(*vazias, pr(check, exigidos=False), *vazias, pr(run("testes")))
                r = self.vigiar()
                self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
                self.assertEqual(len(self.leituras_do_pr()), 40)

    # VIGIAR-CI-PISO-E-ESPERA (v052 E900.180): o status que o espera.yml grava não é check do CI.
    def test_so_o_sinal_de_espera_ate_o_teto_sai_erro_2(self):
        """O rollup só com os status do espera.yml conta como sem check, e o sinal no meio das vazias não zera a conta."""
        sinais = [{"__typename": "StatusContext", "context": s, "state": "PENDING"} for s in agregadores_dos_workflows()[1]]
        vazia = pr(exigidos=False)
        casos = {"parecer": [pr(sinais[0], exigidos=False)] * 20, "rótulo": [pr(sinais[1], exigidos=False)] * 20,
                 "os dois": [pr(*sinais, exigidos=False)] * 20,
                 "sinal entre vazias": [vazia] * 10 + [pr(*sinais, exigidos=False)] + [vazia] * 9}
        for caso, leituras in casos.items():
            with self.subTest(caso=caso):
                (self.resp / "n").unlink(missing_ok=True)
                (self.resp / "log").unlink(missing_ok=True)
                self.respostas(*leituras, pr(run("testes")))  # a 21.ª, verde, não chega a ser lida
                r = self.vigiar()
                self.assertEqual((r.returncode, r.stdout), (2, "fim=erro: nenhum check depois de 20 leituras\n"), r.stderr)
                self.assertEqual(len(self.leituras_do_pr()), 20)

    def test_sinal_de_espera_com_check_pendente_segue_sem_teto(self):
        """O CI que nasceu, com o sinal ao lado, segue esperado além do teto."""
        sinal = {"__typename": "StatusContext", "context": agregadores_dos_workflows()[1][0], "state": "PENDING"}
        self.respostas(*[pr(sinal, run("testes", "IN_PROGRESS", ""), exigidos=False)] * 25, pr(sinal, run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 26)

    # VIGIAR-CI-PISO-E-ESPERA (v052 E900.249): sem exigido, o status de espera sozinho não é verde.
    def test_so_o_sinal_sem_exigido_nunca_e_verde(self):
        """Sem regra no destino, o rollup só com os status do espera.yml, pendentes ou em success, é lido como o vazio até o
        teto: `fim=erro` e 2."""
        self.regras([])
        nomes = agregadores_dos_workflows()[1]
        for caso, contextos in {"parecer": nomes[:1], "rótulo": nomes[1:], "os dois": nomes}.items():
            for estado in ("PENDING", "SUCCESS"):
                with self.subTest(caso=caso, estado=estado):
                    (self.resp / "n").unlink(missing_ok=True)
                    (self.resp / "log").unlink(missing_ok=True)
                    self.respostas(pr(*[{"context": c, "state": estado} for c in contextos], exigidos=False))
                    r = self.vigiar()
                    self.assertEqual((r.returncode, r.stdout), (2, "fim=erro: nenhum check depois de 20 leituras\n"), r.stderr)
                    self.assertEqual(len(self.leituras_do_pr()), 20)

    def test_sinal_sem_exigido_com_check_verde_ao_lado_e_verde(self):
        """Um check do CI ao lado do sinal, check run ou status de outro nome, dá o verde na 1.ª leitura, sem exigido."""
        self.regras([])
        sinal = {"context": agregadores_dos_workflows()[1][0], "state": "PENDING"}
        for caso, check in {"check run": run("testes"), "status": {"context": "lint", "state": "SUCCESS"}}.items():
            with self.subTest(caso=caso):
                (self.resp / "n").unlink(missing_ok=True)
                (self.resp / "log").unlink(missing_ok=True)
                self.respostas(pr(sinal, check, exigidos=False))
                r = self.vigiar()
                self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
                self.assertEqual(len(self.leituras_do_pr()), 1)

    def test_exigido_ausente_com_outro_check_nao_usa_o_teto_da_vazia(self):
        """O teto da lista vazia não vale para a parcial, que tem o dela (test_lista_parcial_...)."""
        self.respostas(*[pr(run("testes"), exigidos=False)] * 25, pr(run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 26)

    def test_conflito_ou_pr_fechado_depois_de_vazias_sai_como_antes(self):
        """Na 20.ª leitura, o conflito e o PR fora de OPEN seguem valendo no lugar do teto, também com a lista vazia."""
        casos = {"fim=conflito": (1, {"mergeable": "CONFLICTING"}), "fim=CLOSED": (1, {"estado": "CLOSED"}),
                 "fim=MERGED": (0, {"estado": "MERGED"})}
        for fim, (rc, forma) in casos.items():
            with self.subTest(fim=fim):
                (self.resp / "n").unlink(missing_ok=True)
                self.respostas(*[pr(exigidos=False)] * 19, pr(exigidos=False, **forma))
                r = self.vigiar()
                self.assertEqual((r.returncode, r.stdout), (rc, fim + "\n"), r.stderr)

    # Sonda S2 do review (2c041c9): gh falso com rollup só de "cancela runs obsoletos do PR" COMPLETED/SUCCESS (o 1.º check a registrar no PR #991)
    def test_rollup_sem_os_exigidos_segue_esperando(self):
        so_obsoletas = pr(run("cancela runs obsoletos do PR"), exigidos=False)
        self.respostas(so_obsoletas, pr(run("cancela runs obsoletos do PR"), run("bateria"), exigidos=False),
                       pr(run("cancela runs obsoletos do PR")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 3)

    def test_exige_soma_aos_do_ruleset(self):
        """V1: o --exige soma aos exigidos do ruleset e da proteção clássica, não os troca."""
        self.regras(ruleset("bateria"), protecao={"contexts": ["lint"]}, rc_da_protecao=0)
        self.respostas(pr(run("suíte"), run("ci"), run("lint"), exigidos=False),
                       pr(run("suíte"), run("bateria"), run("lint"), exigidos=False),
                       pr(run("suíte"), run("bateria"), run("ci"), exigidos=False),
                       pr(run("suíte"), run("bateria"), run("ci"), run("lint"), exigidos=False))
        r = self.vigiar("123", "--exige", "ci")
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 4)

    def test_stale_e_reprovado(self):
        self.respostas(pr(run("testes", conclusao="STALE")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (1, "fim=vermelho: testes\n"), r.stderr)

    def test_estado_desconhecido_sai_com_erro_2(self):
        for resposta in ({}, {"state": "DRAFT\nfim=verde", "statusCheckRollup": []}):
            with self.subTest(resposta=resposta):
                (self.resp / "n").unlink(missing_ok=True)
                self.respostas(resposta)
                r = self.vigiar()
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertTrue(r.stdout.startswith("fim=erro: estado desconhecido"), r.stdout)
                self.assertEqual(len(r.stdout.splitlines()), 1, r.stdout)

    def test_nome_de_check_com_controle_sai_escapado(self):
        self.respostas(pr(run("x\nfim=verde", conclusao="FAILURE"), run("y\x1b[0m", conclusao="FAILURE")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (1, "fim=vermelho: x\\u000afim=verde, y\\u001b[0m\n"), r.stderr)

    def test_pr_fora_de_open_encerra(self):
        for estado, rc in (("MERGED", 0), ("CLOSED", 1)):
            with self.subTest(estado=estado):
                (self.resp / "n").unlink(missing_ok=True)
                (self.resp / "log").unlink(missing_ok=True)
                self.respostas(pr(run("testes", "IN_PROGRESS", ""), estado=estado), pr(run("testes")))
                r = self.vigiar()
                self.assertEqual((r.returncode, r.stdout), (rc, f"fim={estado}\n"), r.stderr)
                self.assertEqual(self.chamadas(), [LEITURA_DO_PR])  # PR fora de OPEN: as regras nem são lidas

    def test_gh_que_falha_ou_resposta_ilegivel_sai_com_2(self):
        self.respostas(pr(run("testes")))  # o gh que falha com JSON legível na saída ainda é erro
        (self.resp / "rc").write_text("1", encoding="utf-8")
        self.assertEqual(self.vigiar().returncode, 2)
        (self.resp / "rc").unlink()
        for ilegivel in ("nao e json", "[1]"):
            with self.subTest(ilegivel=ilegivel):
                (self.resp / "n").unlink(missing_ok=True)
                (self.resp / "1.json").write_text(ilegivel, encoding="utf-8")
                r = self.vigiar()
                self.assertEqual((r.returncode, r.stdout), (2, "fim=erro: o gh não leu o PR 123\n"), r.stderr)

    def test_sem_gh_no_path_sai_com_2(self):
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "123"], env={**self.env, "PATH": "/nao-existe"},
                           capture_output=True, text=True, timeout=60)
        self.assertEqual((r.returncode, r.stdout), (2, "fim=erro: o gh não leu o PR 123\n"), r.stderr)

    def test_item_do_rollup_que_nao_e_objeto_fica_de_fora(self):
        self.respostas(pr("lixo", run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)

    def test_alvo_invalido_nao_chama_o_gh(self):
        r = self.vigiar("x;rm")
        self.assertEqual(r.returncode, 2)
        self.assertFalse((self.resp / "log").exists())

    # VIGIAR-CI-PISO-E-ESPERA (v052 E900.108): no clone do Forge, o piso dos três contextos soma aos exigidos lidos.
    def repositorio(self, manifesto="forge", versao=False, git=True):
        """Uma cópia com o manifesto de nome `manifesto` (None: sem ele), marcada como projeto com `versao`; roda dali. As regras
        do destino vêm vazias."""
        self.regras([])
        self.cwd = Path(tempfile.mkdtemp(dir=self.tmp))
        if git:
            subprocess.run(["git", "init", "-q", str(self.cwd)], env=self.env, check=True, timeout=60)
        if manifesto is not None:
            (self.cwd / ".claude-plugin").mkdir()
            (self.cwd / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": manifesto}), encoding="utf-8")
        if versao:
            (self.cwd / ".forge").mkdir()
            (self.cwd / ".forge" / "versao").write_text("1.0.0\n", encoding="utf-8")

    def test_piso_do_forge_com_o_ruleset_vazio_segura_o_verde(self):
        """No clone do Forge (também de uma subpasta), sem regra no destino, falta um dos três: espera; com os três, sai verde."""
        self.repositorio()
        self.cwd = self.cwd / "bin"
        self.cwd.mkdir()
        piso = ["bateria", "bateria (python 3.14)", "catraca"]
        completo = pr(run("testes"), *map(run, piso), exigidos=False)
        for falta in piso:
            with self.subTest(falta=falta):
                (self.resp / "n").unlink(missing_ok=True)
                (self.resp / "log").unlink(missing_ok=True)
                self.respostas(pr(run("testes"), *[run(n) for n in piso if n != falta], exigidos=False), completo)
                r = self.vigiar(timeout=30)
                self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
                self.assertEqual(len(self.leituras_do_pr()), 2)

    def test_piso_do_forge_com_os_tres_verdes_sai_na_1a_leitura(self):
        self.repositorio()
        self.respostas(pr(run("testes"), run("bateria (python 3.14)")))
        r = self.vigiar(timeout=30)
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 1)

    def test_piso_so_vale_no_clone_do_forge(self):
        """Projeto (com o manifesto do Forge ou não), outro plugin e pasta fora de repositório: sem regra no destino, o verde sem
        os três segue saindo na 1.ª leitura."""
        casos = {"projeto com o manifesto do Forge": {"versao": True}, "projeto": {"manifesto": None, "versao": True},
                 "repositório sem manifesto": {"manifesto": None}, "outro plugin": {"manifesto": "outro"},
                 "fora de repositório": {"git": False}}
        casos[".claude-plugin que é arquivo"] = {"manifesto": None}
        for caso, forma in casos.items():
            with self.subTest(caso=caso):
                (self.resp / "n").unlink(missing_ok=True)
                (self.resp / "log").unlink(missing_ok=True)
                self.repositorio(**forma)
                if caso == ".claude-plugin que é arquivo":
                    (self.cwd / ".claude-plugin").write_text("", encoding="utf-8")
                self.respostas(pr(run("testes"), exigidos=False), pr(run("testes"), run("bateria (python 3.14)")))
                r = self.vigiar(timeout=30)
                self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
                self.assertEqual(len(self.leituras_do_pr()), 1)

    def test_piso_do_forge_nao_segura_o_pr_que_espera_parecer(self):
        """O rollup real do PR sem parecer nem rótulo traz o `bateria (python 3.14)`: sai `fim=espera` (3) na 1.ª leitura."""
        self.repositorio()
        self.respostas(self.rollup_real_em_espera(), pr(run("bateria (python 3.14)")))
        r = self.vigiar(timeout=30)
        self.assertEqual((r.returncode, r.stdout), (3, "fim=espera: bateria (suíte verde, falta parecer), "
                                                  "catraca (conferência verde, falta rótulo)\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 1)

    def test_piso_com_o_git_sem_resposta_sai_erro_2(self):
        """Com o manifesto do Forge e sem git, não dá para saber se a cópia é o Forge: nunca verde."""
        self.repositorio()
        so_gh = self.tmp / "so-gh"
        so_gh.mkdir()
        (so_gh / "gh").symlink_to(self.tmp / "falsos" / "gh")
        for util in ("cat", "ls", "grep"):
            (so_gh / util).symlink_to(next(Path(d, util) for d in ("/usr/bin", "/bin") if Path(d, util).exists()))
        self.env["PATH"] = str(so_gh)
        self.respostas(pr(run("testes"), run("bateria (python 3.14)")))
        r = self.vigiar(timeout=30)
        self.assertEqual((r.returncode, r.stdout),
                         (2, ERRO_DA_COPIA), r.stderr)

    def test_manifesto_do_plugin_ilegivel_sai_erro_2(self):
        """Manifesto que existe e não se lê como objeto JSON: não dá para saber se a cópia é o Forge (v052 E900.297). O que não
        é arquivo comum legível diz o caminho e a causa (v052 E900.453)."""
        causas = {"pasta": "não é arquivo comum", "link em laço": "não se lê (Too many levels of symbolic links)"}
        casos = {"JSON quebrado": lambda m: m.write_text('{"name": "forge"', encoding="utf-8"),
                 "lista no lugar de objeto": lambda m: m.write_text('["forge"]', encoding="utf-8"),
                 "fora do UTF-8": lambda m: m.write_bytes(b'{"name": "\xff"}'),
                 "pasta": Path.mkdir, "link em laço": lambda m: m.symlink_to(m.name)}
        for caso, criar in casos.items():
            with self.subTest(caso=caso):
                (self.resp / "n").unlink(missing_ok=True)
                self.repositorio(manifesto=None)
                (self.cwd / ".claude-plugin").mkdir()
                criar(self.cwd / ".claude-plugin" / "plugin.json")
                self.respostas(pr(run("testes"), exigidos=False))
                r = self.vigiar(timeout=30)
                erro = ERRO_DA_COPIA if caso not in causas else (
                    f"fim=erro: manifesto do plugin {self.cwd.resolve() / '.claude-plugin' / 'plugin.json'}: {causas[caso]}; "
                    "deixe ali um arquivo comum legível, ou nada se a cópia não é um plugin, e rode o vigia de novo\n")
                self.assertEqual((r.returncode, r.stdout), (2, erro), r.stderr)

    def test_manifesto_sem_permissao_de_leitura_nao_e_piso_vazio(self):
        """A leitura negada é forjada: com root (e no contêiner) o chmod não nega nada."""
        self.repositorio()
        ferramenta = carregar_ferramenta()
        with mock.patch.object(Path, "cwd", return_value=self.cwd), \
                mock.patch.object(Path, "read_text", side_effect=PermissionError):
            self.assertIsNone(ferramenta.piso_da_copia())

    def test_piso_do_forge_e_o_do_forge_check(self):
        """Os três contextos do vigia são os de CHECKS_EXIGIDOS_DO_FORGE, do `forge-check`, sem o nome do workflow."""
        ferramenta = carregar_ferramenta()
        do_check = [c.split("/", 1)[1] for c in ferramenta.forge_check().CHECKS_EXIGIDOS_DO_FORGE]
        self.assertEqual((len(do_check), sorted(ferramenta.PISO_DO_FORGE)), (3, sorted(do_check)))


class Incerto(ComGhFalso):
    """VIGIAR-CI-PISO-E-ESPERA (v049 E1.4129): sem a lista obrigatória ou sem fim à vista, `fim=incerto` e 4, nunca verde."""

    def test_lista_parcial_ate_o_teto_sai_incerto_4_e_diz_o_que_faltou(self):
        """Tudo concluído e um exigido que não nasce: para na 40.ª leitura seguida e nomeia só o ausente sem nome de espera."""
        self.regras(ruleset("bateria", "catraca", "lint\nfim=verde"))
        espera = run("bateria (suíte verde, falta parecer)")
        sinal = {"context": "bateria (espera parecer)", "state": "PENDING"}
        for caso, checks in {"um check": [run("catraca")], "com espera e sinal": [run("catraca"), espera, sinal]}.items():
            with self.subTest(caso=caso):
                (self.resp / "n").unlink(missing_ok=True)
                (self.resp / "log").unlink(missing_ok=True)
                self.respostas(*[pr(*checks, exigidos=False)] * 40, pr(run("lint\nfim=verde")))  # a 41.ª, verde, não é lida
                r = self.vigiar()
                faltou = "lint\\u000afim=verde" if espera in checks else "bateria, lint\\u000afim=verde"
                self.assertEqual((r.returncode, r.stdout), (4, "fim=incerto: 40 leituras seguidas sem check em andamento; "
                                                          f"exigido que faltou: {faltou}\n"), r.stderr)
                self.assertEqual(len(self.leituras_do_pr()), 40)

    def test_check_em_andamento_ou_lista_vazia_zera_a_conta_da_parcial(self):
        parciais = [pr(run("testes"), exigidos=False)] * 39
        for caso, meio in {"em andamento": pr(run("testes", "QUEUED", ""), exigidos=False), "vazia": pr(exigidos=False)}.items():
            with self.subTest(caso=caso):
                (self.resp / "n").unlink(missing_ok=True)
                (self.resp / "log").unlink(missing_ok=True)
                self.respostas(*parciais, meio, *parciais, pr(run("testes")))
                r = self.vigiar()
                self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
                self.assertEqual(len(self.leituras_do_pr()), 80)

    def em_processo(self, leituras):
        """(código, saída, leituras feitas) do `main` com o PR dado a cada volta: sem subprocesso, para as 720 leituras."""
        ferramenta = carregar_ferramenta()
        saida = io.StringIO()
        with mock.patch.multiple(ferramenta, exigidos_do_destino=lambda _: {"bateria"}, piso_da_copia=frozenset,
                                 caminho_do_batimento=lambda: None), \
                mock.patch.object(ferramenta, "ler_pr", side_effect=leituras) as lido, contextlib.redirect_stdout(saida):
            codigo = ferramenta.main(["123", "--intervalo", "0"])
        return codigo, saida.getvalue(), lido.call_count

    def test_check_que_nunca_termina_sai_incerto_4_no_prazo(self):
        """O prazo é de 720 leituras (6 h no intervalo padrão) e a mensagem diz o que ficou em andamento e o que faltou."""
        preso = pr(run("testes", "IN_PROGRESS", ""), {"context": "externo", "state": "EXPECTED"},
                   {"state": "PENDING"}, exigidos=False)
        verde = pr(run("testes"))
        self.assertEqual(self.em_processo([preso] * 720 + [verde]),
                         (4, "fim=incerto: 720 leituras sem terminar; em andamento: ?, externo, testes; "
                             "exigido que faltou: bateria\n", 720))
        self.assertEqual(self.em_processo([preso] * 719 + [verde]), (0, "fim=verde\n", 720))

    def test_verde_com_mergeable_unknown_nao_conta_como_exigido_ausente(self):
        """Nada falta no verde que espera o mergeable: ele zera a conta da parcial, mas segue contando no prazo total."""
        parcial, verde = pr(run("testes"), exigidos=False), pr(run("testes"))
        sem_mergeable = pr(run("testes"), mergeable="UNKNOWN")
        self.assertEqual(self.em_processo([parcial] * 39 + [sem_mergeable] + [parcial] * 39 + [verde]), (0, "fim=verde\n", 80))
        preso = pr(run("testes", "IN_PROGRESS", ""), exigidos=False)
        self.assertEqual(self.em_processo([preso] * 719 + [sem_mergeable, verde]),
                         (4, "fim=incerto: 720 leituras sem terminar\n", 720))

    def test_exigidos_desconhecidos_nunca_dao_verde(self):
        """Ruleset vazio e proteção que o token não lê: ninguém disse quais são os obrigatórios. O vermelho e o --exige valem."""
        for corpo in ({"message": "Must have admin rights", "status": "403"}, {"message": "Not Found", "status": "404"}):
            for caso, conclusao, extra, esperado in (
                    ("verde", "SUCCESS", (), (4, "fim=incerto: exigidos de develop desconhecidos (ruleset vazio e proteção não "
                                                 "lida); diga quais com --exige\n")),
                    ("vermelho", "FAILURE", (), (1, "fim=vermelho: testes\n")),
                    ("com --exige", "SUCCESS", ("--exige", "testes"), (0, VERDE_COM_DUVIDA))):
                with self.subTest(corpo=corpo, caso=caso):
                    (self.resp / "n").unlink(missing_ok=True)
                    self.regras([], protecao=corpo)
                    self.respostas(pr(run("testes", conclusao=conclusao), exigidos=False))
                    r = self.vigiar("123", *extra, timeout=15)
                    self.assertEqual((r.returncode, r.stdout), esperado, r.stderr)


class Conflito(ComGhFalso):
    """ABRIR-PR-E-ENVIO-COM-CONFLITO-SEM-CI, corte 2 (v049 E1.1378): o GitHub não roda o CI nem mescla o PR em conflito;
    o vigia lê o `mergeable` e só dá verde com MERGEABLE."""

    def test_v1_conflito_com_rollup_vazio_sai_na_primeira_leitura(self):
        self.respostas(pr(exigidos=False, mergeable="CONFLICTING"), pr(run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (1, "fim=conflito\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 1)

    def test_v2_conflito_com_verde_antigo_nao_e_verde(self):
        self.respostas(pr(run("testes"), mergeable="CONFLICTING"))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (1, "fim=conflito\n"), r.stderr)

    def test_v3_unknown_com_rollup_vazio_espera_e_depois_verde(self):
        self.respostas(pr(exigidos=False, mergeable="UNKNOWN"), pr(run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 2)

    def test_v4_merged_com_conflito_sobrando_e_merged(self):
        self.respostas(pr(estado="MERGED", mergeable="CONFLICTING"))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=MERGED\n"), r.stderr)

    def test_v5_unknown_com_verde_antigo_rele_e_ve_o_conflito(self):
        self.respostas(pr(run("testes"), mergeable="UNKNOWN"), pr(run("testes"), mergeable="CONFLICTING"))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (1, "fim=conflito\n"), r.stderr)
        self.assertEqual(len(self.leituras_do_pr()), 2)

    def test_v5_mergeable_que_nao_chega_sai_erro_no_teto(self):
        for mergeable in ("UNKNOWN", None):  # None: o campo ausente da resposta também não dá verde
            with self.subTest(mergeable=mergeable):
                (self.resp / "n").unlink(missing_ok=True)
                (self.resp / "log").unlink(missing_ok=True)
                self.respostas(pr(run("testes"), mergeable=mergeable))
                r = self.vigiar()
                self.assertEqual((r.returncode, r.stdout),
                                 (2, f"fim=erro: mergeable {mergeable} depois de 10 leituras com o CI verde\n"), r.stderr)
                self.assertEqual(len(self.leituras_do_pr()), 10)


class Batimento(ComGhFalso):
    """PR-3 (a2): a cada volta, `vigia-ci.json` ao lado do `agentes.json`, para o hook `vigia` saber, sem rede, se o CI do
    último envio tem vigia. Falha de gravação não muda a saída nem o código."""

    def repositorio(self, pasta_de_estado=True):
        self.cwd = self.tmp / "proj"
        subprocess.run(["git", "init", "-q", str(self.cwd)], env=self.env, check=True, timeout=60)
        self.run_dir = self.cwd / ".forge" / "run"
        if pasta_de_estado:
            self.run_dir.mkdir(parents=True)

    def test_grava_o_batimento_a_cada_volta(self):
        self.repositorio()
        self.respostas(pr(run("testes", "IN_PROGRESS", "")), pr(run("testes")))
        r = self.vigiar("melhoria/x")
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        dados = json.loads((self.run_dir / "vigia-ci.json").read_text(encoding="utf-8"))
        self.assertEqual((dados["versao"], dados["alvo"]), (1, "melhoria/x"))
        self.assertIsInstance(dados["gravado_em"], int)
        self.assertEqual((self.run_dir / "vigia-ci.json").stat().st_mode & 0o777, 0o600)

    def test_sem_pasta_de_estado_nao_cria_nada(self):
        self.repositorio(pasta_de_estado=False)
        self.respostas(pr(run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertFalse((self.cwd / ".forge").exists())

    def test_fora_de_repositorio_nao_grava(self):
        (self.cwd / ".forge" / "run").mkdir(parents=True)
        self.respostas(pr(run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(list((self.cwd / ".forge" / "run").iterdir()), [])

    def test_sem_git_no_path_nao_grava(self):
        self.repositorio()
        so_gh = self.tmp / "so-gh"
        so_gh.mkdir()
        (so_gh / "gh").symlink_to(self.tmp / "falsos" / "gh")
        for util in ("cat", "ls", "grep"):
            (so_gh / util).symlink_to(next(Path(d, util) for d in ("/usr/bin", "/bin") if Path(d, util).exists()))
        self.env["PATH"] = str(so_gh)
        self.respostas(pr(run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(list(self.run_dir.iterdir()), [])

    def test_sem_diretorio_de_estado_o_caminho_e_none(self):
        self.repositorio()
        modulo = carregar_ferramenta()
        sys.path.insert(0, str(RAIZ / "bin"))
        self.addCleanup(sys.path.remove, str(RAIZ / "bin"))
        import forge_estado
        sem_estado = types.SimpleNamespace(lista_de_prs=lambda raiz: None)
        with mock.patch.object(forge_estado, "vigia", lambda: sem_estado), \
             mock.patch.object(modulo.subprocess, "run", return_value=types.SimpleNamespace(returncode=0, stdout="/x\n")):
            self.assertIsNone(modulo.caminho_do_batimento())

    def test_gravacao_que_falha_nao_muda_a_saida(self):
        self.repositorio()
        (self.run_dir / "vigia-ci.json").mkdir()  # diretório no lugar do arquivo: o replace falha
        self.respostas(pr(run("testes", conclusao="FAILURE")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (1, "fim=vermelho: testes\n"), r.stderr)
        self.assertEqual(sorted(p.name for p in self.run_dir.iterdir()), ["vigia-ci.json"])

    def test_pasta_de_estado_arquivo_sai_com_o_veredito(self):
        """S1 do review 9b63cde: `.forge/run` arquivo; o temporário nem pode existir e o unlink dele falha. Sem traceback,
        o veredito do PR sai como sem batimento e o arquivo fica como estava.
        Sonda S1: repo git com `.forge/run` arquivo regular, gh falso com state MERGED, `python3 -I bin/forge-vigiar-ci 123 --intervalo 0`"""
        self.repositorio(pasta_de_estado=False)
        (self.cwd / ".forge").mkdir()
        self.run_dir.write_text("x", encoding="utf-8")
        self.respostas(pr(estado="MERGED"))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "fim=MERGED\n", ""))
        self.assertEqual(self.run_dir.read_text(encoding="utf-8"), "x")


if __name__ == "__main__":
    unittest.main()
