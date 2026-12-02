---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-f5-tamanho-resto
commit: bef1b4b70a0ace6ed2cf6c66304a0e1311bca3ed
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1122, F5: limite de 150 linhas na catraca do texto do PR, E14.1215)

Escopo: só o diff `e0e251db...bef1b4b7` (5 arquivos). ci: `gh pr checks 1122` no head bef1b4b7: 23 pass, 5 skipping, 2 pending (`bateria (espera parecer)` e `catraca (espera rótulo)`, esperas de parecer e de rótulo do dono, sem falha).

## Gatilhos
Gatilhos: controle protegido da fábrica (`tests/catraca.py`, modo `pr-texto` do check exigido `Catraca/catraca`).

## Achados

## Sondas

## Detalhe dos achados
Sem achado no diff. Conferências pedidas:

1. **Só aperta, nada afrouxa.** `tests/catraca.py:2475-2476` mantém `violacoes_do_texto` e `violacoes_do_t1` e soma `violacoes_do_tamanho`; nenhuma regra, invariante ou teste sai (o diff só acrescenta; `tests/test_catraca.py` só ganha a classe `TamanhoNoTextoDoPr`). O rótulo `afrouxa-regra` não libera o `pr-texto` (a liberação em `_main` vale só no modo `regras`). O workflow roda a catraca e o `bin/forge-check` da base (`.github/workflows/catraca.yml:47-67`): o PR não muda a própria conta, nem a classificação `e_codigo`, nem o teto; arquivo de código com `-diff`/binário no `.gitattributes` do head conta 151 (falha fechada já existente, `bin/forge_tamanho.py:26-37`).
2. **Falha fechada.** git que não lê o numstat levanta `ErroDeGit` (`tests/catraca.py:2125-2126`, rc 1; teste `test_git_que_falha_vira_erro_de_git`, mutante M3); a segunda leitura em `tamanho_na_abertura` falhando devolve recusa; o `next(...)` sem linha (`tests/catraca.py:2134`) e o `int()` de número com mais de 4300 dígitos (ValueError, sondado) sobem exceção não tratada, rc 1: vermelho. Os 7 testes da classe nova passam localmente.
3. **Forjar `teto: excedido, <n>, <motivo>`.** O diff não muda o reconhecimento da linha: usa `LINHA_DE_MOTIVO`/`tem_motivo` de `bin/forge_tamanho.py:15,47-50`, fora do delta. Pela decisão do dono, o motivo é texto do tech-lead e a ferramenta só exige `<n>` maior ou igual ao medido e um caractere não branco; quem escreve o corpo passa com `teto: excedido, 9999 linhas, .`. Sondado também: a linha dentro de `<!-- ... -->` vale e some do corpo renderizado (só o log do CI a mostra, pela impressão nova em `tests/catraca.py:2135`); `> teto: ...` não vale. Caminho: o autor do PR (agente) esconde a exceção de quem lê o PR no GitHub. Severidade baixa: o tamanho do diff segue visível no review, o tech-lead mescla e a main é do usuário. Fora do delta (G1.2), vira cartão, não achado deste PR.

Cartão (dono: `developer-backend`/autor do F5, esforço P): em `bin/forge_tamanho.py:15`, não aceitar a linha dentro de comentário HTML (descartar o trecho `<!-- ... -->` do corpo antes de casar) e exigir motivo com tamanho mínimo, como `MINIMO_SECAO` em `tests/catraca.py`; teste com as duas entradas sondadas.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do diff, sondas locais em `tem_motivo`/`recusa_de_abertura`, `python3 -m unittest tests.test_catraca.TamanhoNoTextoDoPr`. Varreduras de segredo e de workflow não se aplicam ao diff (sem workflow nem credencial tocados).
