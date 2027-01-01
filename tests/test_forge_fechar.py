"""E3.45 (v0474): o passo 4 do `bin/forge-fechar` soma aos pares de CHECKS_EXIGIDOS os checks que o ruleset ou a proteção da develop exigem.

Reaproveita o ambiente de `test_fechar_checks_exigidos` (o `gh` falso com a sequência de leituras dos checks). O `gh api` falso devolve a
saída já filtrada pelo `--jq` (sem rede, R-CUSTO): `api_regras` (vazio no `setUp`: a branch sem regra) e `api_protecao` no estado, uma linha por
contexto; sem o arquivo, sai com 1 e o 404 de quem não pode ler (as outras falhas: `test_fechar_exigidos_ilegiveis`).

MP6 (v0474 E3.251): o --limpar também acha e apaga os clones da branch em ~/.forge-contrib/wt (classe LimparClones).
"""
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as fechar_base  # noqa: E402  (o módulo: a classe seria coletada de novo aqui)
import test_fechar_checks_exigidos as exig  # noqa: E402

API = '''# a chamada já foi registrada no começo do gh falso; a dos check-runs do head (FECHAR-CHECKS-ANTES-DO-MERGE) segue para o falso de base
if [ "$1" = api ] && [[ "$2" != "repos/{owner}/{repo}/commits/"* && "$2" != "repos/{owner}/{repo}/actions/runs?"* && "$2" != "repos/{owner}/{repo}/pulls?"* ]]; then
  [ "$3" = --jq ] || exit 64
  case "$2" in
    "repos/{owner}/{repo}/rules/branches/develop?per_page=100") f=api_regras ;;
    "repos/{owner}/{repo}/branches/develop/protection/required_status_checks") f=api_protecao ;;
    *) exit 64 ;;
  esac
  [ -f "$ESTADO/$f" ] || { echo '{"message":"Not Found","status":"404"}'; echo "gh: Not Found (HTTP 404)" >&2; exit 1; }
  cat "$ESTADO/$f"; exit 0
fi
'''
CASO = 'case "$1 $2" in\n'
# E114.5 (A3 da segurança): o passo 6 confere também o exigido do ruleset nos check-runs do head; aqui ele vem verde
RUNS_COM_LINT = "bateria\t1\tcompleted\tsuccess\nbateria (python 3.14)\t2\tcompleted\tsuccess\ncatraca\t3\tcompleted\tsuccess\nlint\t4\tcompleted\tsuccess\n"


class FecharExigidosDoDestino(unittest.TestCase):
    E = exig.FecharChecksExigidos
    tearDown, git, fechar, chamadas, leituras, para = E.tearDown, E.git, E.fechar, E.chamadas, E.leituras, E.para
    leituras_de_checks, sem_merge = E.leituras_de_checks, E.sem_merge

    def setUp(self):
        self.E.setUp(self)
        gh = self.tmp / "gh"
        texto = gh.read_text(encoding="utf-8")
        self.assertEqual(texto.count(CASO), 1)
        gh.write_text(texto.replace(CASO, API + CASO, 1), encoding="utf-8")
        (self.estado / "api_regras").touch()

    def test_exigido_do_ruleset_ausente_para(self):
        (self.estado / "api_regras").write_text("lint\n")
        self.para(exig.OK, "lint", "ausente após 0s", "--espera", "0")

    def test_exigido_da_protecao_em_skipping_para(self):
        (self.estado / "api_protecao").write_text("lint\n")
        self.para([*exig.OK, "lint\tskipping\t0\turl"], "lint", "skipping")

    def test_exigido_do_ruleset_de_qualquer_workflow_em_pass_mescla(self):
        (self.estado / "api_regras").write_text("lint\n")
        self.leituras([*exig.OK, "lint\tpass\t1m\turl\tQualquer"])
        (self.estado / "check_runs").write_text(RUNS_COM_LINT)
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("exigidos em pass: CI/bateria CI/bateria (python 3.14) Catraca/catraca */lint)", r.stdout)
        chamadas = [c for c in self.chamadas() if c.startswith("gh api")]
        self.assertIn("gh api repos/{owner}/{repo}/rules/branches/develop?per_page=100 --jq if type != \"array\" then error(\"regras fora da forma\") "
                      "elif length > 99 then error(\"100 regras ou mais\") else .[] end | select(.type == \"required_status_checks\") | .parameters.required_status_checks[].context | "
                      "select((test(\"^$|\\\\p{Cc}\") | not) or error(\"contexto fora da forma\"))", chamadas)

    def test_ruleset_ilegivel_nao_acrescenta_e_a_protecao_vale(self):
        # E900.1625: antes seguia só com a proteção. Ler o ruleset não pede administração: sem ele, para, mesmo com a proteção lida e verde.
        (self.estado / "api_regras").unlink()
        (self.estado / "api_protecao").write_text("lint\n")
        self.leituras([*exig.OK, "lint\tpass\t1m\turl"])
        (self.estado / "check_runs").write_text(RUNS_COM_LINT)
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("parou no passo 4: não li o ruleset da develop, que diz quais checks ela exige (causa: gh: Not Found (HTTP 404))", r.stderr)
        self.assertTrue(self.sem_merge())

    def test_sem_regra_legivel_os_pares_continuam(self):  # o fallback: a proteção clássica que não se lê não tira nenhum par
        self.para(["bateria\tskipping\t0\turl", *exig.OK[1:]], "bateria", "skipping")


RM_FALSO = '#!/usr/bin/env bash\ncase "$*" in *"/.forge-contrib/wt/"*) echo "rm: negado" >&2; exit 1 ;; esac\nexec /bin/rm "$@"\n'


