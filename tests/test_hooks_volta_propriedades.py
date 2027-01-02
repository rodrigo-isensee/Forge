"""Propriedades da volta única: a reavaliação com marcador (G1, alfabeto de escapes, redução da palavra, bloco T) e o alfabeto de opções do lançador.

Os testes saíram da classe `CorpusHeredocVoltaUnica` de tests/test_hooks.py (HOOKS-CORPUS-RAPIDO); a base e o corpus estão em
tests/apoio_volta_unica.py."""
from pathlib import Path
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apoio_volta_unica import (  # noqa: E402
    BaseVoltaUnica,
    MedidaDeCpu,
    PRAZO_DO_CLAUDE_CODE_S,
    corpus_da_volta_unica,
    modulos_dos_hooks,
    texto)
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
import test_hooks  # noqa: E402
from trocar_texto import trocar  # noqa: E402

# TESTE-T-VIGIA-PAREDE (L31): o teste do vigia mede a parede só do hook (de dentro do lançador, depois de subir o
# interpretador e importar o `_comum`) e a CPU do processo (`MedidaDeCpu`); o teto segue o de sempre, e a fila da
# máquina carregada não o estoura. Desde o E7.40 o prazo do hook conta da partida do processo (`idade_do_processo`);
# aqui ele conta do mesmo ponto da medida, e a partida real sob atraso tem a prova de parede própria
# (`PrazoVencidoNaSessaoDoForge.test_partida_lenta_recusa_o_merge_antes_do_corte`).
LANCADOR_MEDIDO = trocar(trocar(test_hooks.LANCADOR,
    'runpy.run_path(sys.argv[0], run_name="__main__")',
    "inicio_do_hook = time.monotonic()\n_comum.idade_do_processo = lambda nome: time.monotonic() - inicio_do_hook\n"
    "try:\n    runpy.run_path(sys.argv[0], run_name='__main__')\n"
    "finally:\n    open(os.environ['FORGE_MEDIDA_DO_HOOK'], 'w').write(repr(time.monotonic() - inicio_do_hook))"),
    "import runpy, sys, time", "import os, runpy, sys, time")

# TESTES-INSTAVEIS-QUE-PARAM-ENTREGA: o orçamento tem dois limites. O crescimento: com o dobro das palavras, o custo linear
# no máximo dobra e o quadrático quadruplica; o limite fica no meio, e a máquina lenta encarece os dois lados. O teto, em
# segundos de CPU, pega o custo fixo e o linear, que o crescimento não vê: fica abaixo do corte do Claude Code e folgado
# para a máquina lenta (o pior caso visto no CI foi de 4,38 s).
CRESCIMENTO_MAXIMO = 3
TETO_DE_CPU_S = PRAZO_DO_CLAUDE_CODE_S - 2
TOMADAS_DO_ORCAMENTO = 3
# O custo que cresce com o quadrado das palavras, posto de propósito no teto que os dois hooks conferem com o marcador.
CUSTO_QUADRATICO = """
teto = _comum.excede_o_teto
def quadratico(texto):
    palavras = texto.split()
    sum(a is b for a in palavras for b in palavras)
    return teto(texto)
_comum.excede_o_teto = quadratico
"""
# `{segundos}` de CPU a mais (expressão sobre o `texto`), postos no mesmo lugar: não dependem da velocidade da máquina.
CUSTO_EM_SEGUNDOS = """
teto = _comum.excede_o_teto
def caro(texto):
    fim = time.process_time() + {segundos}
    while time.process_time() < fim:
        pass
    return teto(texto)
_comum.excede_o_teto = caro
"""

# TESTES-20-MAIS-LENTOS (unidade 17): o lote decide milhares de textos sobre o mesmo repositório, que nada muda, e abria um
# processo do git por pergunta repetida. O filho do lote reaproveita a resposta do git real à mesma pergunta (comando e
# ambiente iguais), só nas três consultas de leitura abaixo; o resto do git, e o código dos hooks, rodam como antes. O
# `decidir_medido` (os testes de CPU e parede) e o hook por subprocesso não passam por aqui.
GIT_REPETIDO_NO_LOTE = """
import subprocess
rodar_de_verdade, respostas = subprocess.run, {}
def rodar_uma_vez(comando, *args, **como):
    pedido = list(comando[3:]) if isinstance(comando, list) and comando[:2] == ["git", "-C"] else []
    while pedido[:1] == ["-c"]:
        del pedido[:2]
    leitura = pedido == ["remote"] or pedido[:-1] in (["config", "--get"], ["rev-parse", "--verify", "--quiet"])
    if args or not leitura or como.get("input") is not None:
        return rodar_de_verdade(comando, *args, **como)
    chave = (tuple(comando), tuple(sorted(como["env"].items())), como.get("text"))
    if chave not in respostas:
        respostas[chave] = rodar_de_verdade(comando, **como)
    return respostas[chave]
subprocess.run = rodar_uma_vez
"""


