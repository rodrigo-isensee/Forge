---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-mutante-spec-dividida
commit: a681fdc08f119ec50cc493b2a625cc0bd1e6eae1
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (MUTANTE-SPEC-DIVIDIDA-PEDIDO, #981, 1ª rodada, E14.89)

Gatilhos: ferramenta da catraca (`bin/forge-mutante`, evidência de mutação do QA), regra de agrupamento das specs por pedido.

Escopo lido: o diff inteiro `8c29c299..a681fdc0` (4 arquivos): `bin/forge-mutante:94-95` (texto de ajuda), `bin/forge-mutante:464-471` (`SUFIXO_DE_SPEC` e `pedido_da_spec`), `bin/forge-mutante:487` (agrupamento em `validar_specs`), o teste novo em `tests/test_forge_mutante.py:253-266`, a spec `tests/mutantes/v048-mutante-spec-dividida.json` e o fragmento do changelog. Depois do head revisado, a branch recebeu só `d5f8c3f9`, o parecer de QA, fora do domínio.

## Avaliação

Requisito do brief: uma spec de outro pedido não passa como do pedido pelo nome. Atende.

- A normalização só tira o sufixo quando os dois lados concordam: o nome do arquivo (só o `basename`) é `<base>-<n>.json`, com `n` só de dígitos ASCII (`[0-9]+`, sem dígito Unicode), e o pedido declarado é exatamente `<base>-<n>` (`bin/forge-mutante:471`). Spec de outro pedido (`y-2.json` com `"pedido": "y-2"`) agrupa em `y` e segue recusada junto de `x.json`. Spec com o sufixo só no nome, só no pedido ou diferente nos dois sai como pedido próprio. Os casos estão no teste: `x.json`, `x-3.json`, `y-2.json` e `x-2.txt` contra o pedido `x-2`, `y-2` com nome `x-2.json` e o sufixo não numérico `x-a`.
- Nenhuma capacidade nova para quem escreve a spec. Para uma spec alheia passar como `x-<n>`, o autor tem de renomear o arquivo e reescrever o `pedido` dela, e isso já podia antes: bastava declarar `"pedido": "x"`. O nome vem da linha de comando, mas a regra da árvore suja (spec que difere da do commit é recusada) não mudou, e o diretório não entra na conta (`basename`).
- O agrupamento só decide se a chamada roda ou sai 2. Nenhum portão lê o `pedido` agrupado: `validar_specs` só é chamado em `bin/forge-mutante:1276`, e a catraca usa `analisar` direto, sem `validar_specs`. O id único entre as specs da chamada continua conferido.
- Entrada e custo: a expressão é `fullmatch` sobre o `basename`, que o sistema de arquivos limita a 255 bytes. O retrocesso do `(.+)-` fica quadrático nesse tamanho, sem risco de travar. `.` não casa quebra de linha, então um nome com quebra de linha não normaliza. A mensagem de recusa continua com `shlex.quote` nos nomes.
- Mutantes: M1 (concordância nome × pedido), M2 (tira o sufixo), M3 (agrupa pelo pedido normalizado) e M4 (sufixo só de dígitos) morrem no teste novo, rodados por mim no head (rc=0). Tirar o `basename` também quebra o teste, porque o primeiro caso passa `tests/mutantes/x-2.json`. Esse mutante não foi declarado e não é bloqueio de segurança.

Observação sem caminho de ataque (não é achado): o cabeçalho da rodada imprime o pedido da primeira spec (`bin/forge-mutante:1042`). Com `x-2.json` passado antes de `x.json`, ele mostra `pedido=x-2`. Nenhum consumidor lê essa linha. Se o QA ler o log por pedido, vale imprimir o pedido normalizado. É cosmético e fica com o autor.

## CI e suíte

- ci: a681fdc08f119ec50cc493b2a625cc0bd1e6eae1 verde

PR #981 (rascunho). Run 46188161306 (CI, `headSha` a681fdc0): deram `success` as 5 partes da suíte 3.12, `teto de pulados (python 3.12)`, `bateria (passos)`, `bateria (verificações longas)`, `bateria (python 3.14)`, `bateria (pareceres)`, `instalação (python 3.14)` e `árvore já provada na develop`. Só `bateria (espera parecer)` estava na fila, porque espera os pareceres. Run 46188161430: `catraca` e `catraca (conferência)` verdes. Eu rodei a classe `tests.test_forge_mutante.ValidacaoDaSpec` (16 testes, OK) e `bin/forge-mutante tests/mutantes/v048-mutante-spec-dividida.json --processos 2` (4 morreram, rc=0).

## Detalhe dos achados
Sem achado bloqueante nem recomendado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do diff, o teste novo e a rodada dos mutantes no head. Não cabia varredura de segredo nem de dependência: o diff não traz credencial nem dependência nova.
