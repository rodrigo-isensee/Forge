---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-guarda-mutante
commit: cbd9a88b1d131c98f733192c1a974dc45d1c5898
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1259, E1.587)

Escopo: `tests/catraca.py` (`guardas_do_diff`, comentário MUTANTES-SPEC-HOOKS), `tests/test_catraca.py` (1 teste), `tests/mutantes/v049-catraca-guarda-mutante.json` (GM-M1) e o fragmento do changelog, de `d2dd4dd2` a `cbd9a88b`.

## Gatilhos
Gatilhos: controle do Forge (catraca, protegido; regra MUTANTES-SPEC-HOOKS do R-QA).

- ci: cbd9a88b1d131c98f733192c1a974dc45d1c5898 verde
- Check-runs do próprio `cbd9a88b`: suíte partes 1 a 10, baterias (pareceres, passos, 3.14, verificações longas), instalação, teto de pulados e catraca (conferência) em success; só os checks de espera (parecer, rótulo) pendentes, como esperado.

## Conferência
- Só aperta: o predicado novo (`tests/catraca.py:1147`) é o antigo com um `or` a mais, `a.startswith(PROTEGIDOS) or not TESTE`; o conjunto de arquivos analisados só cresce, nunca encolhe. Sonda local do predicado antes/depois sobre `tests/catraca.py`, `tests/neutralidade.py`, `tests/catraca.py.old`, `tests/catraca_aux.py`, `tests/test_catraca.py`, `tests/apoio_x.py`, `Tests/catraca.py`, `./tests/catraca.py`, `tests//catraca.py`, `hooks/tests/x.py`, `.githooks/test_x.py`, `tests/catraca.pyc` e `hooks/conformidade.py`: nenhum nome passa de dentro para fora; entram os dois protegidos de `tests/` e casamentos por prefixo (`.old`, `.pyc`, `.githooks/test_*`), que o `e_python` (`:1127`) descarta quando não são Python ou que só pedem mutante a mais. Grafias alternativas (`./`, `//`, maiúscula) não chegam: os nomes vêm do `git diff`, já normalizados e sensíveis a caixa.
- Entrada forjada: a única entrada é a lista de caminhos do diff e a spec de `tests/mutantes/`; a spec continua validada por `_specs_do_diff` (inalterado) e o mutante declarado é executado pelo CI, não confiado. Spec forjada que declara mutante sem teste que o mate cai na execução da mutação, fora deste delta.
- Leitura que falha: `forge-check` que não carrega segue falha fechada (`:1145`, inalterado); para os protegidos (`*.py`) o `e_python` decide pela extensão, sem leitura; falha do `git diff` em `_hunks` segue o caminho já existente (`ErroDeGit`).
- Estado do GitHub mentindo: não se aplica; a função lê só o repositório local, sem API. O CI roda a catraca da base (`.github/workflows/catraca.yml:60-63`), então este PR não se confere com o próprio código; mesmo assim traz o GM-M1 para a linha mudada.
- Ataques do corpo do PR: 1 e 2 conferidos pelo `GuardasDosHooks.test_guarda_do_protegido_em_tests_entra_na_regra`, que rodei vermelho com o `tests/catraca.py` da base e verde no head; 3 pelo teste preexistente de `tests/test_hooks_x.py` (classe `GuardasDosHooks`, 16 testes OK no head); 4 depende do E1.223 (PR 1187), fora deste delta, sem mudança aqui; 5 confirmado pela sonda acima; 6 confirmado no workflow.
- Resíduo sem caminho realista: um módulo novo como `tests/catraca_aux.py` (classe C por `TESTE_DE_CONTROLE`) segue fora da regra, mas só entra em vigor se `tests/catraca.py` o carregar, o que muda o protegido (rótulo do dono e esta mesma regra). Não é achado.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, sonda do predicado antes/depois, o teste novo na base e no head e a classe `GuardasDosHooks`; sem varredura de segredo (o diff não traz configuração nem credencial). Mutantes e suíte completa não rodados aqui (brief; ficam no CI).
