"""HOOK-PRAZO-SOB-CARGA (v049 E1.195; ideias I-298, I-197, I-185): o prazo da decisão dos hooks cresce com a carga de 1 min
por núcleo, lida do kernel, até `PRAZO_DO_MERGE_S`, abaixo do `timeout` do hooks.json com folga; nunca encurta; o prazo
vencido segue recusando (VIGIA-PRAZO-TRAVA). Os ataques do PR, um teste cada: carga forjada pelo ambiente, leitura que
falha ou demora, Windows sem a leitura, prazo acima do teto do hooks.json."""
import json
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_hooks  # noqa: E402
from test_hooks import FOLGA_DE_PAREDE_S, HOOKS, RelogioFalso, modulos_dos_hooks  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

_comum = modulos_dos_hooks()[0]


def com_carga(carga, nucleos=4):
    """Os patches de `os` que fazem a leitura da carga devolver `carga` (1 min) sobre `nucleos` núcleos da afinidade do
    processo (o `cpu_count` da máquina, 1000, não conta onde há afinidade)."""
    return (mock.patch.object(_comum.os, "getloadavg", lambda: (carga, 0.0, 0.0)),
            mock.patch.object(_comum.os, "sched_getaffinity", lambda _pid: set(range(nucleos)), create=True),
            mock.patch.object(_comum.os, "cpu_count", lambda: 1000))


class CalculoDoPrazo(unittest.TestCase):
    def prazo(self, carga, nucleos=4):
        leitura, afinidade, maquina = com_carga(carga, nucleos)
        with leitura, afinidade, maquina:
            return _comum.prazo_da_decisao()

    def test_cresce_com_a_carga_por_nucleo_ate_o_teto(self):
        base, teto = _comum.PRAZO_DA_DECISAO_S, _comum.PRAZO_DO_MERGE_S
        self.assertEqual(self.prazo(0.0), base, "máquina livre: o prazo comum")
        self.assertEqual(self.prazo(4.0), base, "carga igual aos núcleos: o prazo comum")
        self.assertEqual(self.prazo(6.0), round(base * 1.5, 1))
        self.assertEqual(self.prazo(6.0, nucleos=2), teto, "a mesma carga em menos núcleos pesa mais, até o teto")
        self.assertEqual(self.prazo(1e9), teto)

    def test_nunca_encurta_nem_o_prazo_largo_dos_testes(self):
        self.assertEqual(self.prazo(0.5), _comum.PRAZO_DA_DECISAO_S)
        with mock.patch.object(_comum, "PRAZO_DA_DECISAO_S", 120.0):
            self.assertEqual(self.prazo(1e9), 120.0)

    def test_ataque_carga_forjada_pelo_ambiente_nao_alonga(self):
        """As variáveis que o `agentes` lê nos testes (`FORGE_NPROC`, `FORGE_PROC`) e a do dono não entram na conta: com
        a carga real zerada, o prazo é o comum, e com qualquer carga, no máximo o teto."""
        proc = Path(self.id().replace(".", "-"))
        forjado = {"FORGE_NPROC": "1", "FORGE_PROC": str(proc), "FORGE_CARGA_LIVRE": "1", "FORGE_CARGA": "999"}
        with mock.patch.dict(os.environ, forjado):
            self.assertEqual(self.prazo(0.0), _comum.PRAZO_DA_DECISAO_S)
            self.assertEqual(self.prazo(1e12, nucleos=1), _comum.PRAZO_DO_MERGE_S)

    def test_ataque_leitura_que_falha_ou_valor_invalido_fica_no_prazo_comum(self):
        for erro in (OSError("sem /proc/loadavg"), ValueError("x"), TypeError("x")):
            with self.subTest(erro=type(erro).__name__), \
                    mock.patch.object(_comum.os, "getloadavg", mock.Mock(side_effect=erro)):
                self.assertEqual(_comum.carga_por_nucleo(), 0.0)
                self.assertEqual(_comum.prazo_da_decisao(), _comum.PRAZO_DA_DECISAO_S)
        for carga in (float("nan"), float("inf"), -5.0):
            with self.subTest(carga=carga):
                self.assertEqual(self.prazo(carga), _comum.PRAZO_DA_DECISAO_S)

    def test_ataque_windows_sem_a_leitura_da_carga_nem_a_afinidade(self):
        """Sem `os.getloadavg` (Windows nativo), o prazo comum; sem `sched_getaffinity` (macOS), conta `cpu_count`, e o
        `cpu_count` desconhecido vale 1 núcleo."""
        with mock.patch.object(_comum, "os", mock.Mock(spec=["cpu_count"], cpu_count=lambda: 4)):
            self.assertEqual(_comum.carga_por_nucleo(), 0.0)
        for nucleos, esperado in ((4, 2.0), (None, 8.0)):
            sem_afinidade = mock.Mock(spec=["cpu_count", "getloadavg"], cpu_count=lambda n=nucleos: n,
                                      getloadavg=lambda: (8.0, 0.0, 0.0))
            with self.subTest(nucleos=nucleos), mock.patch.object(_comum, "os", sem_afinidade):
                self.assertEqual(_comum.carga_por_nucleo(), esperado)

    def test_ataque_teto_cabe_no_timeout_do_hooks_json_com_folga(self):
        """O maior prazo da decisão, mais a sessão e o registro depois dele (`PRAZO_DA_SESSAO_S` cada), cabe no menor
        `timeout` dos hooks com vigia no hooks.json, com a folga de parede: senão o Claude Code mata o hook e libera."""
        d = json.loads((HOOKS / "hooks.json").read_text(encoding="utf-8"))
        limites = [h["timeout"] for grupos in d["hooks"].values() for g in grupos for h in g["hooks"]
                   if any(a.endswith(("/hooks/conformidade.py", "/hooks/parecer.py")) for a in h.get("args", []))]
        self.assertGreaterEqual(len(limites), 2, "o conformidade e o parecer no hooks.json")
        self.assertLessEqual(self.prazo(1e12, nucleos=1) + 2 * _comum.PRAZO_DA_SESSAO_S, min(limites) - FOLGA_DE_PAREDE_S)