class LimparClones(unittest.TestCase):
    """MP6: o --limpar acha e apaga os clones da branch em ~/.forge-contrib/wt (o HOME do teste é a pasta temporária), só limpos, com tudo
    na origem e mesclados; o resto fica, com leitura no lugar de comando que apaga. Ambiente de `test_fechar.Fechar` (git e gh falsos)."""
    F = fechar_base.Fechar
    setUp, tearDown, git, fechar, resumo = F.setUp, F.tearDown, F.git, F.fechar, F.resumo

    def clone(self, nome="c1", branch="melhoria/x"):
        d = self.tmp / ".forge-contrib" / "wt" / nome
        d.parent.mkdir(parents=True, exist_ok=True)
        self.git("clone", "-q", str(self.remoto), str(d), cwd=self.tmp)
        self.git("switch", "-q", branch, cwd=d)
        return d

    def mesclado(self):
        (self.estado / "lista_extra").write_text(f"234 MERGED develop {self.git('rev-parse', 'melhoria/x')}\n")

    def limpar(self, cwd=None):
        self.mesclado()
        if cwd is None:
            return self.fechar("p1", "--ref", "melhoria/x", "--limpar")
        return subprocess.run(["bash", str(fechar_base.SCRIPT), "p1", "--ref", "melhoria/x", "--limpar"], cwd=cwd, env=self.env,
                              capture_output=True, text=True, timeout=60)

    def fica(self, d, r):
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertTrue(d.is_dir())
        self.assertTrue(self.resumo(r)[0].endswith(" clone=pendente"), r.stdout)
        self.assertIn(f"-c core.fsmonitor= -C {d} status --short --branch", r.stdout)
        self.assertNotIn("rm -rf", r.stdout)

    def test_clone_limpo_e_mesclado_e_apagado(self):
        d = self.clone()
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=ok branch=ok clone=ok"])
        self.assertFalse(d.exists())

    def test_arquivo_novo_fica(self):
        d = self.clone()
        (d / "novo").write_text("x\n")
        self.fica(d, self.limpar())

    def test_stash_fica(self):
        d = self.clone()
        (d / "b").write_text("mudado\n")
        self.git("stash", "-q", cwd=d)
        self.fica(d, self.limpar())

    def test_commit_nao_enviado_em_outra_branch_fica(self):
        d = self.clone()
        self.git("switch", "-q", "develop", cwd=d)
        self.git("commit", "-q", "--allow-empty", "-m", "local", cwd=d)
        self.git("switch", "-q", "melhoria/x", cwd=d)
        self.fica(d, self.limpar())

    def test_commit_enviado_e_nao_mesclado_fica(self):
        d = self.clone()
        self.mesclado()
        self.git("commit", "-q", "--allow-empty", "-m", "depois do merge", cwd=d)
        self.git("push", "-q", "origin", "melhoria/x", cwd=d)
        self.fica(d, self.fechar("p1", "--ref", "melhoria/x", "--limpar"))

    def test_clone_com_worktree_ligada_fica(self):  # sonda S1 da segurança: o rm levaria o repositório e o índice da ligada
        d = self.clone()
        w = self.tmp / ".forge-contrib" / "wt" / "zz-ligada"
        self.git("worktree", "add", "-q", "-b", "outra", str(w), "origin/develop", cwd=d)
        (w / "trabalho.txt").write_text("nao commitado\n")
        self.git("add", "trabalho.txt", cwd=w)
        self.fica(d, self.limpar())
        self.assertEqual(self.git("status", "--short", cwd=w).strip(), "A  trabalho.txt")

    def test_commit_so_em_tag_local_fica(self):
        d = self.clone()
        self.git("switch", "-q", "--detach", cwd=d)
        self.git("commit", "-q", "--allow-empty", "-m", "so na tag", cwd=d)
        self.git("tag", "t-local", cwd=d)
        self.git("switch", "-q", "melhoria/x", cwd=d)
        self.fica(d, self.limpar())

    def test_commit_so_em_tag_arquivo_nao_prende_o_clone(self):  # LIMPAR-CLONE-PARECER (v0481 E14.1): a tag arquivo/* é da origin (apagada lá)
        d = self.clone()
        self.git("switch", "-q", "--detach", cwd=d)
        self.git("commit", "-q", "--allow-empty", "-m", "so na tag", cwd=d)
        self.git("tag", "arquivo/t-local", cwd=d)
        self.git("switch", "-q", "melhoria/x", cwd=d)
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=ok branch=ok clone=ok"])
        self.assertFalse(d.exists())

    def test_fsmonitor_do_clone_nao_roda(self):
        d = self.clone()
        marca = self.tmp / "marca-fsmonitor"
        self.git("config", "core.fsmonitor", f"touch {marca}; false #", cwd=d)
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertFalse(marca.exists())
        self.assertFalse(d.exists())

    def test_clone_de_outra_branch_nao_e_tocado(self):  # o de outro origin fica pendente: test_fechar_limpar_clone (E166.1)
        outra = self.clone("c1", "develop")
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=ok branch=ok clone=nenhum"])
        self.assertTrue(outra.is_dir())

    def test_worktree_que_ficou_nao_e_apagada_como_clone(self):
        wt = self.tmp / ".forge-contrib" / "wt" / "w1"
        wt.parent.mkdir(parents=True)
        self.git("worktree", "add", "-q", str(wt), "melhoria/x")
        self.git("worktree", "lock", str(wt))  # o forge-copia limpar a deixa (travada)
        r = self.limpar()
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertTrue(wt.is_dir())
        self.assertTrue(self.resumo(r)[0].endswith(" clone=nenhum"), r.stdout)  # LIMPAR-CLONE-NAO-LISTADO: o campo sempre sai

    # FORGE-FECHAR-CLONE-LIMPAR (v0478 E15.1): o --limpar rodado no clone que está na branch não o trata como worktree.
    def remota(self):
        return self.git("ls-remote", "origin", "refs/heads/melhoria/x")

    def no_clone(self, d):
        return subprocess.run(["bash", str(fechar_base.SCRIPT), "p1", "--ref", "melhoria/x", "--limpar"], cwd=d, env=self.env,
                              capture_output=True, text=True, timeout=60)

    def test_o_clone_que_roda_o_fechamento_nao_se_apaga_e_diz_o_que_ficou(self):
        d = self.clone()
        r = self.limpar(cwd=d)
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertTrue(d.is_dir(), r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=pendente worktree=ok branch=pendente clone=pendente"])
        self.assertIn(f"aviso: a cópia {d.resolve()} é a principal deste repositório", r.stderr)
        self.assertIn("pendente, rode:\n# de outra cópia do Forge", r.stdout)
        self.assertIn("forge-fechar p1 --ref melhoria/x --limpar", r.stdout)
        for nao in ("worktree remove", "branch -D", "push origin --delete", "não apaguei a branch local"):
            self.assertNotIn(nao, r.stdout + r.stderr)
        self.assertNotEqual(self.remota(), "")  # o push daqui tiraria a origin/melhoria/x do clone

    def test_clone_por_caminho_com_link_ainda_e_de_wt(self):  # ~/.forge-contrib pode ser link (o do Forge aponta para /workspaces)
        real = self.tmp / "contrib-real"
        (real / "wt").mkdir(parents=True)
        (self.tmp / ".forge-contrib").symlink_to(real)
        d = self.clone()
        r = self.limpar(cwd=d)
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertIn("# de outra cópia do Forge", r.stdout)
        self.assertNotIn("switch develop", r.stdout)

    def test_o_limpar_de_outra_copia_apaga_o_clone_e_depois_a_remota(self):
        d = self.clone()
        self.assertEqual(self.limpar(cwd=d).returncode, 3)
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=ok branch=ok clone=ok"])
        self.assertFalse(d.exists())
        self.assertEqual(self.remota(), "")

    def test_clone_com_commit_sem_merge_so_da_a_leitura(self):
        d = self.clone()
        self.mesclado()
        self.git("commit", "-q", "--allow-empty", "-m", "depois do merge", cwd=d)
        r = self.no_clone(d)
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertIn("git log --oneline origin/develop..refs/heads/melhoria/x", r.stdout)
        self.assertNotIn("forge-fechar p1", r.stdout)
        self.assertNotIn("switch develop", r.stdout)

    def test_copia_principal_fora_de_wt_troca_de_branch_e_repete(self):
        d = self.tmp / "fora"
        self.git("clone", "-q", str(self.remoto), str(d), cwd=self.tmp)
        self.git("switch", "-q", "melhoria/x", cwd=d)
        r = self.limpar(cwd=d)
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        d = d.resolve()
        self.assertIn(f"git -C {d} switch develop\ngit -C {d} branch -D melhoria/x\nforge-fechar p1 --ref melhoria/x --limpar", r.stdout)
        self.assertNotIn("# de outra cópia do Forge", r.stdout)
        self.assertTrue(d.is_dir())

    def test_help_imprime_o_uso_e_sai_0_sem_log(self):
        for opcao in ("--help", "-h"):
            with self.subTest(opcao=opcao):
                r = self.fechar(opcao)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue(r.stdout.startswith("Forge: fecha uma entrega"), r.stdout[:200])
                self.assertIn("Uso: forge-fechar <pedido> --ref <branch>", r.stdout)
                self.assertFalse((self.tmp / "logs").exists())  # sai antes da pasta do log
                self.assertNotIn("set -euo", r.stdout)

    def test_rm_que_falha_fica_pendente_com_o_comando(self):
        d = self.clone()
        (self.tmp / "bin" / "rm").write_text(RM_FALSO)
        (self.tmp / "bin" / "rm").chmod(0o755)
        r = self.limpar()
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertTrue(self.resumo(r)[0].endswith(" clone=pendente"))
        self.assertRegex(r.stdout, rf"rm -rf -- {d.parent}/\.lixo/c1-\d+-ok\n")  # o nome que o terminar_lixo do forge-copia termina


def envelhecer(p, dias=3):
    """Põe a entrada (e tudo dentro dela, sem seguir link) com mtime de `dias` atrás: sem nada mudado há 2 dias."""
    t = time.time() - dias * 86400
    for raiz, pastas, arqs in os.walk(p, topdown=False):
        for n in pastas + arqs:
            os.utime(os.path.join(raiz, n), (t, t), follow_symlinks=False)
    os.utime(p, (t, t), follow_symlinks=False)


class LimparAntigos(unittest.TestCase):
    """LIMPEZA-MP6-NAO-DEU-CONTA (v048 E14.691): depois do limpar_clones, o passo 7 apaga de ~/.forge-contrib/wt a entrada sem nada mudado
    há 2 dias: a solta (sem `.git`) sempre; o clone do mesmo origin só limpo, sem commit fora da origem e com a branch apagada no origin ou
    mesclada. Cada teste falha sem a mudança (a entrada antiga ficaria) ou com a guarda tirada (a que tem dono ou trabalho sairia)."""
    F = fechar_base.Fechar
    setUp, tearDown, git, fechar, resumo = F.setUp, F.tearDown, F.git, F.fechar, F.resumo
    clone, mesclado, limpar = LimparClones.clone, LimparClones.mesclado, LimparClones.limpar

    def wt(self, nome):
        return self.tmp / ".forge-contrib" / "wt" / nome

    def velho(self, nome="c2", branch="develop", nova=False):
        d = self.clone(nome, "develop")
        if branch != "develop":
            self.git("switch", "-q", *(["-c"] if nova else []), branch, cwd=d)
        return d

    def rodar(self, *antigas):
        for p in antigas:
            envelhecer(p)
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        return r

    def test_solta_antiga_sai_e_a_mexida_fica(self):
        self.wt("x").parent.mkdir(parents=True)
        log, sonda, nova, mexida = self.wt("velho.log"), self.wt("sonda"), self.wt("novo.log"), self.wt("sonda-viva")
        log.write_text("x\n")
        (sonda / "fundo").mkdir(parents=True)
        (sonda / "fundo" / "f.txt").write_text("x\n")
        nova.write_text("x\n")
        (mexida / "fundo").mkdir(parents=True)
        (mexida / "fundo" / "hoje.txt").write_text("x\n")
        envelhecer(mexida)
        os.utime(mexida / "fundo" / "hoje.txt")  # só um arquivo lá dentro mudou agora: tem dono aberto
        r = self.rodar(log, sonda)
        self.assertFalse(log.exists() or sonda.exists())
        self.assertTrue(nova.exists() and mexida.is_dir())
        self.assertIn("registro: faxina de wt: apaguei 2 soltas e 0 clones", r.stdout)

    def test_git_quebrado_nao_e_solta(self):
        d = self.wt("quebrado")
        d.mkdir(parents=True)
        (d / ".git").symlink_to(self.tmp / "nao-existe")
        self.rodar(d)
        self.assertTrue(d.is_dir())

    def test_clone_antigo_de_branch_apagada_sai(self):
        d = self.velho(branch="melhoria/y", nova=True)
        r = self.rodar(d)
        self.assertFalse(d.exists())
        self.assertIn("apaguei 0 soltas e 1 clones", r.stdout)

    def test_clone_antigo_mesclado_e_destacado_na_develop_saem(self):
        d, dest = self.velho(), self.velho("c3")
        self.git("switch", "-q", "--detach", cwd=dest)
        self.rodar(d, dest)
        self.assertFalse(d.exists() or dest.exists())

    def test_clone_antigo_de_branch_viva_nao_mesclada_fica(self):
        d = self.velho(branch="melhoria/x")
        self.git("switch", "-q", "-c", "melhoria/z", cwd=d)
        self.git("commit", "-q", "--allow-empty", "-m", "enviado e nao mesclado", cwd=d)
        self.git("push", "-q", "origin", "melhoria/z", cwd=d)
        self.rodar(d)
        self.assertTrue(d.is_dir())

    def test_clone_antigo_sujo_fica(self):
        d = self.velho(branch="melhoria/y", nova=True)
        (d / "novo").write_text("x\n")
        self.rodar(d)
        self.assertTrue(d.is_dir())

    def test_clone_antigo_com_commit_nao_enviado_fica(self):
        d = self.velho(branch="melhoria/y", nova=True)
        self.git("commit", "-q", "--allow-empty", "-m", "local", cwd=d)
        self.rodar(d)
        self.assertTrue(d.is_dir())

    def test_commit_enviado_por_outra_copia_sai(self):  # as refs do clone não o cobrem; as pontas lidas agora, sim (LIMPAR-CLONE-NAO-LISTADO)
        d = self.velho(branch="melhoria/y", nova=True)
        self.git("commit", "-q", "--allow-empty", "-m", "enviado de outro lugar", cwd=d)
        self.git("fetch", "-q", str(d), "melhoria/y")
        self.git("push", "-q", "origin", "FETCH_HEAD:refs/heads/melhoria/w")
        self.rodar(d)
        self.assertFalse(d.exists())

    def enviado_e_apagado(self, pr=False):  # melhoria/y com commit enviado; a branch some do origin sem merge (a ref remota do clone fica)
        d = self.velho(branch="melhoria/y", nova=True)
        self.git("commit", "-q", "--allow-empty", "-m", "enviado e apagado", cwd=d)
        self.git("push", "-q", "origin", "melhoria/y", cwd=d)
        if pr:  # o PR guarda o head da branch apagada (refs/pull/<n>/head, pontas do origin)
            self.git("push", "-q", "origin", "melhoria/y:refs/pull/7/head", cwd=d)
        self.git("fetch", "-q", "origin", "melhoria/y")  # esta cópia lê o commit: a conta vai até as pontas, sem parar no rev-list que falha
        self.git("push", "-q", "origin", "--delete", "melhoria/y")
        self.assertTrue(self.git("rev-parse", "-q", "--verify", "refs/remotes/origin/melhoria/y", cwd=d))
        return d

    def test_clone_de_branch_enviada_e_apagada_sem_merge_fica(self):  # S1 do review df2d1b6: o commit só existe no clone
        d = self.enviado_e_apagado()
        r = self.rodar(d)
        self.assertTrue(d.is_dir(), r.stdout)

    def test_clone_de_branch_apagada_com_pr_sai(self):  # o refs/pull/7/head do origin ainda guarda o commit
        d = self.enviado_e_apagado(pr=True)
        r = self.rodar(d)
        self.assertFalse(d.exists(), r.stdout + r.stderr)

    def test_solta_com_clone_dentro_fica(self):  # A1 do QA df2d1b6: o clone aninhado com commit não enviado
        d = self.velho(branch="melhoria/y", nova=True)
        self.git("commit", "-q", "--allow-empty", "-m", "local", cwd=d)
        pasta = self.wt("pasta-solta")
        pasta.mkdir()
        d.rename(pasta / "repo")
        r = self.rodar(pasta)
        self.assertTrue((pasta / "repo" / ".git").is_dir(), r.stdout)

    def test_worktree_antiga_fica(self):  # A2 do review df2d1b6: o `.git` arquivo não é clone (o rm levaria o registro da worktree)
        d = self.wt("wt-velha")
        d.parent.mkdir(parents=True)
        self.git("worktree", "add", "-q", "-b", "melhoria/q", str(d), "develop")
        r = self.rodar(d)
        self.assertTrue((d / ".git").is_file(), r.stdout)

    def test_clone_sem_commit_no_head_fica(self):
        d = self.velho()
        self.git("switch", "-q", "--orphan", "orfa", cwd=d)
        self.rodar(d)
        self.assertTrue(d.is_dir())

    def test_clone_recente_de_branch_apagada_fica(self):
        d = self.velho(branch="melhoria/y", nova=True)
        self.rodar()
        self.assertTrue(d.is_dir())

    def test_clone_antigo_de_outro_origin_fica(self):
        d = self.velho(branch="melhoria/y", nova=True)
        self.git("remote", "set-url", "origin", str(self.tmp / "outro.git"), cwd=d)
        self.rodar(d)
        self.assertTrue(d.is_dir())

    def test_clone_antigo_da_branch_do_item_e_do_limpar_clones(self):  # nao mesclado: o limpar_clones o deixa pendente e aqui ele fica
        d = self.velho(branch="melhoria/x")
        self.git("switch", "-q", "-c", "melhoria/z", cwd=d)
        self.git("commit", "-q", "--allow-empty", "-m", "fora do merge", cwd=d)
        self.git("push", "-q", "origin", "melhoria/z", cwd=d)
        self.git("switch", "-q", "-C", "melhoria/x", cwd=d)
        self.mesclado()  # o head mesclado é o da melhoria/x de antes
        self.git("push", "-q", "origin", "--delete", "melhoria/x")
        envelhecer(d)
        r = self.fechar("p1", "--ref", "melhoria/x", "--limpar")
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertTrue(d.is_dir())


class LimparSemMerge(unittest.TestCase):
    """LIMPEZA-AO-FIM-DO-ITEM: o --limpar sem PR MERGED nem aberto passa as cópias de $ref ao `forge-copia limpar` (PR fechado sem merge);
    só a cópia limpa sai, e a branch local e a remota ficam. O `gh` do forge-copia é o falso do PATH (sem rede, R-CUSTO)."""
    F = fechar_base.Fechar
    setUp_f, tearDown, git, fechar = F.setUp, F.tearDown, F.git, F.fechar
    clone = LimparClones.clone

    def setUp(self):
        self.setUp_f()
        (self.tmp / "bin" / "gh").write_text('#!/bin/sh\ncat "$ESTADO/estados_copia"\n')
        (self.tmp / "bin" / "gh").chmod(0o755)
        (self.estado / "estados_copia").write_text("CLOSED false\n")
        (self.estado / "lista_extra").write_text(f"234 CLOSED develop {self.git('rev-parse', 'melhoria/x')} false\n")

    def limpar(self):
        return self.fechar("p1", "--ref", "melhoria/x", "--limpar")

    def test_pr_fechado_apaga_o_clone_limpo_e_a_branch_fica(self):
        d = self.clone()
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertFalse(d.exists())
        self.assertIn("limpeza: sem merge, cópias apagadas=1", r.stdout)
        self.assertIn("refs/heads/melhoria/x", self.git("ls-remote", "origin", "refs/heads/melhoria/x"))
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "melhoria/x")

    def test_pr_fechado_apaga_a_worktree_limpa(self):
        wt = self.tmp / ".forge-contrib" / "wt" / "w1"
        wt.parent.mkdir(parents=True)
        self.git("worktree", "add", "-q", str(wt), "melhoria/x")
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertFalse(wt.exists())

    def test_copia_suja_fica_com_codigo_3(self):
        d = self.clone()
        (d / "novo").write_text("x\n")
        r = self.limpar()
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertTrue(d.is_dir())
        self.assertIn(f"-c core.fsmonitor= -C {d} status --short --branch", r.stdout)

    def test_pr_aberto_para_sem_apagar(self):
        d = self.clone()
        (self.estado / "lista_extra").write_text(f"235 OPEN develop {self.git('rev-parse', 'melhoria/x')}\n")
        r = self.limpar()
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("com PR aberto", r.stderr)
        self.assertTrue(d.is_dir())

    def test_sem_copia_para_como_antes(self):
        r = self.limpar()
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("sem prova de merge", r.stderr)
        self.assertIn("refs/heads/melhoria/x", self.git("ls-remote", "origin", "refs/heads/melhoria/x"))

    def test_a_copia_principal_na_branch_nao_e_copia_do_item(self):
        self.git("switch", "-q", "melhoria/x")
        r = self.limpar()
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("nenhuma cópia dela", r.stderr)
        self.assertTrue(self.proj.is_dir())

    def checa_vazio(self, linha, rc=0):
        """O forge-check falso do forge-fechar imprime `linha` (a do `vazio`) e sai `rc`; a do forge-copia segue pelo gh falso."""
        (self.tmp / "check").write_text(f'#!/usr/bin/env bash\necho "forge-check $*" >> "$REGISTRO"\necho "{linha}"\nexit {rc}\n')

    def recusa_sem_prova(self, d):
        r = self.limpar()
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no --limpar: sem prova de merge: nenhum PR MERGED em develop para melhoria/x; nada foi apagado", r.stderr)
        self.assertNotIn("limpeza: sem merge", r.stdout)
        self.assertTrue(d.is_dir())

    def test_sem_pr_e_sem_vazio_sim_recusa_como_antes_e_a_copia_fica(self):
        (self.estado / "lista_extra").write_text("")
        self.recusa_sem_prova(self.clone())

    def test_pr_fechado_de_fork_nao_e_prova_e_a_copia_fica(self):
        (self.estado / "lista_extra").write_text(f"234 CLOSED develop {self.git('rev-parse', 'melhoria/x')} true\n")
        self.recusa_sem_prova(self.clone())

    def test_vazio_nao_recusa_como_antes_e_a_copia_fica(self):
        (self.estado / "lista_extra").write_text("")
        self.checa_vazio("vazio: não (1 arquivos)")
        self.recusa_sem_prova(self.clone())

    def test_forge_check_vazio_que_falha_nao_e_prova(self):
        (self.estado / "lista_extra").write_text("")
        self.checa_vazio("vazio: sim ref a base b árvore c", rc=2)
        self.recusa_sem_prova(self.clone())

    def test_sem_pr_com_vazio_sim_entra_na_limpeza_das_copias(self):
        (self.estado / "lista_extra").write_text("")
        self.checa_vazio("vazio: sim ref a base b árvore c")
        d = self.clone()
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("limpeza: sem merge, cópias apagadas=1", r.stdout)
        self.assertFalse(d.exists())

    def test_clone_de_outra_branch_nao_e_tocado(self):
        outra, d = self.clone("c1", "develop"), self.clone("c2")
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertFalse(d.exists())
        self.assertTrue(outra.is_dir())


