---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-mover-funcao
commit: a1d4a00f75a2cdc37521606e98153fb6a98c5ae7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, o arquivar-historico muda de arquivo (PR 2051, E900.1475)

## Rodada anterior: reprovado no head `eeb9d20c707959ec20c95962dadefc6c273ef951`
Aquele parecer não foi enviado; o que ele dizia fica resumido aqui. Leu o diff inteiro contra a `develop` (`5f60e66e79c07aea58cabb32b087ead044cbdf11`). Os achados eram:

1. **A1, bloqueante:** o teste que barra nome de arquivo cru em mensagem só varria o `bin/forge-check`, e a função movida saiu do alcance dele. Com o nome cru na função, a base ficava vermelha e o head passava.
2. **A2, bloqueante:** a catraca contava como apagadas duas condições da base, que no arquivo novo levam o prefixo `fc.`. Faltava declará-las em `isentas`, com o motivo.

O que aquela rodada conferiu e o delta não mudou:

**A função só mudou de arquivo.** Comparação linha a linha com a `develop`:

| Trecho | Diferença |
|---|---|
| `HORA_DO_ATE` | nenhuma |
| `linha_protegida_do_hook` | `PLUGIN` virou a variável local `plugin`, com a mesma expressão e o mesmo valor |
| `cmd_arquivar_historico`, assinatura | ganhou `fc` como primeiro parâmetro |
| `cmd_arquivar_historico`, texto de ajuda | uma frase a mais, que explica o `fc` |
| `cmd_arquivar_historico`, corpo | prefixo `fc.` em 15 linhas, para 10 nomes; sem o prefixo, o texto é idêntico |
| `bin/forge-check` | `import types` e a função de uma linha que chama a do módulo |

- **Comportamento:** mesma saída, mesmo código e mesmos arquivos na base e no head em 8 casos.
- **Specs `v051-2`, `v051-3` e `v051-4`:** guardam as mesmas condições no arquivo novo, com os mesmos testes declarados.
- **Teto de linhas:** o motivo procede. São 164 linhas, e a função movida conta na saída e na entrada.

## Revalidação no head `a1d4a00f75a2cdc37521606e98153fb6a98c5ae7`
Delta lido: de `eeb9d20c707959ec20c95962dadefc6c273ef951` a `a1d4a00f75a2cdc37521606e98153fb6a98c5ae7`: dois arquivos, `tests/test_forge.py` e `tests/mutantes/v052-arquivar-mover-funcao.json`. Nenhum código de produção mudou.

- **A1 fechado.** O teste varre os dois arquivos, com a mesma lista de nomes e as mesmas exceções, e a linha do achado traz o arquivo. O nome cru no módulo volta a dar vermelho (S1). O mínimo de `caminho_impresso(` vale por arquivo, 8 e 4, e também cai quando falta (S2).
- **A2 fechado.** As duas `isentas` apontam trechos que só existiam na base, e o motivo de cada uma confere: as mesmas condições estão em `bin/forge_check_provas.py:146` e `:163`, com mutante nas specs citadas. A cobertura sai com rc 0 e não aponta condição descoberta. A frase do PR sobre isso foi corrigida.
- **Defeito novo:** nenhum. A mudança no teste só acrescenta alcance; para o `bin/forge-check`, a varredura e o mínimo de 8 são os de antes.

## Sondas
- S1 · nome do arquivo cru, sem o sanitizador, em `bin/forge_check_provas.py:142`; classe `SaidaSanitizada` · espera: vermelho · obtido: vermelho, aponta bin/forge_check_provas.py:142
- S2 · um `caminho_impresso(` a menos no módulo, trocado por `nome_seguro(` · espera: vermelho pelo mínimo do arquivo · obtido: vermelho, aponta bin/forge_check_provas.py

## Parecer
**Aprovado.** Os dois achados estão fechados e o conserto não trouxe defeito novo.

- **Testes tocados:** `SaidaSanitizada`, `test_arquivar_historico` e `test_provas_arquivadas`: 60 testes, OK.
- **Mutantes:** `forge-mutante --cobertura` e `--conferir` contra a base saem com rc 0; a mutação das quatro specs está verde no CI.
- **Catraca:** a conferência está verde e só espera o rótulo, por dois arquivos protegidos: `bin/forge-check` e `bin/forge_check_provas.py`.

afrouxamento real: não. O que restava era o A1, e a função movida voltou a ser vigiada pelo teste do nome sanitizado. As duas `isentas` não tiram guarda: as condições seguem no arquivo novo, com mutante. A catraca pede o rótulo só porque o PR muda arquivos de controle.

- ci: a1d4a00f75a2cdc37521606e98153fb6a98c5ae7 verde

A parte 1/10 da suíte falhou na primeira tentativa do run e passou depois, no mesmo head. O log dessa falha não foi lido nesta revisão.
