"""TETO-MAQUINA-PELA-MEMORIA (v049 E1.1160, dono 09/12 08:08 1a): o total da máquina que a `Maquina.recusa` divide por peso
é a soma do teto configurado de cada projeto ativo, não o nproc; a trava de memória (piso) segue recusando antes, e sem a
medida de memória o total é o de hoje."""
import json
import os
import shutil
import signal
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_agentes_clone import montar_proc  # noqa: E402
from test_maquina_teto import Base, agentes  # noqa: E402

BAIXA = "memória baixa ("


class Ataques(Base):
    """O hook inteiro, noutro processo, com 4 núcleos simulados (o container de 09/12: 4 núcleos e 16 GB)."""

    def setUp(self):
        super().setUp()
        self.alfa = self.projeto("alfa")
        self.config("alfa", teto_agentes=6)
        self.config("beta", teto_agentes=6)
        self.medida()

    def config(self, nome, **valores):
        (self.raiz(nome) / ".forge" / "config.json").write_text(json.dumps(valores), encoding="utf-8")

    def medida(self, mem_gb=16, load="0.1 0.1 0.1"):
        pasta = self.tmp / "medida"
        shutil.rmtree(pasta, ignore_errors=True)
        pasta.mkdir()
        self.env.update(FORGE_NPROC="4", FORGE_PROC=str(montar_proc(pasta, load=load, mem_gb=mem_gb)))

    def ativos(self, n):
        """`n` agentes ativos de alfa no registro do projeto (sem pid: ficam até o prazo)."""
        (self.alfa / ".forge" / "run").mkdir(exist_ok=True)
        agora = time.time()
        registro = [{"id": f"a{i}", "tipo": "forge:x", "descricao": f"d{i}", "desde": agora} for i in range(n)]
        (self.alfa / ".forge" / "run" / "agentes.json").write_text(json.dumps({"agentes": registro}), encoding="utf-8")

    def rodar(self):
        return self.hook("agentes", self.alfa, hook_event_name="PreToolUse", tool_name="Agent", tool_use_id="toolu_1",
                         tool_input={"subagent_type": "Explore", "description": "Ler", "prompt": "..."})

    def com_beta_cheio(self, uso=6):
        self.abrir("alfa", "beta")
        self.gravar(agentes.USO_DA_MAQUINA, {"beta": {"uso": uso, "peso": 1, "espera": None}})

    def test_1_dois_projetos_com_teto_6_e_memoria_folgada_cada_um_recebe_6(self):
        for mem_gb in (12, 16):
            with self.subTest(mem_gb=mem_gb):
                self.medida(mem_gb=mem_gb)
                self.com_beta_cheio()
                self.ativos(5)
                r = self.rodar()
                self.assertEqual(r.returncode, 0, f"hoje o total é o nproc 4 e alfa fica com 2: {r.stderr}")
                self.assertEqual(self.usos()["alfa"]["uso"], 6, "a sexta vaga de alfa sai com beta nas 6 dele")
        self.ativos(6)
        r = self.rodar()
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("6 agentes ativos, teto 6", r.stderr, "o teto do projeto segue valendo antes da máquina")

    def test_1_a_parte_de_cada_um_e_6_de_12(self):
        self.com_beta_cheio()
        self.recusado("máquina cheia: 12 de 12 vagas com 2 projetos ativos; parte de alfa 6, uso 6",
                      self.maquina("alfa").recusa(6, 4, agentes.teto_configurado))
        self.gravar(agentes.USO_DA_MAQUINA, {"beta": {"uso": 6, "peso": 1, "espera": None}})
        self.assertIsNone(self.maquina("alfa").recusa(5, 4, agentes.teto_configurado))
        self.config("beta", teto_agentes=6, peso=2)  # o peso de beta não muda a soma; a divisão por peso fica
        self.gravar(agentes.USO_DA_MAQUINA, {"beta": {"uso": 8, "peso": 2, "espera": None}})
        self.recusado("12 de 12 vagas com 2 projetos ativos; parte de alfa 4, uso 4",
                      self.maquina("alfa").recusa(4, 4, agentes.teto_configurado))

    def test_2_memoria_no_piso_ou_abaixo_recusa_como_hoje(self):
        self.com_beta_cheio(uso=0)
        for mem_gb in (2, 1.5):
            with self.subTest(mem_gb=mem_gb):
                self.medida(mem_gb=mem_gb)
                r = self.rodar()
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn(f"{BAIXA}{mem_gb:.1f} GB disponíveis; piso 2.0 GB", r.stderr)
                self.assertNotIn("alfa", self.usos(), "a recusa da memória vem antes da máquina")
        self.medida(mem_gb=2.1)
        self.assertEqual(self.rodar().returncode, 0, "acima do piso, a vaga sai")

    def test_3_carga_alta_recusa_como_hoje(self):
        self.com_beta_cheio(uso=0)
        self.config("alfa", teto_agentes=6, piso_memoria_gb=5)
        self.medida(mem_gb=4, load="99.0 99.0 99.0")
        r = self.rodar()
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn(f"{BAIXA}4.0 GB disponíveis; piso 5.0 GB", r.stderr)
        self.medida(mem_gb=6, load="99.0 99.0 99.0")
        self.assertEqual(self.rodar().returncode, 0, "o load não trava (R-TETO-DISPONIBILIDADE), como hoje")

    def test_4_um_projeto_so_o_teto_de_sempre(self):
        self.abrir("alfa")
        self.ativos(5)
        self.assertEqual(self.rodar().returncode, 0)
        self.ativos(6)
        r = self.rodar()
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("6 agentes ativos, teto 6 (fixo em .forge/config.json: teto_agentes)", r.stderr)
        self.config("alfa")  # sem teto_agentes: o adaptativo, nproc 4
        self.ativos(4)
        self.assertIn("4 agentes ativos, teto 4 (adaptativo", self.rodar().stderr)

    def test_5_sem_medida_o_padrao_de_hoje(self):
        self.com_beta_cheio(uso=3)
        vazia = self.tmp / "sem-proc"
        vazia.mkdir()
        self.env.update(FORGE_PROC=str(vazia))
        r = self.rodar()
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("máquina cheia: 3 de 3 vagas com 2 projetos ativos; parte de alfa 1, uso 0", r.stderr,
                      "sem a medida de memória a trava não vale: o total é o padrão de hoje, não a soma")


