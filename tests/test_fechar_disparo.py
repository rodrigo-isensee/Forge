"""MESCLA-AUTOMATICA-DEVELOP (v052 E900.1296): o que faltava no `forge-fechar --disparo` para ele juntar na develop sem um agente decidindo.

O botão do dono (RB11: desligado sem o arquivo), os três pareceres publicados e aprovados pela conta dona (RB3), uma junção por vez (RB7),
nenhum commit enviado à branch do PR, nenhuma limpeza, uma linha de registro por junção e o laço sobre os PRs abertos (`--laco --disparo`).
`gh` e `forge-check` falsos (os de `test_fechar`): nenhuma junção de verdade e sem rede (R-CUSTO).
"""
import fcntl
import json
import os
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar_automatico as auto  # noqa: E402  (os módulos, não as classes: elas seriam coletadas de novo aqui)
import test_fechar_laco as laco  # noqa: E402

CONTEXTOS = ("parecer-review", "parecer-qa", "parecer-seguranca")


def status(contexto, estado="success", conta="dona", hora="2026-12-18T10:00:00Z", veredito="aprovado"):
    return {"context": contexto, "state": estado, "creator": {"login": conta}, "created_at": hora, "description": f"{veredito} · sha256 x"}


def tres(**troca):
    """Os três aprovados pela dona; `troca`: contexto sem o prefixo -> campos trocados (None tira o status)."""
    return [status(c, **troca.get(c[8:], {})) for c in CONTEXTOS if troca.get(c[8:], {}) is not None]