# FECHAR-RELE-PR-NO-ERRO (v048 E14.237): o `gh pr ready` falso falha com ready_falha (502); com ready_mescla o PR passa a MERGED e com
# ready_marca deixa de ser rascunho, como se o erro fosse passageiro. A releitura só responde à forma exata que o script pede; estado_releitura
# e rascunho_releitura mudam só o que ela devolve.
READY = '''  "pr ready")
    [ -f "$ESTADO/ready_falha" ] || exit 0
    [ -f "$ESTADO/ready_mescla" ] && echo MERGED > "$ESTADO/estado"
    [ -f "$ESTADO/ready_marca" ] && echo "develop false" > "$ESTADO/pre"
    echo "HTTP 502" >&2; exit 1 ;;
'''
RELEITURA = '''if [ "$1 $2" = "pr view" ] && [ "$4" = --json ] && [ "$5" = isDraft,state,mergedBy ]; then
  [[ "$3" =~ ^[0-9]+$ ]] && [ "$6" = --jq ] && [ "$7" = '"\\(.isDraft) \\(.state) \\(.mergedBy.login // "-")"' ] && [ $# = 7 ] || exit 64
  [ -f "$ESTADO/releitura_falha" ] && exit 1
  r="$(cat "$ESTADO/rascunho_releitura" 2>/dev/null || cut -d' ' -f2 "$ESTADO/pre")"
  e="$(cat "$ESTADO/estado_releitura" 2>/dev/null || cat "$ESTADO/estado" 2>/dev/null || echo OPEN)"
  echo "$r $e $(cat "$ESTADO/mesclou" 2>/dev/null || echo -)"; exit 0
fi
'''


