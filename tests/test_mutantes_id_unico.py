"""Id de mutante único entre as partes de cada spec de tests/mutantes/ (v049 E1.1669, SIMPLIFICA-MUTANTES).

O `forge-mutante` faz a cópia de cada mutante com o nome do id: dois arquivos do mesmo pedido que rodam juntos (as partes
`<nome>.json` e `<nome>-<n>.json`) com o mesmo id colidem; specs de nomes diferentes rodam à parte e podem repetir (v052
E900.1223, decisão do dono de 30/12). O pedido é o da ferramenta (`pedido_da_spec`: a spec dividida `<pedido>-<n>.json` que
declara `<pedido>-<n>` é do `<pedido>`). Os ids que já repetiam antes deste teste ficam em `LEGADO`, que só encolhe.
A varredura da pasta real fica no test_forge_mutante (`SpecsDoForge`), o módulo que o plano do forge-testes já roda
para toda spec tocada; aqui, a regra e os casos dela sobre pastas temporárias (v049 E1.1673).
"""
import json
import re
import tempfile
import unittest
from pathlib import Path

# a regra da spec dividida do forge-mutante (SUFIXO_DE_SPEC e pedido_da_spec), copiada: ler a ferramenta pediria uma
# linha no mapa do bin/forge-testes, ocupado por outro PR (v049 E1.1669)
SUFIXO_DE_SPEC = re.compile(r"(.+)-([0-9]+)\.json")


def pedido_da_spec(pedido, nome):
    m = SUFIXO_DE_SPEC.fullmatch(nome)
    return m.group(1) if m and pedido == f"{m.group(1)}-{m.group(2)}" else pedido


def rodada(pedido, nome):
    """`<pedido>`, ou `<pedido>/<nome sem a parte>` quando a spec não leva o nome do pedido."""
    m = SUFIXO_DE_SPEC.fullmatch(nome)
    pedido, comum = pedido_da_spec(pedido, nome), m.group(1) if m else nome.removesuffix(".json")
    return pedido if comum == pedido else f"{pedido}/{comum}"


# dívida anterior ao teste (sonda na develop c47babc8, 1714 specs): rodada -> ids já repetidos entre as partes.
# Só encolhe: id que deixa de repetir sai daqui; id novo repetido não entra (renomeie o id da spec nova).
LEGADO = {nome: set(ids.split()) for nome, ids in {
    "fechar-medir-do-log": "M1 M2",
    "lote-fechar2": "M1",
    "revisor-wt-e6a": "M1 M2 M3 M4 M5 M6 M7 M8 M9 M10 M11 M12",
    "v0453-aq-avaliacao": "M1 M2 M3 M4 M5 M6",
    "v0453-aq-lead": "M1 M2 M3 M4 M5 M6",
    "v0456": "M1 M2 M3 M4 M5 M6",
    "v0457-f6": "M1 M2 M3 M4 M5 M6 M7 M8",
    "v047-conferencia-patch-dono": "M1 M2 M3 M4 M5 M6 M7 M8",
    "v047-sempre-atual": "M1 M2 M3 M4 M5 M6 M7 M8 M9 M10 M11 M12 M13 M14 M15",
    "v0476-stack-deps": "M1 M2 M3 M4 M5 M6 M7 M8 M9 M10",
    "v0479-conformidade-trilha": "W1",
    "v048/v048-espera-amarela": "E9",
    "v0480-graphql-ilegivel": "GQ17 GQ18 GQ19 GQ21 GQ22 GQ23 GQ24",
    "v0481-hook-agente-prazo": "M1",
    "v049/v049-o7-medida-container": "M1 M2 M3 M4 M5 M6 M7 M8",
    "versao-075/z075-autoconfere-brief": "M1 M2 M3 M4 M5 M6",
    "versao-075/z075-changelog-branch": "M1 M2 M3",
    "z075-hash-brief": "M4",
}.items()}


def repetidos(arquivos):
    """{rodada: {id: [arquivos]}} só dos ids em mais de um dos `arquivos` (as specs) da `rodada`. Spec ilegível ou sem
    `pedido`: ValueError com o nome do arquivo (falha fechada)."""
    vistos = {}
    for arq in sorted(arquivos):
        try:
            dados = json.loads(arq.read_text(encoding="utf-8"))
            if not isinstance(dados.get("pedido"), str) or not dados["pedido"]:
                raise KeyError("pedido")
            nome = rodada(dados["pedido"], arq.name)
            ids = {m["id"] for m in dados["mutantes"]}
        except (OSError, ValueError, TypeError, KeyError, AttributeError) as e:
            raise ValueError(f"spec ilegível ou sem pedido: {arq.name} ({type(e).__name__})") from None
        for i in ids:
            vistos.setdefault(nome, {}).setdefault(i, []).append(arq.name)
    return {p: r for p, ids in vistos.items() if (r := {i: a for i, a in ids.items() if len(a) > 1})}