class Disparo(unittest.TestCase):
    tearDown, git, fechar = auto.Automatico.tearDown, auto.Automatico.git, auto.Automatico.fechar
    chamadas, merges = auto.Automatico.chamadas, auto.Automatico.merges
    setUp, pareceres, rodar, depois = auto.Automatico.setUp, auto.Automatico.pareceres, auto.Automatico.rodar, auto.Automatico.depois

    def statuses(self, lista, sha=None):
        (self.estado / (f"statuses_{sha}.json" if sha else "statuses.json")).write_text(json.dumps(lista), encoding="utf-8")

    def parou(self, r, frase):
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn(frase, r.stderr)
        self.assertEqual(self.merges(), [])

    def mesclou(self, r):
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def registro_de_juncoes(self):
        log = Path(str(self.botao) + ".log")
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []

    def test_sem_o_arquivo_do_dono_o_disparo_esta_desligado(self):
        self.botao.unlink()
        self.parou(self.rodar(), "passo 3c: a mescla automática está DESLIGADA")  # já na elegibilidade, não só na releitura do passo 6
        self.assertEqual(self.registro_de_juncoes(), [])

    def test_outro_texto_no_arquivo_tambem_desliga(self):
        for texto in (b"", b"desligada\n", b"Ligada\n", b"ligada nao\n", b"lig\0ada\n", b"ligada\n\n"):
            with self.subTest(texto=texto):
                self.botao.write_bytes(texto)
                self.parou(self.rodar(), "DESLIGADA")

    def test_desligada_diz_como_ligar(self):
        self.botao.unlink()
        self.parou(self.rodar(), f"para ligar: echo ligada > {self.botao}")

    def test_link_para_um_arquivo_que_diz_ligada_conta_como_desligado(self):
        alvo = self.tmp / "alvo"
        self.botao.rename(alvo)
        self.botao.symlink_to(alvo)
        self.parou(self.rodar(), "passo 3c: a mescla automática está DESLIGADA")

    def test_botao_de_outro_usuario_conta_como_desligado(self):
        """O `id` falso faz o usuário da rodada ser outro que não o dono do arquivo (trocar o dono pediria root)."""
        falso = self.tmp / "bin" / "id"
        falso.write_text(f"#!/bin/sh\necho {os.getuid() + 1}\n", encoding="utf-8")
        falso.chmod(0o755)
        self.parou(self.rodar(), "passo 3c: a mescla automática está DESLIGADA")

    def test_desligar_no_meio_da_espera_para_a_juncao(self):
        # o botão é arquivo comum: o nome do estado, que o `gh` falso regrava no meio, é outro nome do mesmo arquivo (hard link)
        os.link(self.botao, self.estado / "botao")
        self.depois("botao", "desligada\n")
        r = self.rodar()
        self.parou(r, "DESLIGADA")
        self.assertIn("passo 6", r.stderr)

    def test_a_juncao_grava_uma_linha_e_nao_limpa(self):
        sha = self.git("rev-parse", "melhoria/x")
        r = self.rodar()
        self.mesclou(r)
        self.assertIn("limpeza: pulada", r.stdout)
        self.assertTrue(self.git("rev-parse", "--verify", "refs/heads/melhoria/x"))
        linhas = self.registro_de_juncoes()
        self.assertEqual(len(linhas), 1, linhas)
        self.assertRegex(linhas[0], rf"^\d{{4}}-\d\d-\d\dT\d\d:\d\d:\d\dZ pr=#7 head={sha} merge=[0-9a-f]{{40}} checks=bateria,")
        self.assertTrue(linhas[0].endswith(",catraca"), linhas[0])

    def test_o_merge_a_mao_nao_grava_linha(self):
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.registro_de_juncoes(), [])

    def test_cada_um_dos_tres_pareceres_publicados_e_obrigatorio(self):
        for nome in ("review", "qa", "seguranca"):
            for caso in (None, {"estado": "failure"}, {"estado": "pending"}, {"conta": "outra"}, {"veredito": "riscos-aceitos"}):
                with self.subTest(nome=nome, caso=caso):
                    self.statuses(tres(**{nome: caso}))
                    self.parou(self.rodar(), f"passo 3c: o parecer-{nome} publicado não está aprovado")

    def test_a_conta_dona_nao_distingue_caixa(self):
        self.statuses(tres(qa={"conta": "Dona"}))
        self.mesclou(self.rodar())

    def test_o_status_fica_no_commit_revisado_e_nao_no_head(self):
        self.statuses([], self.git("rev-parse", "melhoria/x"))
        self.mesclou(self.rodar())

    def test_reprovado_mais_novo_no_head_vence_o_aprovado_do_commit_revisado(self):
        self.statuses([status("parecer-qa", "failure", hora="2026-12-18T11:00:00Z")], self.git("rev-parse", "melhoria/x"))
        self.parou(self.rodar(), "parecer-qa publicado não está aprovado")

    def test_empate_no_segundo_com_reprovado_nao_aprova(self):
        for lista in (tres() + [status("parecer-qa", "failure")], [status("parecer-qa", "failure")] + tres()):
            with self.subTest(primeiro=lista[0]["state"]):
                self.statuses(lista)
                self.parou(self.rodar(), "parecer-qa publicado não está aprovado")

    def test_parecer_devops_fora_de_aprovado_para(self):
        for caso in ({"estado": "failure"}, {"estado": "pending"}, {"veredito": "riscos-aceitos"}):
            with self.subTest(caso=caso):
                self.statuses(tres() + [status("parecer-devops", **caso)])
                self.parou(self.rodar(), "passo 3c: o parecer-devops publicado não está aprovado")

    def test_parecer_devops_reprovado_depois_da_elegibilidade_para(self):
        self.statuses(tres() + [status("parecer-devops")])
        self.depois("statuses.json", json.dumps(tres() + [status("parecer-devops"), status("parecer-devops", "failure", hora="2026-12-18T11:00:00Z")]))
        self.parou(self.rodar(), "passo 6: o parecer-devops publicado não está aprovado")

    def test_parecer_devops_aprovado_ou_de_outra_conta_nao_segura(self):
        self.statuses(tres() + [status("parecer-devops"), status("parecer-outro", "failure", conta="outra")])
        self.mesclou(self.rodar())

    def test_rodada_mais_nova_sem_sucesso_no_instante_do_merge_para(self):
        self.depois("check_runs", "bateria\t901\tcompleted\tsuccess\nbateria (python 3.14)\t902\tcompleted\tsuccess\n"
                                  "catraca\t903\tcompleted\tsuccess\ncatraca\t904\tcompleted\tfailure\n")
        self.parou(self.rodar(), "passo 6: o check obrigatório catraca")

    def test_conta_dona_que_nao_se_le_para(self):
        (self.estado / "falha_dona").write_text("1\n")
        self.parou(self.rodar(), "conta dona não lida")

    def test_uma_juncao_por_vez(self):
        with open(str(self.botao) + ".trava", "a", encoding="utf-8") as trava:
            fcntl.flock(trava, fcntl.LOCK_EX)
            self.parou(self.rodar(), "outra junção automática em curso")
        self.mesclou(self.rodar())

    def andar_a_develop(self, arquivo, texto, enviar=True):
        self.git("switch", "-q", "develop")
        (self.proj / arquivo).write_text(texto)
        self.git("add", arquivo)
        self.git("commit", "-q", "-m", "feat: outro")
        if enviar:
            self.git("push", "-q", "origin", "develop")

    def develop_anda_na_leitura(self, marca):
        """O commit local da develop chega ao servidor durante a 1ª chamada do gh que traz `marca` (a origin/develop local fica como estava)."""
        real, feito = self.tmp / "gh_real", self.estado / "andou"
        (self.tmp / "gh").rename(real)
        (self.tmp / "gh").write_text(f"""#!/usr/bin/env bash
if [[ "$*" == *"{marca}"* ]] && [ ! -f "{feito}" ]; then git push -q "{self.remoto}" develop:refs/heads/develop && : > "{feito}"; fi
exec "{real}" "$@"
""", encoding="utf-8")
        (self.tmp / "gh").chmod(0o755)
        return feito

    def pr_que_muda_f(self):
        """O PR muda a 1ª linha do f, que a develop também tem; devolve as linhas da develop."""
        linhas = [f"{i}\n" for i in range(20)]
        self.andar_a_develop("f", "".join(linhas))
        self.git("switch", "-q", "melhoria/x")
        self.git("merge", "-q", "--no-edit", "develop")
        (self.proj / "f").write_text("".join(["pr\n", *linhas[1:]]))
        self.git("commit", "-q", "-am", "feat: f")
        self.git("push", "-q", "origin", "melhoria/x")
        self.git("switch", "-q", "develop")
        self.pareceres(reviews=auto.parecer_texto("review", data="2026-12-19"))
        return linhas

    def test_develop_que_anda_no_passo_4_em_arquivo_do_pr_para(self):
        linhas = self.pr_que_muda_f()
        self.andar_a_develop("f", "".join([*linhas[:-1], "base\n"]), enviar=False)
        feito = self.develop_anda_na_leitura("pr checks")
        self.parou(self.rodar(), "passo 6: a develop andou desde o passo 2b")
        self.assertTrue(feito.exists())

    def test_develop_que_anda_vermelha_depois_do_6b_para(self):
        self.andar_a_develop("z", "z\n", enviar=False)
        (self.estado / f"runs_{self.git('rev-parse', 'develop')}").write_text("1\tcompleted\tfailure\n")
        feito = self.develop_anda_na_leitura("/check-runs?")
        self.parou(self.rodar(), "passo 6: a develop andou desde o passo 2b")
        self.assertTrue(feito.exists())

    def test_base_que_andou_sem_arquivo_em_comum_junta_sem_enviar_nada(self):
        sha = self.git("rev-parse", "melhoria/x")
        self.andar_a_develop("z", "z\n")
        self.mesclou(self.rodar())
        self.assertEqual(self.git("ls-remote", "origin", "refs/heads/melhoria/x").split()[0], sha)

    def test_base_que_andou_em_arquivo_do_pr_vai_a_mao_sem_enviar_nada(self):
        linhas = self.pr_que_muda_f()
        sha = self.git("rev-parse", "melhoria/x")
        self.andar_a_develop("f", "".join([*linhas[:-1], "base\n"]))
        self.parou(self.rodar(), "a base andou em arquivo que o PR também muda (f)")
        self.assertEqual(self.git("ls-remote", "origin", "refs/heads/melhoria/x").split()[0], sha)


