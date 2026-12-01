---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-status-agentes
commit: 6187b416de4f01f69d81d61e0fb004c358838b9d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.897, PR #1081, forge-status --agentes; item E14.832, AGENTE-ENCERRA-NA-ENTREGA a)

## Rodada 2 (revalidação delta, volta 1, head 6187b416; E14.918)
Delta lido: `forge-check parecer delta docs/reviews/v048-status-agentes.md`, intervalo `62663330..6187b416` (commit 6187b416): `bin/forge-status`, `tests/test_forge_status.py` e `tests/mutantes/v048-status-agentes-2.json`. Cópia própria `wt/v048-status-agentes-tech-lead-3` por `forge-copia clone ... --revisao --origem /workspaces/Forge`.
- ci: 6187b416de4f01f69d81d61e0fb004c358838b9d verde
- CI lido em `gh pr checks 1081` (run 46561013486): suíte partes 1 a 5, teto de pulados, instalação, bateria passos, pareceres, python 3.14 e verificações longas, catraca e catraca (conferência) verdes; `bateria` espera o parecer.
- Afetados (local): `python3 -m unittest tests.test_forge_status`, 11 testes OK.
- Mutantes: `bin/forge-mutante --processos 1 tests/mutantes/v048-status-agentes-2.json`: M7 a M13 morreram (M12 na linha 176, M13 na 181). `--cobertura --base 62663330`: a guarda nova (linha 176) coberta pelo M12.
- A1: os vivos passam por `agentes.caiu_em_finito` (o mesmo filtro do hook para `autores` e `lapides`) dentro do `try`, levantando `EstadoIlegivel`; a montagem das linhas entrou no `try`, e o `id` lista (TypeError no conjunto) também vira linha. O teste novo cobre S1 (Infinity), S2 (inteiro de 400 dígitos) e o id lista: uma linha `agentes: registro ilegível (...)`, saída 0.
- A2: duas linhas em branco antes das constantes.

## Rodada 1 (completa, head 62663330)
Diff lido: `e83f6403..62663330` (commits 0ac8a7d4, 39efa07f, 62663330): `bin/forge-status`, `tests/test_forge_status.py`, `tests/mutantes/v048-status-agentes.json`, `-2.json` e `changelog.d/v048-status-agentes.md`. Cópia própria `wt/v048-status-agentes-tech-lead-2` por `forge-copia clone ... --revisao --origem /workspaces/Forge`, no 62663330.
- ci: 626633305b85229e24a94cea046c14f40d5d568f verde
- CI lido em `gh pr checks 1081` (run 46553375975): suíte partes 1 a 5, teto de pulados, instalação, bateria passos, python 3.14 e verificações longas, catraca e catraca (conferência) verdes; `bateria` espera o parecer.
- Afetados (local): `python3 -m unittest tests.test_forge_status`, 10 testes OK.
- Mutantes refeitos por mim (R-PROVA): `bin/forge-mutante --processos 1` nas duas specs: M1 a M11 morreram. `--cobertura --base e83f6403`: toda condição mudada do diff declarada. Sem shell no diff.
- Tamanho (H1): 44 linhas em `bin/forge-status`, contando a docstring de uso; um comportamento (listar vivos e parados), abaixo do teto.

## O que conferi
- **Fonte única:** o `--agentes` reusa do hook `agentes` o arquivo (`arquivo_de_estado`), o prazo (`Hook.expira_s`, o `expiracao_horas` do projeto) e os filtros (`vigentes`, `autores_vigentes`, `lapides_vigentes`, `textos`); nada duplicado à mão. O parado que voltou a rodar conta só como vivo (M4).
- **Só leitura:** nenhuma gravação no registro; a baixa fica com o hook, como a docstring diz.
- **Caractere de controle:** cada linha passa por `sem_controle` e é cortada em 300.
- **Testes:** subprocesso com `-I` e o ambiente de `sem_git_herdado`; cada guarda tem teste do ramo de falha e mutante que morre.
- **Contrato do erro:** a docstring de uso promete, para registro ilegível, uma linha `agentes:` com o motivo e saída 0. O `desde` não finito ou enorme de um agente vivo passa pelo `vigentes` do hook (o `dentro_do_prazo` dá verdadeiro para `-inf` e a exceção do inteiro enorme mantém o registro) e quebra o `idade` fora do `try`: traceback e saída 1 (A1, S1 e S2). Para `autores` e `lapides` o hook já levanta `EstadoIlegivel` com o `desde` não finito, e o `--agentes` o converte em linha; só os vivos ficaram de fora.

## Achados
- A1 (bloqueante) bin/forge-status:176 · resolvido na rodada 2 (`caiu_em_finito` nos vivos dentro do try, teste e M12). Rodada 1: vivo com `desde` Infinity, 1e999 ou inteiro de 400 dígitos passava no `vigentes` e quebrava `idade` fora do try: traceback e rc 1, contra a docstring (ilegível vira linha, sai 0).
- A2 (recomendado) tests/test_forge_status.py:68 · resolvido na rodada 2. Rodada 1: as constantes `VIVO`..`VELHO` vêm grudadas no último método de `Status`, sem as duas linhas em branco; parecem parte da classe à leitura. Separar com duas linhas em branco.

## Sondas
- S1 · `agentes.json` `{"agentes":[{"id":"a1111111111111111","tipo":"forge:qa","desde":Infinity}]}` e `forge-status --agentes --raiz <projeto>` · espera: uma linha `agentes: registro ilegível (...)`, rc 0 · obtido: rc 1, `ValueError: cannot convert float NaN to integer`
- S2 · o mesmo com `"desde":` 1 seguido de 400 zeros · espera: uma linha `agentes: registro ilegível (...)`, rc 0 · obtido: rc 1, `OverflowError: int too large to convert to float`

## Parecer
Rodada 2: aprovado. O A1 está corrigido como sugerido, com teste do ramo de falha e os mutantes M12 e M13, que morrem; o A2 também. Nada novo no delta.

Rodada 1: reprovado pelo A1: defeito provado contra o contrato que a própria entrega escreve na docstring de uso (linhas 7 a 11 de `bin/forge-status`). A correção é pequena: tratar o `desde` não finito dos vivos como o hook já trata o dos autores e das lápides, dentro do `try`, com um teste do ramo e o mutante dele. O A2 é de legibilidade e não devolve. O resto do item (fonte única, só leitura, controle de caracteres, mutantes) está correto.
