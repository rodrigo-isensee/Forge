"""H10-ENTREGA-GRANDE-EM-PARTES (v049 E1.2218): as horas de uma entrega grande cortada em partes `<MAE>-P<n>`, pela função pura
`horas_da_entrega` de bin/forge_voltas.py (desenho staging/architect-1825, opção a). Só biblioteca padrão, sem forge-check nem git:
o `ctx` é falso e o `tempo_ativo` é o de bin/forge_medidas.py."""
import datetime
import importlib.machinery
import importlib.util
import unicodedata
import unittest
from pathlib import Path

BIN = Path(__file__).resolve().parent.parent / "bin"


def carregar(nome, arquivo):
    carregador = importlib.machinery.SourceFileLoader(nome, str(BIN / arquivo))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(nome, carregador))
    carregador.exec_module(modulo)
    return modulo


fv = carregar("forge_voltas_entrega", "forge_voltas.py")
fm = carregar("forge_medidas_entrega", "forge_medidas.py")
FUSO = datetime.timezone(datetime.timedelta(hours=-3))
NM = "nao-medido"


def _sem_acento(texto):
    return "".join(c for c in unicodedata.normalize("NFD", str(texto)) if not unicodedata.combining(c)).casefold()


def _tipo_da_espera(para, motivo=""):  # a mesma regra do forge-check (FRASES_DE_ESPERA)
    destino, texto = _sem_acento(para), _sem_acento(motivo)
    for frase, tipo in (("aguardando o dono", "dono"), ("sem credencial", "credencial")):
        if destino == frase or texto.startswith(frase):
            return tipo
    return "outra" if destino == "bloqueado" else None


CTX = {"_sem_acento": _sem_acento, "_minutos": lambda de, ate: round((ate - de).total_seconds() / 60, 1),
       "tipo_da_espera": _tipo_da_espera, "COLUNAS_NA_DEVELOP": ("aguardando sua validacao", "pronto"), "tempo_ativo": fm.tempo_ativo}


def mov(hhmm, de, para, motivo="ok"):
    h, m = map(int, hhmm.split(":"))
    return (datetime.datetime(2026, 12, 14, h, m, tzinfo=FUSO), de, para, motivo)


def andou(inicio, fim):
    """Parte que começa em Em andamento e chega a Pronto, sem espera."""
    return [mov(inicio, "Pronto para fazer", "Em andamento"), mov(fim, "Em andamento", "Pronto")]


MAE = [mov("10:00", "Pronto para fazer", "Em andamento", "corte em partes")]


def medir(**cartoes):
    """Os cartões com a chave em minúsculas, como o `cmd_voltas` os agrupa (`c[1].casefold()`)."""
    return fv.horas_da_entrega({k.replace("_", "-").casefold(): v for k, v in cartoes.items()}, "ENT", CTX)