class LacoDoDisparo(unittest.TestCase):
    tearDown, git, fechar, chamadas = laco.Laco.tearDown, laco.Laco.git, laco.Laco.fechar, laco.Laco.chamadas
    setUp, ramo, lista, itens = laco.Laco.setUp, laco.Laco.ramo, laco.Laco.lista, laco.Laco.itens

    def ligar(self):
        botao = self.tmp / ".forge-contrib" / "mescla-automatica"
        botao.parent.mkdir(parents=True, exist_ok=True)
        botao.write_text("ligada\n")

    def test_desligado_o_laco_nao_le_nada_e_sai_com_zero(self):
        r = self.fechar("--laco", "--disparo")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("DESLIGADA", r.stdout)
        self.assertIn(f"para ligar: echo ligada > {self.tmp / '.forge-contrib' / 'mescla-automatica'}\n", r.stdout)
        self.assertEqual(self.chamadas(), [])

    def test_pr_que_fica_de_fora_diz_o_motivo_so_no_disparo(self):
        self.ligar()
        for n in (31, 32):
            (self.estado / f"data_{n}").write_text("2025-12-31T23:00:00Z\n")  # 1 h antes do relógio: sem o aviso do parado
        self.lista((31, "melhoria/a", "MERGEABLE\t1"), (32, "melhoria/b", "CONFLICTING\t0"), (33, "docs/x", laco.VERDE))
        motivos = ("PR #31 (melhoria/a): check vermelho; fica de fora.", "PR #32 (melhoria/b): em conflito com a develop; fica de fora.",
                   "PR #33 (docs/x): a branch não é melhoria/*; fica de fora.")
        r = self.fechar("--laco", "--disparo")
        self.assertEqual((r.returncode, self.itens()), (0, []), r.stderr + r.stdout)
        for m in motivos:
            self.assertIn(m, r.stdout)
        self.assertNotIn("fica de fora", self.fechar("--laco").stdout)  # sem o --disparo, a saída de sempre

    def test_ligado_fecha_um_por_vez_com_o_disparo_e_sem_corte_da_versao(self):
        self.ligar()
        self.lista((1, "melhoria/a", laco.VERDE), (2, "melhoria/b", laco.VERDE))
        r = self.fechar("--laco", "--disparo")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        itens = self.itens()
        self.assertEqual(len(itens), 2, itens)
        for item, ped, br in zip(itens, ("pa", "pb"), ("melhoria/a", "melhoria/b")):
            self.assertIn(f"{ped} --ref {br} ", item)
            self.assertTrue(re.search(r"--disparo$", item), item)
        self.assertNotIn("--corte", "\n".join(self.chamadas()))

    def test_cada_item_do_laco_parte_da_base_do_servidor(self):
        """A junção anterior anda a develop: antes de cada item a origin/develop local é buscada de novo."""
        self.ligar()
        self.lista((1, "melhoria/a", laco.VERDE), (2, "melhoria/b", laco.VERDE))
        velha, nova = self.git("rev-parse", "origin/develop"), self.git("rev-parse", "melhoria/e")
        # o item falso anota a base que vê e deixa a local velha, como a junção que andou o servidor deixaria
        (self.tmp / "item").write_text(f'#!/usr/bin/env bash\necho "base $(git rev-parse origin/develop)" >> "$REGISTRO"\n'
                                       f'git update-ref refs/remotes/origin/develop {velha}\n', encoding="utf-8")
        self.git("push", "-q", "origin", f"{nova}:refs/heads/develop")
        self.git("update-ref", "refs/remotes/origin/develop", velha)
        r = self.fechar("--laco", "--disparo")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual([c for c in self.chamadas() if c.startswith("base ")], [f"base {nova}"] * 2)


if __name__ == "__main__":
    unittest.main()