class TetoConfigurado(Base):
    def test_o_teto_de_cada_projeto_e_o_que_o_hook_dele_calcula(self):
        raiz = self.raiz("beta")
        casos = [({"teto_agentes": 6}, 6), ({"teto_agentes": 6, "teto_maximo": 4}, 4), ({"teto_agentes": 6, "ritmo": "econômico"}, 1)]
        for config, esperado in casos:
            with self.subTest(config=config):
                (raiz / ".forge" / "config.json").write_text(json.dumps(config), encoding="utf-8")
                self.assertEqual(agentes.teto_configurado(str(raiz)), esperado)

    def test_sem_teto_agentes_ou_fora_da_forma_nao_ha_teto_configurado(self):
        raiz = self.raiz("beta")
        for bruto in ("{", "[6]", "{}", '{"teto_agentes": 0}', '{"teto_agentes": "6"}', '{"teto_agentes": true}',
                      '{"teto_agentes": -2}', '{"teto_agentes": 2.5}', '{"teto_agentes": 6, "teto_maximo": "x"}'):
            with self.subTest(bruto=bruto):
                (raiz / ".forge" / "config.json").write_text(bruto, encoding="utf-8")
                self.assertIsNone(agentes.teto_configurado(str(raiz)))
        self.assertIsNone(agentes.teto_configurado(str(self.tmp / "sumiu")))

    def test_um_ativo_sem_teto_agentes_deixa_o_total_de_antes(self):
        self.abrir("alfa", "beta")
        (self.raiz("alfa") / ".forge" / "config.json").write_text('{"teto_agentes": 6}', encoding="utf-8")
        self.gravar(agentes.USO_DA_MAQUINA, {"beta": {"uso": 4, "peso": 1, "espera": None}})
        self.recusado("máquina cheia: 4 de 4 vagas com 2 projetos ativos; parte de alfa 2, uso 0",
                      self.maquina("alfa").recusa(0, 4, agentes.teto_configurado))
        (self.raiz("beta") / ".forge" / "config.json").write_text('{"teto_agentes": 6}', encoding="utf-8")
        self.assertIsNone(self.maquina("alfa").recusa(0, 4, agentes.teto_configurado), "os dois com teto: 12 vagas")