class HorasDaEntrega(unittest.TestCase):
    def test_1_parede_vai_ate_a_ultima_parte_em_pronto(self):
        r = medir(ENT=MAE, ENT_P1=andou("10:05", "10:40"), ENT_P2=andou("10:05", "10:55"), ENT_P3=andou("10:05", "11:05"))
        self.assertEqual((r["partes"], r["parede"], r["ultima"]), (3, 65, "ENT-P3"))

    def test_2_parte_que_se_move_antes_da_mae_abre_a_entrega(self):
        r = medir(ENT=MAE, ENT_P1=andou("09:50", "10:40"))
        self.assertEqual(r["parede"], 50)

    def test_3_parte_aberta_derruba_todos_os_campos(self):
        p2 = [mov("10:05", "Pronto para fazer", "Em andamento"), mov("10:30", "Em andamento", "Review")]
        r = medir(ENT=MAE, ENT_P1=andou("10:05", "10:40"), ENT_P2=p2, ENT_P3=andou("10:05", "11:05"))
        self.assertEqual(set(r), set(fv.CAMPOS_DA_ENTREGA))
        self.assertEqual(set(r.values()), {f"{NM}:parte-aberta:ENT-P2"})

    def test_4_sem_partes_e_casamento_exato(self):
        r = medir(ENT=MAE, ENT_EXTRA=andou("10:05", "10:40"), ENTX_P1=andou("10:05", "10:40"), ENT_P1X=andou("10:05", "10:40"))
        self.assertEqual(set(r.values()), {f"{NM}:sem-partes"})

    def test_5_espera_do_dono_de_uma_parte_soma_e_a_outra_soma_zero(self):
        p1 = [mov("10:00", "Pronto para fazer", "Em andamento"), mov("10:10", "Em andamento", "Aguardando o dono"),
              mov("10:40", "Aguardando o dono", "Em andamento"), mov("10:50", "Em andamento", "Pronto")]
        r = medir(ENT=MAE, ENT_P1=p1, ENT_P2=andou("10:00", "10:55"))
        self.assertEqual((r["parede"], r["dono"], r["autor"], r["esforco"]), (55, 30, 75, 75))
        self.assertEqual((r["conferencia"], r["review"], r["qa"], r["integracao"]), (0, 0, 0, 0))

    def test_6_fim_da_parte_e_a_primeira_chegada_a_develop(self):
        p1 = [mov("10:00", "Pronto para fazer", "Em andamento"), mov("10:50", "Em andamento", "Aguardando sua validação"),
              mov("11:00", "Aguardando sua validação", "Em andamento"), mov("11:20", "Em andamento", "Pronto")]
        r = medir(ENT=MAE, ENT_P1=p1)
        self.assertEqual((r["parede"], r["autor"], r["esforco"]), (50, 50, 50))

    def test_7_linha_de_registro_nao_abre_nem_fecha(self):
        mae = [mov("09:00", "-", "-", "nota antes de tudo")] + MAE
        p1 = andou("10:05", "10:40") + [mov("11:30", "-", "-", "parada registrada")]
        r = medir(ENT=mae, ENT_P1=p1)
        self.assertEqual((r["parede"], r["ultima"]), (40, "ENT-P1"))

    def test_8_inicio_igual_ao_fim_derruba_a_parede_e_o_esforco(self):
        r = medir(ENT_P1=[mov("10:00", "Em andamento", "Pronto")])
        self.assertEqual((r["parede"], r["autor"], r["esforco"], r["partes"]),
                         (f"{NM}:sem-intervalo", 0, f"{NM}:sem-tempo-ativo:ENT-P1", 1))

    def test_9_fase_nao_visitada_numa_parte_soma_zero(self):
        p1 = [mov("10:00", "Pronto para fazer", "Em andamento"), mov("10:20", "Em andamento", "QA"), mov("10:32", "QA", "Pronto")]
        r = medir(ENT=MAE, ENT_P1=p1, ENT_P2=andou("10:00", "10:30"))
        self.assertEqual((r["qa"], r["autor"]), (12, 50))

    def test_11_trecho_do_dono_aberto_na_chegada_fica_fora(self):
        p1 = [mov("10:00", "Pronto para fazer", "Em andamento"),
              mov("10:30", "Em andamento", "Aguardando sua validação", "Aguardando o dono: validar a parte"),
              mov("10:50", "Aguardando sua validação", "Pronto", "dono validou")]
        r = medir(ENT=MAE, ENT_P1=p1)
        self.assertEqual((r["dono"], r["autor"], r["parede"]), (0, 30, 30))

    def test_12_lacuna_na_numeracao_derruba(self):
        r = medir(ENT=MAE, ENT_P1=andou("10:05", "10:40"), ENT_P3=andou("10:05", "11:05"))
        self.assertEqual(set(r.values()), {f"{NM}:parte-sem-movimento:ENT-P2"})

    def test_12_ultima_parte_sem_movimento_fica_invisivel(self):
        r = medir(ENT=MAE, ENT_P1=andou("10:05", "10:40"), ENT_P2=andou("10:05", "10:55"))
        self.assertEqual((r["partes"], r["parede"], r["ultima"]), (2, 55, "ENT-P2"))

    def test_esforco_sem_tempo_ativo_cai_sozinho(self):
        ctx = dict(CTX, tempo_ativo=lambda movs, fim, c: None if movs[0][0].minute == 5 else fm.tempo_ativo(movs, fim, c))
        cartoes = {"ent": MAE, "ent-p1": andou("10:00", "10:40"), "ent-p2": andou("10:05", "10:55")}
        r = fv.horas_da_entrega(cartoes, "ENT", ctx)
        self.assertEqual((r["esforco"], r["parede"], r["autor"]), (f"{NM}:sem-tempo-ativo:ENT-P2", 55, 90))

    def test_s1_parte_fora_de_1_a_9_derruba_todos_os_campos(self):
        """Sonda S1 da revisão de segurança (965a671 A1): `<MAE>-P10`, `-P0` e `-P01` têm cara de parte; nenhuma some em silêncio."""
        for fora in ("ent-p10", "ent-p0", "ent-p01"):
            with self.subTest(fora=fora):
                r = fv.horas_da_entrega({"ent": MAE, "ent-p1": andou("10:05", "10:40"), fora: andou("10:05", "12:40")}, "ENT", CTX)
                self.assertEqual(set(r), set(fv.CAMPOS_DA_ENTREGA))
                self.assertEqual(set(r.values()), {f"{NM}:parte-fora-do-padrao:ENT-P{fora[5:]}"})

    def test_formas_nao_ascii_com_cara_de_parte_derrubam_todos_os_campos(self):
        """E1.2242 (c): a chave que, normalizada (NFKC, casefold, hífen Unicode, espaço e largura zero fora, dígito Unicode), é
        `<mae>-p<dígitos>` mas não é a forma ASCII exata derruba a entrega, no lugar de sumir da soma; o ID sai escapado, em ASCII."""
        formas = {"ent-p\u0661": "ent-p\\u0661", "ent-p\uff11": "ent-p\\uff11", "ent\u2011p2": "ent\\u2011p2",
                  "ent\u2013p2": "ent\\u2013p2", "ent-\u00a0p1": "ent-\\u00a0p1", "ent-p1\u200b": "ent-p1\\u200b",
                  "\uff45\uff4e\uff54-p2": "\\uff45\\uff4e\\uff54-p2", "ent -p3": "ent\\u0020-p3", "ent\u2212p4": "ent\\u2212p4", "ent-p\u0661\n": "ent-p\\u0661\\u000a"}
        for chave, impressa in formas.items():
            with self.subTest(chave=ascii(chave)):
                r = fv.horas_da_entrega({"ent": MAE, "ent-p1": andou("10:05", "10:40"), chave: andou("10:05", "12:40")}, "ENT", CTX)
                self.assertEqual(set(r), set(fv.CAMPOS_DA_ENTREGA))
                self.assertEqual(set(r.values()), {f"{NM}:parte-fora-do-padrao:{impressa}"})

    def test_sem_cara_de_parte_nem_normalizada_nao_derruba(self):
        """`-EXTRA`, outra mãe e `-PX` seguem fora da soma e não derrubam; a forma ASCII exata segue casando só por [0-9]."""
        for chave in ("ent-extra", "entx-p1", "ent-px", "ent\uff58-p1", "\u0435nt-p2"):  # o último: `е` cirílico, homóglifo não detectável
            with self.subTest(chave=ascii(chave)):
                r = fv.horas_da_entrega({"ent": MAE, "ent-p1": andou("10:05", "10:40"), chave: andou("10:05", "12:40")}, "ENT", CTX)
                self.assertEqual((r["partes"], r["parede"]), (1, 40))

    def test_s2_parte_so_com_a_chegada_derruba_o_esforco(self):
        """Sonda S2 da revisão de segurança (965a671 A2): a parte cujo único movimento é a chegada não tem intervalo; o esforço não
        soma 0."""
        r = fv.horas_da_entrega({"ent": MAE, "ent-p1": andou("10:05", "10:40"), "ent-p2": [mov("10:30", "Em andamento", "Pronto")]},
                                "ENT", CTX)
        self.assertEqual((r["esforco"], r["partes"], r["parede"]), (f"{NM}:sem-tempo-ativo:ENT-P2", 2, 40))


if __name__ == "__main__":
    unittest.main()