class PrazoSobCargaNoVigia(unittest.TestCase):
    """O `executar` com o relógio falso (BP1): a carga alonga o vigia já armado no prazo comum, e o vencido recusa."""
    # pelo módulo, e não pelo nome: a classe importada no módulo rodaria aqui também (a soma do discover)
    setUp = test_hooks.SondaS1ComRelogioFalso.setUp
    decidir = test_hooks.SondaS1ComRelogioFalso.decidir
    CREATE = "gh pr create --draft --base develop --title x --body y"

    def test_carga_alta_libera_o_que_cabe_e_recusa_o_vencido(self):
        """Com carga 2 por núcleo, o prazo vai a 6 s: o git de 4 s, que recusava em 3 s, libera; o de 6 s recusa, com
        os 6 s no texto (VIGIA-PRAZO-TRAVA). O vigia arma 3 s, a carga o rearma, e a saída o desarma."""
        prazo = round(_comum.PRAZO_DA_DECISAO_S * 2.0, 1)
        saiu, erro, relogio = self.decidir(self.CREATE, (4.0,), carga=2.0)
        self.assertEqual((saiu, erro), (0, ""))
        self.assertEqual(relogio.armados, [_comum.PRAZO_DA_DECISAO_S, prazo, 0])
        saiu, erro, relogio = self.decidir(self.CREATE, (prazo,), carga=2.0)
        self.assertEqual(saiu, 2, erro)
        self.assertRegex(erro, f"^R-REVIEW: o hook não decidiu em {prazo:g} s ")
        self.assertEqual(relogio.armados, [_comum.PRAZO_DA_DECISAO_S, prazo, 0, *[_comum.PRAZO_DA_SESSAO_S, 0] * 2])

    def test_carga_conta_da_partida_do_processo(self):
        """A idade do processo sai do prazo alongado, como do comum (A6 no #888)."""
        saiu, erro, _ = self.decidir(self.CREATE, (3.9,), carga=2.0, idade=2.0)
        self.assertEqual((saiu, erro), (0, ""))
        saiu, erro, relogio = self.decidir(self.CREATE, (4.0,), carga=2.0, idade=2.0)
        self.assertEqual(saiu, 2, erro)
        self.assertEqual(relogio.armados[:2], [_comum.PRAZO_DA_DECISAO_S - 2.0, round(_comum.PRAZO_DA_DECISAO_S * 2.0, 1) - 2.0])

    def test_merge_sob_carga_nao_encurta(self):
        """O `gh pr merge` sob carga fica com o prazo longo: a carga no teto não o rearma para baixo."""
        for carga in (2.0, 1e9):
            with self.subTest(carga=carga):
                saiu, erro, relogio = self.decidir("gh pr merge feature/x --squash", (_comum.PRAZO_DO_MERGE_S - 0.1,), carga=carga)
                self.assertEqual((saiu, erro), (0, ""))
                self.assertEqual(relogio.armados[-2:], [_comum.PRAZO_DO_MERGE_S, 0])

    def test_prazo_no_teto_do_merge_nao_le_a_carga(self):
        """CORPUS-CUSTO-CONTADOR: com o prazo do hook já no teto do merge (o largo dos testes), a carga não alonga e não
        se lê; logo abaixo dele, lê."""
        for prazo, lidas in ((_comum.PRAZO_DO_MERGE_S, 0), (120.0, 0), (_comum.PRAZO_DO_MERGE_S - 0.1, 1)):
            chamadas = []
            with self.subTest(prazo=prazo), mock.patch.object(_comum, "PRAZO_DA_DECISAO_S", prazo):
                saiu, erro, _ = self.decidir(self.CREATE, (), carga=lambda: chamadas.append(1) or 0.0)
                self.assertEqual((saiu, erro, len(chamadas)), (0, "", lidas))

    def test_ataque_leitura_da_carga_que_demora_recusa_no_prazo_comum(self):
        """A leitura que trava (um `/proc` lento) roda sob o vigia já armado: o prazo comum vence e recusa, em vez de o
        corte de 10 s do Claude Code liberar."""
        relogio = RelogioFalso(_comum.PrazoVencido)

        def lenta():
            relogio.dormir(60.0)
            return 9.0
        saiu, erro, relogio = self.decidir(self.CREATE, (), relogio=relogio, carga=lenta)
        self.assertEqual(saiu, 2, erro)
        self.assertRegex(erro, f"^R-REVIEW: o hook não decidiu em {_comum.PRAZO_DA_DECISAO_S:g} s ")
        self.assertEqual(relogio.agora, _comum.PRAZO_DA_DECISAO_S)
        self.assertEqual(relogio.armados, [_comum.PRAZO_DA_DECISAO_S, 0, *[_comum.PRAZO_DA_SESSAO_S, 0] * 2])


class LancadorDosTestes(unittest.TestCase):
    def test_producao_fixa_a_carga_e_producao_carga_usa_a_real(self):
        """O lançador dos fixtures: `producao` fixa a carga em 0 (a fronteira dos 3 s não depende da máquina); com
        `carga_real`, o hook lê a carga real, como no Claude Code."""
        modo = [test_hooks.lancador("conformidade", producao=p, carga_real=c)[6] for p, c in
                ((True, False), (True, True), (False, True))]
        self.assertEqual(modo, ["producao", "producao-carga", str(test_hooks.PRAZO_DA_DECISAO_NOS_TESTES)])


if __name__ == "__main__":
    unittest.main()