class Esperou(BaseException):
    """Fora de OSError: o alarme não se confunde com a recusa que `teto_configurado` captura."""


class LeituraDoOutroProjeto(Base):
    """Segurança A1 (PR 1363): o config de outro projeto ativo se lê sob a trava da máquina; link, FIFO, arquivo grande
    ou JSON fundo demais dão None (o total de antes), na hora, como `_maquina.ler_regular`."""

    def setUp(self):
        super().setUp()
        self.config = self.raiz("beta") / ".forge" / "config.json"
        self.config.unlink(missing_ok=True)

    def test_fifo_da_none_na_hora(self):
        os.mkfifo(self.config)

        def esperou(*_):
            raise Esperou

        antes = signal.signal(signal.SIGALRM, esperou)
        signal.alarm(3)
        try:
            self.assertIsNone(agentes.teto_configurado(str(self.raiz("beta"))))
        except Esperou:
            self.fail("teto_configurado esperou o FIFO do outro projeto sob a trava da máquina")
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, antes)

    def test_link_simbolico_da_none(self):
        fora = self.tmp / "fora.json"
        fora.write_text('{"teto_agentes": 6}', encoding="utf-8")
        self.config.symlink_to(fora)
        self.assertIsNone(agentes.teto_configurado(str(self.raiz("beta"))))

    def test_json_fundo_demais_da_none(self):
        fundo = "[" * (agentes._maquina.TETO_DE_BYTES - 1)  # abaixo do teto de bytes: chega ao json.loads
        self.config.write_text(fundo, encoding="utf-8")
        self.assertIsNone(agentes.teto_configurado(str(self.raiz("beta"))))

    def test_acima_do_teto_de_bytes_da_none(self):
        self.config.write_text(json.dumps({"teto_agentes": 6, "x": "a" * agentes._maquina.TETO_DE_BYTES}), encoding="utf-8")
        self.assertIsNone(agentes.teto_configurado(str(self.raiz("beta"))))
        self.config.write_text(json.dumps({"teto_agentes": 6}), encoding="utf-8")
        self.assertEqual(agentes.teto_configurado(str(self.raiz("beta"))), 6, "o mesmo config, pequeno, vale")


class UmaAberturaSo(Base):
    """Segurança A2 (PR 1363): o `ritmo` sai do config já lido e validado; o arquivo trocado depois da leitura (por FIFO ou
    por link) não é reaberto."""

    def setUp(self):
        super().setUp()
        self.config = self.raiz("beta") / ".forge" / "config.json"

    def trocar_depois_de_ler(self, troca):
        ler = agentes._maquina.ler_regular

        def ler_e_trocar(*args, **kwargs):
            bruto = ler(*args, **kwargs)
            self.config.unlink()
            troca()
            return bruto
        return mock.patch.object(agentes._maquina, "ler_regular", ler_e_trocar)

    def test_trocado_por_fifo_depois_de_ler_nao_espera(self):
        self.config.write_text(json.dumps({"teto_agentes": 6}), encoding="utf-8")

        def esperou(*_):
            raise Esperou

        antes = signal.signal(signal.SIGALRM, esperou)
        signal.alarm(3)
        try:
            with self.trocar_depois_de_ler(lambda: os.mkfifo(self.config)):
                self.assertEqual(agentes.teto_configurado(str(self.raiz("beta"))), 6)
        except Esperou:
            self.fail("teto_configurado reabriu o config trocado por FIFO e esperou sob a trava da máquina")
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, antes)

    def test_trocado_por_link_depois_de_ler_vale_o_config_validado(self):
        self.config.write_text(json.dumps({"teto_agentes": 6}), encoding="utf-8")
        fora = self.tmp / "fora.json"
        fora.write_text('{"ritmo": "economico"}', encoding="utf-8")
        with self.trocar_depois_de_ler(lambda: self.config.symlink_to(fora)):
            self.assertEqual(agentes.teto_configurado(str(self.raiz("beta"))), 6, "o ritmo do arquivo não validado não vale")


if __name__ == "__main__":
    unittest.main()
