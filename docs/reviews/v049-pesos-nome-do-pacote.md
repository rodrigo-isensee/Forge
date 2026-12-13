---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pesos-nome-do-pacote
commit: 5d59c8d952387a1b9bd3c7c63c6c5d0bffe8e649
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (E1.1658), PR 1419, pesos-do-ci casa o módulo de pacote anotado pelo último nome

## Rodada 1 (E1.1658, head 5d59c8d9)
Escopo: diff `c47babc8..5d59c8d9`, 2 commits: `1b5d1b9b` (E1.1648: `scripts/pesos-do-ci.py` +15/-4, `tests/test_pesos_do_ci.py` +18, a spec `tests/mutantes/v049-pesos-nome-do-pacote.json` com seis mutantes e o fragmento `changelog.d/v049-pesos-nome-do-pacote.md`) e `5d59c8d9` (E1.1672: só o `de`/`para` do mutante da guarda "unidade tem de existir no plano" em `tests/mutantes/v047-ci-rapido-2.json`, realinhado à linha nova, AR-12 tratado pelo autor). Sem parecer anterior (`forge-check parecer delta` não acha o arquivo): rodada completa.

- ci: 5d59c8d952387a1b9bd3c7c63c6c5d0bffe8e649 verde
  - Run 49029593270 (head 5d59c8d9): suíte 1 a 10, verificações longas, passos, instalação, python 3.14, teto de pulados, árvore provada e `bateria (suíte verde, falta parecer)` todos `pass`; `catraca (conferência)` `pass`. Pendente só `bateria (espera parecer)`.
- Classe: `forge-check classe` dá `C` (sensível da catraca: `scripts/pesos-do-ci.py`); portões review, QA e segurança no mesmo head.
- Tamanho (H1): +15/-4 linhas de código em `scripts/pesos-do-ci.py`, dentro do teto; um comportamento só, e a mudança fica em `nome_no_plano` e no uso dela em `ler_anotacao`, como o brief pede.
- Teste novo, vermelho na base e verde no head: com o `scripts/pesos-do-ci.py` da base, `test_modulo_de_pacote_anotado_pelo_ultimo_nome_casa_com_o_do_plano` falha em `'1 conjunto(s) completo(s)' not found in '1 execução(ões) válida(s) da develop, 0 conjunto(s) completo(s) de pernas'`; no head, `python3 -m unittest tests.test_pesos_do_ci` dá `Ran 33 tests`, `OK`.
- Mutantes: o `bin/forge-mutante` recusou pela carga da máquina (`load1/nproc 1.00 no teto 0.75 ... Nada foi executado`); matei à mão, aplicando o `de`/`para` de cada mutante da spec e rodando os testes dela: os seis da spec mortos, e o realinhado da `v047-ci-rapido-2.json` (guarda em `scripts/pesos-do-ci.py:152`) também morto. `forge-mutante --cobertura --base c47babc8` dá todas as guardas do diff cobertas (`:127`, `:130`, `:131`, `:152`, `:153`).
- Leitura:
  - Ordem certa: o alfabeto (`UNIDADE.fullmatch`) vem antes do casamento, o nome exato do plano vale antes do último nome, e o último nome só casa com módulo de pacote: candidato com qualquer componente anterior começando por `test` (classe ou teste de um módulo) fica fora. Dois donos não casam.
  - Falha fechada preservada: unidade fora do alfabeto ou sem dono no plano devolve `None` para a anotação inteira; o teste prova classe, teste e nome sem dono pelo último nome, dois donos, nome exato primeiro e alfabeto antes do plano.
  - A saída sai do `isinstance(nome, str)`: a chave de objeto JSON é sempre texto, e a nota no código diz isso; sem perda de guarda.
  - A amostra entra com o nome do plano (`saida[unidade]`), o que o `coletar` e o `juntar` esperam; docstring do módulo atualizada.
  - Custo: o casamento percorre o plano só quando o nome exato falha, por unidade anotada; desprezível no tamanho do plano.
- Itens do Entregar: E1.1648 no `1b5d1b9b` e a volta do CI E1.1672 no `5d59c8d9`, ambos com commit.

## Achados
- A1 (recomendado) scripts/pesos-do-ci.py:155 · a mesma anotação com `test_x` e `evals.test_x` grava as duas no mesmo `saida[unidade]` e a última vence em silêncio (sonda: `{'evals.test_x': 5.0}`); o filho não emite os dois, mas a falha fechada pede descartar a anotação com unidade repetida.

## Sondas

## Parecer
Aprovado no head 5d59c8d9: a correção faz o módulo de pacote anotado pelo último nome casar com o do plano só quando há dono único, sem afrouxar o descarte da anotação fora do alfabeto ou do plano; teste vermelho na base e verde no head, os seis mutantes da spec e o realinhado mortos à mão (o `forge-mutante` recusou pela carga) e CI do head verde. O A1 é recomendado e vai às ideias depois do merge.