class ReleituraAposReady(unittest.TestCase):
    """O passo 6 relê o PR uma vez quando o `gh pr ready` falha: MERGED segue sem novo merge e diz quem mesclou; aberto e pronto segue
    para o merge; rascunho, outro estado ou a releitura que falha param. Ambiente de `test_fechar.Fechar` (git e gh falsos)."""
    F = fechar_base.Fechar
    setUp_f, tearDown, git, fechar, chamadas = F.setUp, F.tearDown, F.git, F.fechar, F.chamadas

    def setUp(self):
        self.setUp_f()
        gh = self.tmp / "gh"
        texto = gh.read_text(encoding="utf-8")
        self.assertEqual(texto.count('  "pr ready") exit 0 ;;\n'), 1)
        self.assertEqual(texto.count(CASO), 1)
        gh.write_text(texto.replace('  "pr ready") exit 0 ;;\n', READY, 1).replace(CASO, RELEITURA + CASO, 1), encoding="utf-8")
        (self.estado / "pre").write_text("develop true\n")
        (self.estado / "ready_falha").write_text("")

    def rodar(self):
        return self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")

    def merges(self):
        return [c for c in self.chamadas() if c.startswith("gh pr merge")]

    def releituras(self):
        return [c for c in self.chamadas() if "isDraft,state,mergedBy" in c]

    def para(self, texto):
        r = self.rodar()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("parou no passo 6", r.stderr)
        self.assertIn(texto, r.stderr)
        self.assertEqual(self.merges(), [])

    def test_ready_que_falha_com_o_pr_ja_merged_segue_sem_merge_e_diz_quem_mesclou(self):
        (self.estado / "ready_mescla").write_text("")
        (self.estado / "mesclou").write_text("dono\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("já consta MERGED (mesclado por dono); o merge não se repete", r.stdout)
        self.assertEqual(self.merges(), [])
        self.assertEqual(len(self.releituras()), 1)

    def test_ready_que_falha_mas_marcou_segue_para_o_merge(self):
        (self.estado / "ready_marca").write_text("")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("a releitura mostra o PR #7 aberto e pronto; sigo para o merge", r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def test_ready_que_falha_com_o_pr_ainda_rascunho_para(self):
        self.para("relido: rascunho true, estado OPEN")

    def test_ready_que_falha_com_o_pr_fechado_e_pronto_para(self):
        (self.estado / "rascunho_releitura").write_text("false\n")
        (self.estado / "estado_releitura").write_text("CLOSED\n")
        self.para("relido: rascunho false, estado CLOSED")

    def test_releitura_que_falha_para(self):
        (self.estado / "releitura_falha").write_text("")
        self.para("não consegui marcar o PR como pronto nem reler o estado dele")
        self.assertEqual(len(self.releituras()), 3)  # a releitura é uma leitura: `ler` tenta até 3 vezes

    def test_ready_que_passa_nao_rele(self):
        (self.estado / "ready_falha").unlink()
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.releituras(), [])
        self.assertEqual(len(self.merges()), 1)

    def test_pr_que_nao_e_rascunho_nao_chama_o_ready(self):
        (self.estado / "pre").write_text("develop false\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse([c for c in self.chamadas() if c.startswith("gh pr ready")])
        self.assertEqual(self.releituras(), [])


# FECHAR-LINKS-DOS-AUXILIARES (v048 E14.303, C1 da segurança do #983): chamado por um link simbólico, o forge-fechar acha catraca.py,
# promover-homolog.py e forge-copia na árvore do arquivo real, nunca na pasta do link. A pasta do link traz os três falsos; cada um, se
# rodar, grava a marca `falso_<nome>` no ESTADO.
FALSO_AUXILIAR = 'import os, pathlib\npathlib.Path(os.environ["ESTADO"], "falso_{nome}").write_text("rodou")\n'


def pasta_ligada(tmp):
    """Cria tmp/ligado/{bin,tests,scripts} com os auxiliares falsos e bin/forge-fechar como link para o script real; devolve o link."""
    raiz = tmp / "ligado"
    for rel, nome in (("tests/catraca.py", "catraca"), ("scripts/promover-homolog.py", "promover"), ("bin/forge-copia", "copia")):
        (raiz / rel).parent.mkdir(parents=True, exist_ok=True)
        (raiz / rel).write_text(FALSO_AUXILIAR.format(nome=nome))
    link = raiz / "bin" / "forge-fechar"
    link.symlink_to(fechar_base.SCRIPT)
    return link


class AuxiliaresPeloLink(unittest.TestCase):
    """O --dry-run chamado pelo link imprime o promover-homolog da árvore real e importa a catraca dela, não os falsos ao lado do link."""
    F = fechar_base.Fechar
    setUp, tearDown, git = F.setUp, F.tearDown, F.git

    def pelo_link(self, *args, sem=()):
        env = {k: v for k, v in self.env.items() if k not in sem}
        return subprocess.run(["bash", str(pasta_ligada(self.tmp)), *args], cwd=self.proj, env=env, capture_output=True, text=True,
                              timeout=60)

    def test_promover_sai_da_arvore_real(self):
        r = self.pelo_link("p1", "--ref", "melhoria/x", "--dry-run", sem=("FORGE_PROMOVER",))
        real = fechar_base.RAIZ / "scripts" / "promover-homolog.py"
        self.assertIn(f"python3 -I {real} --conferir-ref", r.stdout, r.stderr)
        self.assertNotIn(str(self.tmp / "ligado"), r.stdout)
        self.assertFalse((self.estado / "falso_promover").exists())

    def test_catraca_sai_da_arvore_real(self):
        r = self.pelo_link("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertNotIn("não consegui conferir se o diff toca caminho de controle", r.stdout)
        self.assertFalse((self.estado / "falso_catraca").exists())


class LimparPeloLink(unittest.TestCase):
    """O --limpar chamado pelo link passa a cópia ao forge-copia da árvore real (ele apaga o clone limpo), não ao falso ao lado do link."""
    F = LimparSemMerge
    setUp, setUp_f, tearDown, git, clone = F.setUp, F.setUp_f, F.tearDown, F.git, F.clone

    def test_forge_copia_sai_da_arvore_real(self):
        d = self.clone()
        r = subprocess.run(["bash", str(pasta_ligada(self.tmp)), "p1", "--ref", "melhoria/x", "--limpar"], cwd=self.proj, env=self.env,
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertFalse((self.estado / "falso_copia").exists())
        self.assertFalse(d.exists())
        self.assertIn("limpeza: sem merge, cópias apagadas=1", r.stdout)


# FECHAR-MERGE-COMMIT (v048 E14.391, decisão do dono de 29/11; R-FLUXO e ADR 0012): a develop só por merge commit. O merge do passo 6 sai
# com --merge preso ao head conferido, nunca com --squash nem --rebase; o --dry-run anuncia o mesmo método.
class MergeCommitNaDevelop(unittest.TestCase):
    F = fechar_base.Fechar
    setUp, tearDown, git, fechar, chamadas = F.setUp, F.tearDown, F.git, F.fechar, F.chamadas

    def test_merge_da_develop_e_merge_commit_preso_ao_head(self):
        sha = self.git("rev-parse", "melhoria/x")
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        merges = [c for c in self.chamadas() if c.startswith("gh pr merge")]
        self.assertEqual(merges, [f"gh pr merge melhoria/x --merge --match-head-commit {sha}"])
        self.assertIn("[6] merge (--merge) em develop", r.stdout)

    def test_dry_run_anuncia_merge_commit(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("gh pr merge melhoria/x --merge --match-head-commit <head conferido>", r.stdout)
        self.assertNotIn("--squash", r.stdout)
        self.assertNotIn("--rebase", r.stdout)


# FECHAR-RODA-A-COPIA-CONFERIDA (v048 E14.510, C2 da segurança do #983): com a conferência da cópia ligada (sem FORGE_FECHAR_COPIA_LIVRE),
# catraca.py, promover-homolog.py e forge-copia rodam dos bytes lidos uma vez e conferidos contra o blob do mesmo caminho na origin/develop
# conferida; arquivo do disco diferente dela não roda.
AUXILIARES = ("bin/forge-fechar", "tests/catraca.py", "scripts/promover-homolog.py", "bin/forge-copia")
DIFERE = "difere do da origin/develop conferida"
AVISO_CATRACA = "não consegui conferir se o diff toca caminho de controle"


def publicar_auxiliares(teste, **trocas):
    """Um commit na develop do servidor com o forge-fechar e os três auxiliares iguais aos reais, salvo os de `trocas` (caminho -> bytes)."""
    for rel in AUXILIARES:
        texto = trocas.get(rel, (fechar_base.RAIZ / rel).read_bytes())
        if texto is None:  # None: o caminho fica fora da develop
            continue
        (teste.proj / rel).parent.mkdir(parents=True, exist_ok=True)
        (teste.proj / rel).write_bytes(texto)
        teste.git("add", rel)
    teste.git("commit", "-q", "-m", "chore: auxiliares")
    teste.git("push", "-q", "origin", "develop")


class AuxiliarConferido(unittest.TestCase):
    F = fechar_base.Fechar
    tearDown, git, fechar = F.tearDown, F.git, F.fechar

    def setUp(self):
        self.F.setUp(self)
        del self.env["FORGE_FECHAR_COPIA_LIVRE"]

    def test_iguais_a_develop_rodam(self):
        publicar_auxiliares(self)
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertNotIn(AVISO_CATRACA, r.stdout)
        sem_falso = {k: v for k, v in self.env.items() if k != "FORGE_PROMOVER"}
        r = subprocess.run(["bash", str(fechar_base.SCRIPT), "p1", "--ref", "melhoria/x", "--dry-run"], cwd=self.proj, env=sem_falso,
                           capture_output=True, text=True, timeout=60)
        self.assertNotIn(DIFERE, r.stderr + r.stdout)

    def test_catraca_diferente_da_develop_nao_roda(self):
        publicar_auxiliares(self, **{"tests/catraca.py": b"PROTEGIDOS = ()\n"})
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn(AVISO_CATRACA, r.stdout)

    def test_catraca_ausente_na_develop_nao_roda(self):
        publicar_auxiliares(self, **{"tests/catraca.py": None})
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn(AVISO_CATRACA, r.stdout)

    def test_promover_diferente_da_develop_para_o_1c(self):
        publicar_auxiliares(self, **{"scripts/promover-homolog.py": b"import sys\nsys.exit(0)\n"})
        sem_falso = {k: v for k, v in self.env.items() if k != "FORGE_PROMOVER"}
        r = subprocess.run(["bash", str(fechar_base.SCRIPT), "p1", "--ref", "melhoria/x", "--dry-run"], cwd=self.proj, env=sem_falso,
                           capture_output=True, text=True, timeout=60)
        self.assertNotEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("parou no passo 1c", r.stderr)
        self.assertIn(DIFERE, r.stderr)


class LimparComCopiaConferida(unittest.TestCase):
    """O --limpar não passa a cópia a um forge-copia diferente do da develop conferida: ela fica, com código 3."""
    F = LimparSemMerge
    setUp_f, tearDown, git, fechar, clone = F.setUp_f, F.tearDown, F.git, F.fechar, F.clone

    def setUp(self):
        self.F.setUp(self)
        del self.env["FORGE_FECHAR_COPIA_LIVRE"]

    def test_forge_copia_diferente_da_develop_nao_apaga(self):
        publicar_auxiliares(self, **{"bin/forge-copia": b"import shutil, sys\nshutil.rmtree(sys.argv[2])\n"})
        d = self.clone()
        r = self.fechar("p1", "--ref", "melhoria/x", "--limpar")
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertTrue(d.is_dir())
        self.assertIn(DIFERE, r.stderr)

    def test_forge_copia_igual_a_develop_apaga(self):
        publicar_auxiliares(self)
        d = self.clone()
        r = self.fechar("p1", "--ref", "melhoria/x", "--limpar")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertFalse(d.exists())


# FECHAR-DRYRUN-COPIA-CERTA (v049 E1.381, cartão FECHAR-DRYRUN-DIVERGE-DO-REAL): o --dry-run rodado da cópia principal na própria branch
# para como a rodada real (FECHAR-COPIA-CERTA, `test_fechar_ci_topo.CopiaCerta`): mesmo código, mesma mensagem, nada chamado.
class DryRunNaCopiaDaBranch(unittest.TestCase):
    F = fechar_base.Fechar
    setUp, tearDown, git, fechar, chamadas = F.setUp, F.tearDown, F.git, F.fechar, F.chamadas
    PARADA = "parou antes do passo 1: a cópia {} está na branch melhoria/x e daqui a limpeza ficaria pendente (código 3)"

    def test_dry_run_na_copia_da_branch_para_como_a_rodada_real(self):
        self.git("switch", "-q", "melhoria/x")
        ensaio = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(ensaio.returncode, 1, ensaio.stderr + ensaio.stdout)
        self.assertIn(self.PARADA.format(self.proj.resolve()), ensaio.stderr)
        self.assertNotIn("nada será executado além do 1c", ensaio.stdout)
        self.assertEqual(self.chamadas(), [])
        real = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(real.returncode, ensaio.returncode, real.stderr + real.stdout)
        self.assertEqual(real.stderr.strip(), ensaio.stderr.strip())

    def test_dry_run_na_copia_da_branch_com_sem_limpar_segue(self):
        self.git("switch", "-q", "melhoria/x")
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run", "--sem-limpar")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertNotIn("parou antes do passo 1", r.stderr)

    def test_dry_run_de_outra_copia_segue(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertNotIn("parou antes do passo 1", r.stderr)
        self.assertNotIn("null directory", r.stderr)  # sem a árvore de $ref, a guarda sai antes do `cd ""`

    def test_dry_run_com_a_branch_em_worktree_ligada_segue(self):
        self.git("worktree", "add", "-q", str(self.tmp / "wt-x"), "melhoria/x")
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertNotIn("parou antes do passo 1", r.stderr)


if __name__ == "__main__":
    unittest.main()
