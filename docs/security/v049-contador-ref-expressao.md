---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-contador-ref-expressao
commit: c8bfcbf1b58a4217958db1df4c2005c986119fb9
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (E1.3137, PR 1626, contador com --ref expressão)

- ci: c8bfcbf1b58a4217958db1df4c2005c986119fb9 verde

Run CI 50671861497 no sha revisado: suíte 10/10, instalação, mutação (lista e specs do diff), teto de pulados, bateria (passos, pareceres, verificações longas) e árvore provada, todos `success`; Catraca 50671861555 `success`.

## Gatilhos
Gatilhos: classe C (sensível da catraca: `bin/forge-contador`); todo PR fora da promoção pede os três pareceres (E14.727).

## Afrouxamento
Afrouxamento real: não. O diff (`bin/forge-contador`, `changelog.d/v049-contador-ref-expressao.md`, `tests/mutantes/v049-contador-ref-expressao.json`, `tests/test_forge_contador_ref_expressao.py`) não toca nenhum caminho de `PROTEGIDOS` de `tests/catraca.py:48`, nem `tests/config.json`, `docs/regras/`, `.githooks/` ou hook; não remove teste nem asserção (o módulo de teste é novo). `python3 tests/catraca.py --modo regras --base 034ce1de --head c8bfcbf1` na minha cópia, sem rótulo: rc=0, nenhuma violação. O rótulo `afrouxa-regra` do PR não cobre regra afrouxada; ele é do dono e não peço a retirada.

## Análise
- `bin/forge-contador:76-80` (`conferir_ref`): a nova guarda só acrescenta uma linha ao stderr e retorna antes da comparação com a `origin`, que para ref sem nome simbólico nunca casava (`refs/remotes/origin/` vazio). O stdout (a contagem) e o rc não mudam; nenhum caminho deixa de errar: ref inexistente segue rc=2 no `rev-parse --verify` da linha 73, antes da guarda.
- Entrada: `--ref` é argumento local do operador; o `git` roda por lista de argumentos sem shell (`bin/forge-contador:35-44`), sem rede nova, sem escrita, sem segredo. A ref ecoada no stderr é a que o próprio operador passou.
- A exceção do sha (`sha.startswith(ref.lower())`) só casa entrada hexadecimal que já resolveu para aquele commit; não abre desvio: no pior caso uma ref que não é sha segue o caminho antigo (sem aviso), o comportamento da base.
- Sondas na minha cópia, repositório descartável no scratchpad: `HEAD` sem aviso (dá ramo); `develop~0` e `HEAD@{0}` com o aviso novo e `0.1.1: 1 de 20`; `--all` e `-c` recusados pelo argparse; `../x` e `develop;id` rc=2 com `Needed a single revision`, sem execução.
- Teste novo: `python3 -m unittest tests.test_forge_contador_ref_expressao` na cópia: 5 testes, OK. Mutantes em `tests/mutantes/v049-contador-ref-expressao.json` cobrem a linha de guarda (`bin/forge-contador:76`) nas quatro trocas; o job de mutação do diff saiu verde no sha.

## Detalhe dos achados
Sem achado de segurança. A recomendação de texto da ajuda (`bin/forge-contador:7`) é do review do `tech-lead`, não de segurança.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `tests/catraca.py --modo regras`, o teste novo e sondas locais. Varredura de segredo e de dependências não se aplica (diff sem dependência nova nem credencial).
