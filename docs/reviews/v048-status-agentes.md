---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-status-agentes
commit: 626633305b85229e24a94cea046c14f40d5d568f
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.897, PR #1081, forge-status --agentes; item E14.832, AGENTE-ENCERRA-NA-ENTREGA a)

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
- A1 (bloqueante) bin/forge-status:184 · vivo com `desde` Infinity, 1e999 ou inteiro de 400 dígitos passa no `vigentes` e quebra `idade` (linha 162) fora do try: traceback e rc 1, contra a docstring (ilegível vira linha, sai 0). Sugestão: `caiu_em_finito` nos vivos dentro do try, levantando `EstadoIlegivel`, e teste.
- A2 (recomendado) tests/test_forge_status.py:68 · as constantes `VIVO`..`VELHO` vêm grudadas no último método de `Status`, sem as duas linhas em branco; parecem parte da classe à leitura. Separar com duas linhas em branco.

## Sondas
- S1 · `agentes.json` `{"agentes":[{"id":"a1111111111111111","tipo":"forge:qa","desde":Infinity}]}` e `forge-status --agentes --raiz <projeto>` · espera: uma linha `agentes: registro ilegível (...)`, rc 0 · obtido: rc 1, `ValueError: cannot convert float NaN to integer`
- S2 · o mesmo com `"desde":` 1 seguido de 400 zeros · espera: uma linha `agentes: registro ilegível (...)`, rc 0 · obtido: rc 1, `OverflowError: int too large to convert to float`

## Parecer
Reprovado pelo A1: defeito provado contra o contrato que a própria entrega escreve na docstring de uso (linhas 7 a 11 de `bin/forge-status`). A correção é pequena: tratar o `desde` não finito dos vivos como o hook já trata o dos autores e das lápides, dentro do `try`, com um teste do ramo e o mutante dele. O A2 é de legibilidade e não devolve. O resto do item (fonte única, só leitura, controle de caracteres, mutantes) está correto.
