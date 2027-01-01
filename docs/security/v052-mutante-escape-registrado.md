---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-escape-registrado
commit: fb4453db9fe2d0723110baba12857d0bf1ad8d46
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, a rodada de mutação diz a medida trocada (PR 2059, E900.1521)

Resumo: aprovado, nada a mudar neste PR. O aviso traz só o nome da variável, e nenhuma recusa mudou. Duas variáveis fora do item ainda tiram a rodada da fila sem linha; isso já era assim e basta ir às ideias.

- ci: fb4453db9fe2d0723110baba12857d0bf1ad8d46 verde
- afrouxamento real: não · em `bin/forge-mutante` o diff só acrescenta 12 linhas (ajuda, a função que lista os nomes e o `print`) e não remove nenhuma; teto, recusa e código de saída são os mesmos. No teste existente, a lista fixa só ganha o módulo novo.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-mutante`, em `PROTEGIDOS` de `tests/catraca.py`)

## Achados

## Sondas
- S1 · cada uma das três variáveis com quebra de linha, `rc=0` e uma linha de rodada falsa no valor · espera: só o nome · obtido: só o nome, nas três
- S2 · spec com quebra de linha e o texto do aviso no id do mutante e no nome do teste · espera: spec inválida · obtido: inválida nos dois
- S3 · a mesma quebra de linha no campo `pedido` da spec · espera: spec inválida · obtido: aceita pela validação (já era assim na base)
- S4 · `FORGE_ENTRADA=push`, com a chamada do hook trocada por um erro · espera: saber se a fila é consultada · obtido: vez dispensada, hook não chamado, nenhum nome no aviso
- S5 · regra de admissão com carga simulada alta, sem e com outra vez viva no registro · espera: saber se o registro vazio mede · obtido: vazio admite sem medir; com uma viva, recusa
- S6 · aperto de CPU simulado, com a leitura anterior do registro menor e maior que a atual · espera: saber se o registro influi na medida · obtido: menor, há aperto; maior, não há

## Detalhe dos achados
**Só o nome, nunca o valor.** `escapes_da_medida` (`bin/forge-mutante:2153`) devolve nomes de uma lista fixa; o valor só decide se a variável está vazia (S1). O teste das três juntas também confere que o caminho não sai.

**Trocar a medida sem a linha.** Pelas três variáveis, não: a função testa a mesma condição que quem as lê, variável não vazia, e o aviso sai antes do pedido da vez. Na rodada recusada pelo teto ele sai na saída, sem log, porque o log só é aberto depois.

**Forjar ou apagar a linha.** Pela variável, não (S1). Pelo campo `pedido` da spec, uma quebra de linha passa na validação (S3) e o campo é impresso sem filtro (`bin/forge-mutante:1932`), então dá para acrescentar uma linha falsa. Não importa aqui: já era assim, a spec fica no commit e a linha falsa não esconde a verdadeira. O autor também pode editar o log, que é um arquivo dele. O aviso é registro para uso honesto, não prova contra o autor; a prova independente é a mutação do CI, e os workflows não definem nenhuma das cinco variáveis citadas neste parecer.

**`FORGE_ENTRADA` e `FORGE_MAQUINA`.** O que o QA leu confere, com um acréscimo: o efeito delas é maior que o das três.
- `FORGE_ENTRADA=push` dispensa a vez, e a máquina não é medida (`bin/forge_semaforo.py:35`, S4).
- `FORGE_MAQUINA` troca o registro da fila. Num registro vazio, a vez sai sem medir (`hooks/pesado.py`, `tem_folga` e `livre`, S5). O registro também guarda a leitura anterior da CPU, então ele influi na medida quando ela vem do cgroup (S6).

Importa para a disciplina da carga, não para a segurança do resultado: quem define a variável já executa comandos na máquina, o ganho é rodar fora da vez, e o risco é disputa de memória e CPU. O veredito dos mutantes não muda. As duas têm uso legítimo (o envio, que já tem a vez, e os testes) e o PR não as toca nem piora. Severidade informativa, sem bloqueio e sem volta: basta ir às ideias.

Ideias, fora deste PR (esforço P, dono: tech-lead):
1. A rodada dizer também o nome de `FORGE_ENTRADA`, quando dispensa a vez, e de `FORGE_MAQUINA`, com texto próprio ("fila dispensada ou trocada"), só o nome e sem recusar.
2. Passar o `pedido` por `sem_controle` ao imprimir, ou recusar caractere de controle na validação da spec.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodado na cópia própria: o módulo de teste novo (4 testes verdes) e as sondas, que chamam as funções com medida e registro simulados em pasta temporária, sem rodada de mutação minha. A suíte e a mutação da spec do diff são as do CI no head. Lacuna: varredores de segredo e de workflow ausentes no ambiente; o diff foi lido inteiro e não traz segredo, dependência nem workflow.