def problemas(rep, legado):
    """Id repetido fora do `legado` (cita a rodada, o id e dois arquivos, nunca o conteúdo) e id do `legado` que deixou
    de repetir (a lista só encolhe)."""
    saida = [f"{p}: id {i} repetido em {ids[i][0]} e {ids[i][1]}"
             for p, ids in sorted(rep.items()) for i in sorted(set(ids) - legado.get(p, set()))]
    for p, ids in sorted(legado.items()):
        if saiu := sorted(ids - set(rep.get(p, {}))):
            saida.append(f"{p}: {' '.join(saiu)} deixou de repetir; tire de LEGADO (a lista só encolhe)")
    return saida


def mutante(i, de="segredo_da_spec"):
    return {"id": i, "guarda": "g", "arquivo": "lib.py", "de": de, "para": "y"}


class IdUnicoNoPedido(unittest.TestCase):
    def specs(self, **arquivos):
        pasta = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for nome, dados in arquivos.items():
            texto = dados if isinstance(dados, str) else json.dumps(dados)
            (pasta / f"{nome.replace('_', '-')}.json").write_text(texto, encoding="utf-8")
        return list(pasta.glob("*.json"))

    def test_mesmo_id_em_dois_arquivos_do_pedido_fora_do_legado_reprova_e_cita_sem_o_conteudo(self):
        a, b = ({"pedido": "novo", "mutantes": [mutante("M1")]} for _ in range(2))
        saida = problemas(repetidos(self.specs(novo=a, novo_2=b)), {})
        self.assertEqual(saida, ["novo: id M1 repetido em novo-2.json e novo.json"])
        self.assertNotIn("segredo_da_spec", " ".join(saida))
        b["mutantes"] = [mutante("M2")]
        self.assertEqual(problemas(repetidos(self.specs(novo=a, novo_2=b)), {}), [])

    def test_specs_do_pedido_que_nao_rodam_juntas_podem_repetir_e_as_partes_de_cada_uma_nao(self):  # v052 E900.1223
        a = {"pedido": "novo", "mutantes": [mutante("M1")]}
        self.assertEqual(problemas(repetidos(self.specs(novo_a=a, novo_b=a)), {}), [])
        self.assertEqual(problemas(repetidos(self.specs(novo_a=a, novo_a_2=a, novo_b=a)), {}),
                         ["novo/novo-a: id M1 repetido em novo-a-2.json e novo-a.json"])

    def test_spec_dividida_e_do_mesmo_pedido_e_pedido_diferente_nao_colide(self):
        a = {"pedido": "x", "mutantes": [mutante("M1")]}
        dividida = {"pedido": "x-2", "mutantes": [mutante("M1")]}
        self.assertEqual(problemas(repetidos(self.specs(x=a, x_2=dividida)), {}),
                         ["x: id M1 repetido em x-2.json e x.json"])
        self.assertEqual(problemas(repetidos(self.specs(x=a, y=dict(a, pedido="y"))), {}), [])

    def test_legado_cobre_so_o_id_congelado_e_so_encolhe(self):
        a = {"pedido": "velho", "mutantes": [mutante("M1")]}
        arquivos = self.specs(velho=a, velho_2=a)
        self.assertEqual(problemas(repetidos(arquivos), {"velho": {"M1"}}), [])
        self.assertEqual(problemas(repetidos(arquivos), {"velho": {"M1", "M2"}}),
                         ["velho: M2 deixou de repetir; tire de LEGADO (a lista só encolhe)"])
        self.assertEqual(problemas(repetidos(self.specs(velho=a)), {"velho": {"M1"}}),
                         ["velho: M1 deixou de repetir; tire de LEGADO (a lista só encolhe)"])
        b = {"pedido": "velho", "mutantes": [mutante("M1"), mutante("M2")]}
        self.assertEqual(problemas(repetidos(self.specs(velho=b, velho_2=b)), {"velho": {"M1"}}),
                         ["velho: id M2 repetido em velho-2.json e velho.json"])

    def test_spec_ilegivel_ou_sem_pedido_reprova_com_o_nome_do_arquivo(self):
        for nome, texto in (("quebrada", "{"), ("sem_pedido", '{"mutantes": []}'), ("pedido_vazio", '{"pedido": "", "mutantes": []}'),
                            ("pedido_numero", '{"pedido": 5, "mutantes": []}'),
                            ("lista", "[]"), ("id_lista", '{"pedido": "p", "mutantes": [{"id": []}]}')):
            with self.subTest(nome), self.assertRaisesRegex(ValueError, f"{nome.replace('_', '-')}\\.json"):
                repetidos(self.specs(**{nome: texto}))


if __name__ == "__main__":
    unittest.main()
