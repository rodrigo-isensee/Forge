---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr
commit: d0727d1b1cce7b151ed276c83df564230b781359
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (O2-ABRIR-PR-UNICO, PR1, E14.168), 1ª rodada

Gatilhos: controle do Forge (portão local antes do PR), execução de comando externo (gh) com entrada do chamador.

Escopo lido: `bin/forge-abrir-pr`, `tests/test_forge_abrir_pr.py`, `tests/mutantes/v048-abrir-pr.json`, e o que o comando reusa (`base_da_entrega` e `git` em `bin/forge-check`, `--conferir` em `bin/forge-mutante`, `PR_BODY` e `GITHUB_TOKEN` em `tests/catraca.py`).

Conferido sem achado:
- Injeção de argumento no gh: a chamada é lista sem shell (`bin/forge-abrir-pr:89`); título e corpo vão como valor de opção separada, e o parser de opções do gh consome o argumento seguinte como valor mesmo que comece com `-` (sonda com `--titulo=--web`: o gh recebeu `--title --web` como par). Branch do `--head` vem do git, que não aceita nome começando com `-`.
- Base: `base_da_entrega(..., so_a_pedida=True)` só aceita o que o `rev-parse --verify` lê como commit; base com cara de opção (`--all`, `-q`, `--end-of-options`) falha no rev-parse e sai 2 sem gh. Pedido com regex fechada (`bin/forge-abrir-pr:24`).
- Execução fora do repositório: a catraca e o `forge-check` vêm do diretório do próprio plugin (`AQUI`), o `forge-mutante` roda com `-I` e `cwd=raiz`; o `--conferir` não roda teste. Exceção da catraca sobe e sai 1 antes do gh (falha fechada). `GITHUB_TOKEN` sai do ambiente antes da catraca: nada de API na conferência local.

## Achados
- A1 (bloqueante) bin/forge-abrir-pr:90 · a catraca pr-texto confere o corpo lido no cwd do chamador (:67), mas o gh roda com cwd=raiz e relê --body-file por conta própria: rodado de subpasta ou com --corpo -, o PR nasce com corpo que a catraca nunca viu (S1, S2)
- A2 (recomendado) bin/forge-abrir-pr:89 · catraca e mutantes conferem o HEAD local, mas o gh abre o PR da branch remota: com push pendente ou remoto à frente, o rascunho nasce de commits não conferidos; conferir que origin/<ramo> é igual ao HEAD antes do gh, senão sair 1

## Sondas
- S1 · em repo com corpo.md sem Como medir na raiz e sub/corpo.md válido, `cd sub && forge-abrir-pr x --corpo corpo.md --titulo t` · espera: o gh recebe o corpo conferido · obtido: rc 0, gh com cwd=raiz leu o corpo.md da raiz, sem Como medir
- S2 · arquivo `-` válido no cwd e stdin sem Como medir, `forge-abrir-pr x --corpo - --titulo t` · espera: o gh recebe o corpo conferido · obtido: rc 0, `--body-file -` fez o gh ler o stdin, não conferido

## Detalhe dos achados
**A1.** Evidência: `bin/forge-abrir-pr:67` lê `Path(a.corpo)` relativo ao cwd do processo; `:90` passa o mesmo texto cru de `a.corpo` ao gh, que roda com `cwd=raiz` (`:90`) e trata `-` como stdin. Caminho de ataque: o agente (ou quem chama o comando) roda de uma subpasta, ou usa `--corpo -`; o portão que promete "só então cria o PR" (docstring, `:5-7`) aprova um texto e publica outro. Também há janela entre a leitura e a releitura pelo gh (o arquivo pode mudar no meio). O CI ainda roda a catraca pr-texto no corpo publicado, então o merge não escapa; o que quebra é a garantia do próprio controle e o PR nasce com texto não conferido. Severidade: média (controle contornável, sem vazamento). Correção mínima: o gh recebe exatamente o texto conferido, e não o caminho do chamador: gravar `corpo` (o já lido) num arquivo temporário e passar o caminho absoluto dele em `--body-file`, ou passar `--body`, `corpo`; recusar `--corpo -` com saída 2. Teste: os dois casos das sondas S1 e S2 (subpasta e `-`), com o gh falso registrando o corpo que leu e o `assert` de que é o corpo conferido. Esforço: P. Dono: autor do PR (o dono de `bin/forge-abrir-pr`).

**A2.** Evidência: `:46` e `:35` conferem `HEAD` local; `:89` passa `--head <ramo>` ao gh, que usa o estado da branch no remoto (o gh não envia commits). Caminho: commit não conferido já no remoto (outro agente na mesma branch, ou o local atrás), ou commit local não enviado que a catraca aprovou e o remoto não tem. Severidade: baixa (o CI confere o head do PR). Correção mínima: antes do gh, `git rev-parse origin/<ramo>` (ou `ls-remote`) igual ao `HEAD`, senão sair 1 com `remoto: ...`. Esforço: P. Dono: autor do PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Testes novos rodados na cópia de revisão: `tests.test_forge_abrir_pr`, 6 testes OK. CI do head d0727d1b (PR #987, rascunho): bateria, catraca e instalação verdes; partes 1 a 5 da suíte ainda pendentes na leitura, sem efeito no veredito (reprovado por A1). Ferramentas: só leitura e sondas locais com gh falso; nenhuma varredura externa.