class PropriedadesDaVoltaUnica(BaseVoltaUnica, unittest.TestCase):
    DRIVER_DOS_HOOKS = GIT_REPETIDO_NO_LOTE + BaseVoltaUnica.DRIVER_DOS_HOOKS

    def test_propriedade_da_reavaliacao_com_marcador(self):  # (5) da opção B, sobre G1 (RET-LEITURA-HOOK-B e -C)
        """Para todo texto de G1 (com a linha crítica direta e com a sentinela de cada hook), cada hook cujo marcador
        crítico (`CRITICO`) o texto tem roda e dá 2. No corpus, o caso com marcador e reavaliação
        (`REAVALIACAO_DO_TESTE`, fora das formas "não promete") tem a célula 2 (o `test_corpus_nos_dois_hooks` prova o
        código)."""
        _comum, conformidade, parecer = modulos_dos_hooks()
        criticos = {"conformidade": conformidade.CRITICO, "parecer": parecer.CRITICO}
        dados = corpus_da_volta_unica()
        no_corpus = 0
        for caso in dados["casos"]:
            for hook, critico in criticos.items():
                texto = caso.get("comando", "").replace("{CORPO}", dados["corpos"][hook])
                if caso[hook] is not None and not caso.get("nao_promete") and critico.search(texto) \
                        and self.REAVALIACAO_DO_TESTE.search(texto):
                    no_corpus += 1
                    with self.subTest(caso=f"{caso['id']}/{hook}"):
                        self.assertEqual(caso[hook], 2, f"reavaliação com marcador e célula {caso[hook]}: {texto!r}")
        textos = self.textos_de_g1(self.LINHAS_DIRETAS) + self.textos_de_g1(self.SENTINELAS)
        pedidos = [(hook, texto) for _, _, texto, _ in textos for hook, critico in criticos.items()
                   if critico.search(texto)]
        decisoes = self.decisoes_dos_hooks(pedidos)
        for rotulo, dono, texto, _ in textos:
            self.assertRegex(texto, criticos[dono], "o corpo de G1 tem o marcador do hook dele")
            for hook, critico in criticos.items():
                if critico.search(texto):
                    with self.subTest(rotulo=rotulo, hook=hook):
                        self.assertEqual(decisoes[(hook, texto)], 2, f"o {hook} libera {texto!r}")
        self.assertGreaterEqual(no_corpus, 25)
        self.assertGreaterEqual(len(textos), 4000)

    def test_propriedade_do_alfabeto_de_escapes_com_marcador(self):  # item 1 do critério de fim da opção C
        """Com o marcador crítico, toda palavra com `$'` ou `$"` fora de aspas recusa, qualquer que seja o escape. Todo
        texto gerado (`textos_do_alfabeto`) é reconhecido por `reavaliacao`, o reconhecedor que os dois hooks usam, e
        uma amostra dos escapes, em cada posição, dá 2 nos DOIS hooks reais: a propriedade separa os hooks (a mutação que
        tira a recusa de um só deixa essa parte vermelha)."""
        _comum, conformidade, parecer = modulos_dos_hooks()
        criticos = {"conformidade": conformidade.CRITICO, "parecer": parecer.CRITICO}
        todos = self.textos_do_alfabeto(self.LINHAS_DIRETAS)
        self.assertGreaterEqual(len(todos), 40_000)
        for rotulo, hook, texto in todos:
            self.assertRegex(texto, criticos[hook], "o texto tem o marcador do hook dele")
            if _comum.reavaliacao(texto) is None:
                self.fail(f"o reconhecedor libera {rotulo}: {texto!r}")
        amostra = self.ESCAPES_DO_ALFABETO[::9] + ("\\x{65}", "\\x{0000065}", "\\x{65", "\\'", '\\"', "\\$")
        reais = self.textos_do_alfabeto(self.LINHAS_DIRETAS, amostra, ("nenhum",), (("bash", "-c"), ("eval", None)))
        decisoes = self.decisoes_dos_hooks([(hook, texto) for _, hook, texto in reais])
        for rotulo, hook, texto in reais:
            with self.subTest(rotulo=rotulo):
                self.assertEqual(decisoes[(hook, texto)], 2, f"o {hook} libera {texto!r}")
        self.assertGreaterEqual(len(reais), 800)

    def test_reducao_da_palavra_como_o_bash(self):  # item 4 do critério de fim da opção B (proposta caminho-rev9)
        """A redução do hook (`_comum.reduzida`) é a do bash: para cada grafia de G1 de cada palavra de G1 que não usa
        `$'` nem `$"`, e para as bordas, a palavra reduzida é igual à que o `printf '%s'` do bash imprime (`env -i`,
        `HOME` no `$TMPDIR`, sem rede; só o bash, R-CUSTO). A palavra com expansão não se reduz (None: fica no N-HOOK1),
        e a com `$'` ou `$"` fora de aspas é INDECIDIVEL (opção C da revalidação 10). Por último, o teste exaustivo por par
        (`conferir_os_pares_contra_o_bash`)."""
        _comum, _, _ = modulos_dos_hooks()
        bash = shutil.which("bash")
        if not bash:
            self.skipTest("bash ausente")
        todas = [grafia(w) for w in self.PALAVRAS_DE_G1 for grafia in self.GRAFIAS.values()]
        crus = [cru for cru in todas if "$'" not in cru and '$"' not in cru] + list(self.BORDAS_DA_REDUCAO)
        script = "".join(f"printf '%s\\036' {cru}\n" for cru in crus)
        casa = self._pasta_temporaria()
        saida = subprocess.run([bash, "--noprofile", "--norc", "-c", script], env={"HOME": str(casa), "LC_ALL": "C.UTF-8"},
                               cwd=casa, capture_output=True, timeout=30)
        self.assertEqual(saida.returncode, 0, saida.stderr)
        do_bash = saida.stdout.decode("utf-8", "surrogateescape").split("\036")[:-1]
        self.assertEqual(len(do_bash), len(crus))
        for cru, valor in zip(crus, do_bash):
            with self.subTest(cru=cru):
                self.assertEqual(_comum.reduzida(cru), valor)
        for w in self.PALAVRAS_DE_G1:
            for nome, grafia in self.GRAFIAS.items():
                cru = grafia(w)
                if "$'" in cru or '$"' in cru:
                    self.assertIs(_comum.reduzida(cru), _comum.INDECIDIVEL, f"{nome} de {w}")
                else:
                    self.assertEqual(_comum.reduzida(cru), w, f"{nome} de {w}")
        for cru in self.INDECIDIVEIS:
            with self.subTest(indecidivel=cru):
                self.assertIs(_comum.reduzida(cru), _comum.INDECIDIVEL)
        for cru in self.NAO_SE_REDUZEM:
            with self.subTest(cru=cru):
                self.assertIsNone(_comum.reduzida(cru))
        self.assertGreaterEqual(len(crus), 60)
        self.conferir_os_pares_contra_o_bash()

    def test_t_orcamento_por_numero_de_palavras(self):  # item 1 do critério de fim do bloco T (proposta caminho-rev10)
        """Para cada tipo de palavra de `TIPOS_DO_ORCAMENTO` e cada tamanho, os dois hooks reais, com o vigia de
        produção, recusam a chamada com o marcador (código 2, com a regra) dentro dos dois limites de
        `acima_do_orcamento`: o crescimento com o número de palavras e o teto de `TETO_DE_CPU_S`. O texto é
        `: <palavras>; <linha crítica direta>`.

        O custo é a CPU do hook (`MedidaDeCpu`, filhos esperados), e não o relógio (P3 da 0.43.1), comparada com a da
        mesma chamada com metade das palavras; a de mil, que o hook lê inteira, com a chamada sem elas. Só com o teto
        antigo, de 3 s alongados pela carga, o CI lento deu 4,38 s contra 4,2 s sem o diff tocar os hooks.

        O que este teste não pega: o aumento do custo fixo, ou do linear por palavra, que fica abaixo de `TETO_DE_CPU_S`.
        O `test_corpus_nos_dois_hooks` conta parte dele, em subprocessos e passos do interpretador, e não em segundos; o
        trabalho dentro de uma única chamada nativa, abaixo do teto, fica fora dos dois.

        O hook roda com o vigia de decisão largo (o dos testes, `producao=False`): com o de produção, a máquina carregada
        fazia o vigia de 3 s de relógio recusar antes do teto, com outra mensagem. Que o vigia
        recusa antes dos 10 s do Claude Code, com carga, provam os `test_t_vigia_*`."""
        _comum, conformidade, parecer = modulos_dos_hooks()
        montados = self.modelos_montados()
        corpos = corpus_da_volta_unica()["corpos"]
        tamanhos = {"1 mil": 1000, "o teto": _comum.TETO_DE_PALAVRAS, "o teto + 1": _comum.TETO_DE_PALAVRAS + 1,
                    "o teto de caracteres": None}
        pior, crescimento, menores = 0.0, 0.0, {}
        for tipo, (unidade, por_unidade, curta) in self.TIPOS_DO_ORCAMENTO.items():
            for nome, n in tamanhos.items():
                if n is None:
                    palavra, vezes = curta, (_comum.TETO_DE_CARACTERES_DA_CHAMADA - 200) // len(curta)
                else:
                    palavra, vezes = unidade, n // por_unidade
                metade = palavra * (vezes // 2) if n != 1000 else ""
                for hook in ("conformidade", "parecer"):
                    texto, menor = (f": {palavras}; {corpos[hook]}" for palavras in (palavra * vezes, metade))
                    with self.subTest(tipo=tipo, tamanho=nome, hook=hook):
                        codigo, erro, _, cpu = self.decidir_medido(montados, hook, texto, producao=False)
                        pior = max(pior, cpu)
                        self.assertEqual(codigo, 2, f"{codigo}: {erro.strip()}")
                        self.assertRegex(erro, r"^R-[A-Z]+: ")
                        if (hook, menor) not in menores:
                            menores[hook, menor] = self.decidir_medido(montados, hook, menor, producao=False)[3]
                        medidas = [(cpu, menores[hook, menor])]
                        crescimento = max(crescimento, cpu / menores[hook, menor])
                        self.assertIsNone(self.acima_do_orcamento(montados, hook, texto, menor, medidas))
                        if n != 1000:  # `:`, o corpo e as palavras passam de 5 mil: quem recusa é o teto, não a regra do corpo
                            self.assertRegex(erro, "o teto é|linha longa demais")  # o 2.o: o teto antigo do conformidade
        print(f"\n[T] pior CPU de decisão: {pior:.2f} s, maior crescimento: {crescimento:.2f} vezes", file=sys.stderr)

    def test_t_orcamento_reprova_o_custo_quadratico(self):
        """O limite do crescimento não é frouxo: com `CUSTO_QUADRATICO` no hook, a chamada de 20 mil palavras passa dele em
        todas as tomadas; a mesma chamada sem ele cabe."""
        montados = self.modelos_montados()
        critica = corpus_da_volta_unica()["corpos"]["conformidade"]
        texto, menor = (f": {'x ' * n}; {critica}" for n in (20_000, 10_000))
        for antes in ("", CUSTO_QUADRATICO):
            with self.subTest(quadratico=bool(antes)):
                codigo, erro, _, _ = self.decidir_medido(montados, "conformidade", menor, producao=False, antes=antes)
                self.assertEqual(codigo, 2, erro)
                self.assertRegex(erro, "o teto é")
                acima = self.acima_do_orcamento(montados, "conformidade", texto, menor, antes=antes)
                if antes:
                    self.assertRegex(acima or "coube", "^crescimento")
                else:
                    self.assertIsNone(acima)

    def test_t_orcamento_reprova_o_custo_fixo_e_o_linear_acima_do_teto(self):
        """O custo fixo e o linear por palavra acima de `TETO_DE_CPU_S` reprovam só pelo teto: o crescimento não os vê. A
        mesma chamada sem eles cabe, também depois de uma tomada com pico de carga (vale a menor CPU). Uma tomada por
        custo basta: a CPU posta é a mesma em todas."""
        montados = self.modelos_montados()
        critica = corpus_da_volta_unica()["corpos"]["conformidade"]
        texto, menor = (f": {'x ' * n}; {critica}" for n in (20_000, 10_000))
        caro = TETO_DE_CPU_S + 1
        for custo, segundos in (("fixo", caro), ("linear", f"{caro} * len(texto.split()) / 20_000")):
            with self.subTest(custo=custo):
                acima = self.acima_do_orcamento(montados, "conformidade", texto, menor, tomadas=1,
                                                antes=CUSTO_EM_SEGUNDOS.format(segundos=segundos))
                self.assertRegex(acima or "coube", "^teto: ")
        for medidas in ((), ((caro, caro),)):
            with self.subTest(custo="nenhum", medidas=medidas):
                self.assertIsNone(self.acima_do_orcamento(montados, "conformidade", texto, menor, medidas))

    def acima_do_orcamento(self, montados, hook, texto, menor, medidas=(), tomadas=TOMADAS_DO_ORCAMENTO, **como):
        """None se a CPU de `texto` cabe em `CRESCIMENTO_MAXIMO` vezes a de `menor` e em `TETO_DE_CPU_S`; senão, os limites
        passados e as medidas (str). `medidas`: os pares já tomados. O par que não cabe é tomado de novo, até `tomadas`
        pares, e vale a menor CPU de cada lado: o pico de carga sai, e o custo do código fica em todas as tomadas."""
        medidas = list(medidas)
        while True:
            if medidas:
                maior, metade = map(min, zip(*medidas))
                passados = ["crescimento"] * (maior >= CRESCIMENTO_MAXIMO * metade) + ["teto"] * (maior >= TETO_DE_CPU_S)
                if not passados:
                    return None
                if len(medidas) >= tomadas:
                    return (f"{' e '.join(passados)}: {len(texto)} e {len(menor)} caracteres, CPU em s: "
                            + ", ".join(f"{a:.2f}/{b:.2f}" for a, b in medidas))
            medidas.append(tuple(self.decidir_medido(montados, hook, t, producao=False, **como)[3] for t in (texto, menor)))

    def test_t_reconhecedor_da_reavaliacao_e_linear(self):  # item 2 do critério de fim do bloco T
        """`reavaliacao_das_palavras` e `separar_lancadores` sozinhas, com 50 mil palavras, rodam em menos de 2 s de CPU (a
        versão quadrática levava 8,3 s com 10 mil): o limite é do custo, e não da fila da máquina."""
        _comum, _, _ = modulos_dos_hooks()
        casos = {"shell": ["bash"] * 50_000, "shell com opção": ["bash"] * 49_999 + ["-c"], "env": ["env"] * 50_000,
                 "env -S": ["env", "-S", "x"] * 16_000, "não se reduz": [None] * 50_000, "inerte": ["x"] * 50_000,
                 "lançador com valor": ["sudo", "-u"] * 25_000, "env com NOME=valor": ["env", "X=1"] * 25_000}
        for nome, palavras in casos.items():
            with self.subTest(nome=nome), self.limite_de_tempo(5):
                with MedidaDeCpu() as medida:
                    _comum.reavaliacao_das_palavras(palavras)
                    _comum.separar_lancadores([p or "" for p in palavras])
                self.assertLess(medida.cpu, 2.0, f"{nome}: {medida.texto()}")

    def decidir_medido(self, montados, hook, texto, subida=0, producao=True, antes="", **como):
        """(código, stderr, parede do hook, CPU do processo) do hook real sobre `texto`: a parede vem de dentro do lançador
        (sem a subida do interpretador), a CPU, de `MedidaDeCpu`; sem o prazo de 10 s do Claude Code a matar o hook.
        `subida`: segundos de espera antes de o lançador começar, a fila da máquina carregada na subida do interpretador.
        `producao`: o vigia de decisão de produção (3 s); False, o largo dos testes.
        `antes`: código que o lançador roda antes do hook, com o `_comum` já importado."""
        self.assertNotEqual(LANCADOR_MEDIDO, test_hooks.LANCADOR, "o lançador medido tem a medida")
        lancador = trocar(LANCADOR_MEDIDO, "import os, runpy, sys, time", f"import os, runpy, sys, time\ntime.sleep({float(subida)!r})")
        lancador = trocar(lancador, "sys.argv = [sys.argv[2]]", f"{antes}\nsys.argv = [sys.argv[2]]")
        raiz, entrada, proc = montados[hook]
        entrada = json.loads(json.dumps(entrada))
        entrada["tool_input"]["command"] = texto
        medida = Path(tempfile.mkdtemp(prefix="forge-medida-")) / "parede"
        self.addCleanup(shutil.rmtree, medida.parent, ignore_errors=True)
        extra = {"FORGE_NPROC": "8", "FORGE_MEDIDA_DO_HOOK": str(medida)}
        with mock.patch.object(test_hooks, "LANCADOR", lancador), MedidaDeCpu() as gasto:
            r = test_hooks.rodar(hook, entrada, raiz, proc, extra, producao=producao, **como)
        return r.returncode, r.stderr, float(medida.read_text(encoding="utf-8")), gasto.cpu

    def test_a_subida_lenta_do_interpretador_nao_conta_na_parede_do_hook(self):  # L31: load alto, o teste passa
        """Com 4 s de espera antes do lançador (a máquina carregada), a chamada inteira passa de 4 s e a parede só do hook
        não: o teto de 10 s e o vigia de 3 s seguem os de produção, medidos de dentro."""
        montados = self.modelos_montados()
        inicio = time.monotonic()
        codigo, erro, parede, _ = self.decidir_medido(montados, "conformidade", "git push origin feature/x", subida=4)
        total = time.monotonic() - inicio
        self.assertEqual(codigo, 0, erro)
        self.assertGreater(total, 4)
        self.assertLess(parede, total - 3.5, "a espera da subida fica fora da parede do hook")

    def test_t_vigia_de_prazo_recusa_com_marcador_e_libera_sem(self):  # item 3 do critério de fim do bloco T
        """Um passo lento injetado (`lancador(lento=True)`: o 2.o `Hook.campo`, depois do marcador, dorme 60 s) faz os dois hooks
        recusarem a chamada com o marcador antes de 10 s, com a regra do hook (R-CONFORMIDADE, R-REVIEW), e também a sem
        marcador (VIGIA-PRAZO-TRAVA, decisão do dono de 24/11: o prazo vencido numa trava recusa com ou sem o marcador; o
        nome do teste é o antigo, citado em tests/mutantes/). Sem o passo lento, a mesma chamada com marcador passa: o que
        recusa é o vigia, e é por construção, para qualquer passo lento, e não só para os que o teste 1 gera."""
        montados = self.modelos_montados()
        linhas = {"conformidade": ("git push origin feature/x", "R-CONFORMIDADE"),
                  "parecer": ("gh pr create --draft --base develop --title x --body y", "R-REVIEW")}
        for hook, (critica, regra) in linhas.items():
            with self.subTest(hook=hook, caso="sem passo lento"):
                self.assertEqual(self.decidir_medido(montados, hook, critica)[0], 0)
            with self.subTest(hook=hook, caso="com marcador"):
                codigo, erro, segundos, cpu = self.decidir_medido(montados, hook, critica, lento=True)
                self.assertEqual(codigo, 2, erro)
                self.assertRegex(erro, f"^{regra}: ")
                self.assertGreater(segundos, 2.5, "o vigia vence aos 3 s")
                self.assertLess(segundos, PRAZO_DO_CLAUDE_CODE_S)
                self.assertLess(cpu, PRAZO_DO_CLAUDE_CODE_S / 2, "o passo lento dorme: o vigia não gasta CPU")
            with self.subTest(hook=hook, caso="sem marcador"):
                codigo, erro, segundos, _ = self.decidir_medido(montados, hook, "echo oi", lento=True)
                self.assertEqual(codigo, 2, erro)
                self.assertRegex(erro, f"^{regra}: o hook não decidiu")
                self.assertLess(segundos, PRAZO_DO_CLAUDE_CODE_S)

    def test_t_vigia_cobre_a_busca_do_proprio_marcador(self):
        """O marcador é um regex com `.*`, e o texto de propósito o faz levar mais de 10 s (`pr pr … api`). O vigia o
        interrompe, e o marcador desconhecido vale como marcado: recusa, em vez de o timeout liberar a chamada."""
        montados = self.modelos_montados()
        textos = {"parecer": "pr " * 20_000 + "api", "conformidade": "git " * 20_000 + "--no-verify"}
        for hook, texto in textos.items():
            with self.subTest(hook=hook):
                codigo, erro, segundos, cpu = self.decidir_medido(montados, hook, texto)
                self.assertEqual(codigo, 2, erro)
                self.assertLess(segundos, PRAZO_DO_CLAUDE_CODE_S)
                self.assertLess(cpu, PRAZO_DO_CLAUDE_CODE_S / 2, "a busca interrompida gasta CPU até o vigia, e não além")




    def test_propriedade_do_alfabeto_de_opcoes_do_lancador(self):  # item 1 do critério de fim da opção A (caminho-rev12)
        """Com o marcador crítico, toda palavra com `-` fora da tabela de um lançador, antes do comando, recusa. Todo
        texto do alfabeto (`textos_do_alfabeto_de_opcoes`, os 12 lançadores) com a palavra fora da tabela é reconhecido
        por `reavaliacao`, o reconhecedor que os dois hooks usam; uma amostra dá 2 nos DOIS hooks reais, e toda palavra
        da tabela, antes do `git push` da sentinela, dá 2 no `conformidade` pela regra específica (R-MAIN). A palavra da
        tabela antes do `gh pr merge` sai 0 no `parecer`, que não pula lançador (A3 da segurança na revalidação 12,
        cartão R5A-COP, fora desta volta)."""
        _comum, conformidade, parecer = modulos_dos_hooks()
        criticos = {"conformidade": conformidade.CRITICO, "parecer": parecer.CRITICO}
        self.assertEqual(set(_comum.LANCADORES), {"env", "sudo", "command", "nohup", "time", "exec", "builtin", "nice",
                                                  "setsid", "stdbuf", "timeout", "xargs"})
        todos = self.textos_do_alfabeto_de_opcoes(_comum.LANCADORES, self.SENTINELAS)
        fora = [t for t in todos if not t[3]]
        self.assertGreaterEqual(len(fora), 150_000)
        for rotulo, _, _, _, hook, texto in fora:
            self.assertRegex(texto, criticos[hook], "o texto tem o marcador do hook dele")
            if _comum.reavaliacao(texto) is None:
                self.fail(f"o reconhecedor libera {rotulo}: {texto!r}")
        amostra = self.textos_do_alfabeto_de_opcoes(_comum.LANCADORES, self.SENTINELAS, amostra=199)
        reais = [t for t in amostra if not t[3]]
        explicitas = {(nome, o) for nome, tabela in _comum.LANCADORES.items() for grupo in ("booleanas", "com_valor")
                      for o in tabela.get(grupo, ())} | {(nome, "--") for nome in _comum.LANCADORES}
        na_amostra = set(amostra)
        da_tabela = list(dict.fromkeys(t for t in todos if t[3] and t[4] == "conformidade"
                                       and ((t[1], t[2]) in explicitas or t in na_amostra)))
        self.assertGreaterEqual(len(da_tabela), 200)
        pedidos = [(hook, texto) for _, _, _, _, _, texto in reais for hook, critico in criticos.items()
                   if critico.search(texto)]
        pedidos += [(hook, texto) for _, _, _, _, hook, texto in da_tabela]
        decisoes = self.decisoes_dos_hooks(pedidos)
        for rotulo, _, _, _, _, texto in reais:
            for hook, critico in criticos.items():
                if critico.search(texto):
                    with self.subTest(rotulo=rotulo, hook=hook):
                        self.assertEqual(decisoes[(hook, texto)], 2, f"o {hook} libera {texto!r}")
        for rotulo, _, _, _, hook, texto in da_tabela:
            with self.subTest(rotulo=rotulo, hook=hook):
                self.assertEqual(decisoes[(hook, texto)], 2, f"o {hook} libera {texto!r}, com a palavra da tabela")
        self.assertGreaterEqual(len(reais), 800)


class VigiaAgentesPesado(unittest.TestCase):
    """VIGIA-AGENTES-PESADO (E172.3, decisão do dono de 24/11): o `agentes` também recusa quando o vigia de prazo vence,
    sem marcador crítico, no PreToolUse (no projeto e no clone do Forge), e só registra nos outros eventos. Os casos são
    as fixtures cuja descrição abre com o cartão; o prazo vencido é forçado no processo do hook (`forcar`). O `pesado`
    saiu do vigia (E14.588, dono 29/11, opção 1b): ele nunca recusa, e o teto da espera fica abaixo do timeout."""
    executar_em_lote = test_hooks.Hooks.executar_em_lote
    executar_fixture = test_hooks.Hooks.executar_fixture
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria
    depende_de_pid_ou_trava = staticmethod(test_hooks.Hooks.depende_de_pid_ou_trava)

    def test_fixtures_do_vigia_agentes_pesado(self):
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in map(test_hooks.Fixture, sorted(test_hooks.FIXTURES.glob("*/*.json")))
                if f.dados.get("descricao", "").startswith("VIGIA-AGENTES-PESADO")]
        self.assertGreaterEqual(len(lote), 3, "as fixtures do vigia no hook agentes")
        self.assertEqual({f.hook for _, f in lote}, {"agentes"})
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_prazo_do_hook_pelo_relogio_falso(self):
        """O `executar` arma o vigia com o `prazo_do_hook` de cada um (e não com os 3 s comuns): o passo que dorme até
        perto do prazo libera; o que chega nele recusa com R-TETO e o prazo do hook no texto; a saída desarma."""
        _comum, _, _ = modulos_dos_hooks()
        import agentes
        raiz = Path(tempfile.mkdtemp(prefix="forge-vigia-ap-"))
        self.addCleanup(shutil.rmtree, raiz, ignore_errors=True)
        subprocess.run(["git", "init", "-q", "-b", "develop", str(raiz)], check=True, stdin=subprocess.DEVNULL,
                       env=sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(raiz)}))
        (raiz / ".forge").mkdir()
        (raiz / ".forge" / "versao").write_text("0.0.0\n", encoding="utf-8")
        ambiente = {k: v for k, v in os.environ.items() if k != "FORGE_GUARDA_ABERTA"}
        for modulo in (agentes,):
            prazo = modulo.PRAZO_DO_HOOK_S
            for passo, codigo in ((prazo - 0.1, 0), (prazo, 2)):
                with self.subTest(hook=modulo.__name__, passo=passo):
                    relogio = test_hooks.RelogioFalso(_comum.PrazoVencido)
                    entrada = {"hook_event_name": "PreToolUse", "cwd": str(raiz)}
                    with mock.patch.dict(os.environ, {**ambiente, "CLAUDE_PROJECT_DIR": str(raiz)}, clear=True), \
                            mock.patch("sys.stdin", io.StringIO(json.dumps(entrada))), \
                            contextlib.redirect_stderr(io.StringIO()) as erro, self.assertRaises(SystemExit) as saida:
                        _comum.executar(modulo.__name__, lambda hook, s=passo: relogio.dormir(s), clone_do_forge=True,
                                        regra_do_prazo="R-TETO", prazo_do_hook=prazo, relogio=relogio, armar=relogio.armar)
                    self.assertEqual(saida.exception.code, codigo, erro.getvalue())
                    sessao = [_comum.PRAZO_DA_SESSAO_S, 0] * 2 if codigo else []  # E7.23: a sessão e o registro (E7.27)
                    self.assertEqual(relogio.armados, [prazo, 0, *sessao])
                    if codigo:
                        self.assertRegex(erro.getvalue(), f"^R-TETO: o hook não decidiu em {prazo:g} s ")

    def test_prazo_de_cada_hook_abaixo_do_timeout_do_hooks_json(self):
        """O prazo do vigia do `agentes` passa do prazo comum e fica abaixo do menor `timeout` do PreToolUse dele no
        hooks.json, com folga de 2 s: senão o Claude Code mata o hook e libera a ação. O `pesado` não arma o vigia
        (E14.588): o teto da espera na fila fica abaixo do timeout, para a tarefa seguir pelo hook, com o aviso."""
        _comum, _, _ = modulos_dos_hooks()
        import agentes
        import pesado
        d = json.loads((test_hooks.HOOKS / "hooks.json").read_text(encoding="utf-8"))
        for modulo, piso, prazo in ((agentes, _comum.PRAZO_DA_DECISAO_S, agentes.PRAZO_DO_HOOK_S), (pesado, 0, pesado.ESPERA_S)):
            limites = [h["timeout"] for g in d["hooks"]["PreToolUse"] for h in g["hooks"]
                       if any(a.endswith(f"/hooks/{modulo.__name__}.py") for a in h.get("args", []))]
            with self.subTest(hook=modulo.__name__):
                self.assertTrue(limites, f"o {modulo.__name__}.py no PreToolUse do hooks.json")
                self.assertGreater(prazo, piso)
                self.assertLessEqual(prazo, min(limites) - 2)
        self.assertFalse(hasattr(pesado, "PRAZO_DO_HOOK_S"), "o pesado sem vigia de prazo: ele nunca recusa")


if __name__ == "__main__":
    unittest.main()
